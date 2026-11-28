import numpy as np
import pytest
from core.mitigation import (calibrate_readout, readout_matrix, mitigate_probabilities,
                             measure_observable, readout_experiment, zero_noise_experiment)
from core.noise_models import NoiseSpec
from core.quantum_states import STATES
from core.teleportation import exact_output


def test_calibration_and_inversion():
    a = calibrate_readout(.12, .18, shots=30000)
    assert np.allclose(a, readout_matrix(.12, .18), atol=.012)
    p = np.array([.3, .7])
    assert np.allclose(mitigate_probabilities(readout_matrix(.12, .18) @ p, readout_matrix(.12, .18)), p)


@pytest.mark.parametrize("basis,key", [("X", "|+⟩ · D"), ("Y", "|+i⟩ · circular"), ("Z", "|0⟩ · H")])
def test_observables_actual_measurement(basis, key):
    sample = measure_observable(STATES[key], basis=basis, shots=256)
    assert sample["value"] == pytest.approx(1)


def test_readout_improves_estimate_not_state():
    state = STATES["|0⟩ · H"]
    spec = NoiseSpec("Depolarizing", .15)
    before = exact_output(state, spec)
    result = readout_experiment(state, spec, shots=20000, calibration_shots=30000)
    assert abs(result["mitigated"]-result["target"]) < abs(result["raw"]-result["target"])
    assert result["stderr"] > 0
    assert np.allclose(before, result["physical_output"])
    assert np.allclose(before, exact_output(state, spec))


def test_zne_measured_linear_channel():
    state = STATES["|0⟩ · H"]
    result = zero_noise_experiment(state, NoiseSpec("Depolarizing", .15), shots=30000)
    assert abs(result["mitigated"]-1) < .04
    assert result["data"].shots.eq(30000).all()
    assert len(result["data"].observable.unique()) == 3
    assert result["stderr"] > result["raw_stderr"]
    assert np.allclose(result["physical_output"], exact_output(state, NoiseSpec("Depolarizing", .15)))


def test_unstable_calibration_and_invalid_scaling():
    with pytest.raises(ValueError):
        mitigate_probabilities([.5, .5], np.full((2, 2), .5))
    with pytest.raises(ValueError):
        zero_noise_experiment([1, 0], NoiseSpec(strength=.5))
