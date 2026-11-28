import numpy as np
import pytest
from qiskit.quantum_info import DensityMatrix, partial_trace, state_fidelity
from core.quantum_states import STATES, custom_state, density, validate_state
from core.teleportation import simulate, exact_branches, build_prefix, correction
from core.metrics import fidelity, purity


@pytest.mark.parametrize("state", list(STATES.values()))
def test_ideal_dynamic_circuit(state):
    result = simulate(state, shots=512)
    assert result.fidelity == pytest.approx(1, abs=1e-10)
    assert fidelity(state, result.sampled_output) == pytest.approx(1, abs=1e-10)
    assert sum(result.counts.values()) == 512
    assert set(result.counts) == {"00", "01", "10", "11"}


def test_arbitrary_inputs_all_branches():
    rng = np.random.default_rng(23)
    for _ in range(30):
        state = custom_state(np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2*np.pi))
        rho, branches = exact_branches(state)
        assert fidelity(state, rho) == pytest.approx(1, abs=1e-10)
        for b in branches:
            assert b["probability"] == pytest.approx(.25)
            u = correction(b["m0"], b["m1"])
            assert np.allclose(u @ b["before"] @ u.conj().T, density(state))
            assert purity(b["after"]) == pytest.approx(1)


def test_bell_resource():
    full = DensityMatrix.from_instruction(build_prefix(STATES["|0⟩ · H"], stage=2))
    pair = partial_trace(full, [0])
    assert state_fidelity(pair, np.array([1, 0, 0, 1])/np.sqrt(2)) == pytest.approx(1)


@pytest.mark.parametrize("state", [[1, 1], [0, 0], [np.nan, 0], [1, 0, 0]])
def test_bad_state(state):
    with pytest.raises(ValueError):
        validate_state(state)


def test_bad_shots_and_stage():
    with pytest.raises(ValueError):
        simulate([1, 0], shots=0)
    with pytest.raises(ValueError):
        build_prefix([1, 0], stage=9)
