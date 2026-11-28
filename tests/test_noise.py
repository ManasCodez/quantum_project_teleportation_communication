import numpy as np
import pytest
from core.noise_models import NoiseSpec, MODELS, LOCATIONS, kraus_operators, apply_channel
from core.quantum_states import STATES, density
from core.teleportation import exact_output, simulate
from core.metrics import fidelity, validate_density, bloch_vector, purity


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize("p", [0, .23, 1])
def test_channels_cptp(model, p):
    ks = kraus_operators(model, p)
    assert np.allclose(sum(k.conj().T @ k for k in ks), np.eye(2))
    for state in STATES.values():
        rho = validate_density(apply_channel(density(state), NoiseSpec(model, p)))
        assert .5-1e-10 <= purity(rho) <= 1+1e-10
        assert np.linalg.norm(bloch_vector(rho)) <= 1+1e-10


@pytest.mark.parametrize("location", LOCATIONS)
@pytest.mark.parametrize("model", MODELS)
def test_noisy_circuit_matches_branch_sum(location, model):
    result = simulate(STATES["|+i⟩ · circular"], NoiseSpec(model, .2, location), shots=6000)
    validate_density(result.output)
    assert np.allclose(result.output, result.sampled_output, atol=.025)


def test_analytical_depolarization():
    state = STATES["|+⟩ · D"]
    for p in (0, .2, 1):
        rho = exact_output(state, NoiseSpec("Depolarizing", p))
        assert np.allclose(rho, (1-p)*density(state)+p*np.eye(2)/2)
        assert fidelity(state, rho) == pytest.approx(1-p/2)


def test_bit_phase_state_dependence():
    for key in ("|0⟩ · H", "|1⟩ · V"):
        assert fidelity(STATES[key], exact_output(STATES[key], NoiseSpec("Phase flip", .37))) == pytest.approx(1)
    assert fidelity(STATES["|+⟩ · D"], exact_output(STATES["|+⟩ · D"], NoiseSpec("Bit flip", 1))) == pytest.approx(1)


@pytest.mark.parametrize("p", [-.1, 1.1, np.nan])
def test_invalid_strength(p):
    with pytest.raises(ValueError):
        NoiseSpec(strength=p)
