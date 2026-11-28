import numpy as np
import pytest
from core.quantum_states import STATES, density, apply_gate, gate_matrix
from core.metrics import bloch_vector, purity
from core.noise_models import NoiseSpec
from core.teleportation import exact_output
from visualizations.bloch_sphere import bloch_sphere
from visualizations.plots import line_chart
from experiments.noise_sweep import noise_sweep
from experiments.benchmark import classical_benchmark


@pytest.mark.parametrize("name,expected", [("|0⟩ · H", [0,0,1]), ("|1⟩ · V", [0,0,-1]),
    ("|+⟩ · D", [1,0,0]), ("|−⟩ · A", [-1,0,0]), ("|+i⟩ · circular", [0,1,0]), ("|−i⟩ · circular", [0,-1,0])])
def test_bloch_components(name, expected):
    assert np.allclose(bloch_vector(density(STATES[name])), expected)


def test_mixed_vector_not_normalized():
    rho = .6*density([1,0]) + .4*np.eye(2)/2
    assert np.allclose(bloch_vector(rho), [0,0,.6])
    fig = bloch_sphere(rho)
    arrow = fig.data[-2]
    assert list(arrow.z) == pytest.approx([0,.6])
    assert np.allclose(bloch_vector(np.eye(2)/2), [0,0,0])


@pytest.mark.parametrize("gate", ["X", "Y", "Z", "H", "S", "T", "Rx", "Ry", "Rz"])
def test_gates_preserve_state(gate):
    rho = .6*density(STATES["|+i⟩ · circular"]) + .4*np.eye(2)/2
    u = gate_matrix(gate, .41)
    assert np.allclose(u.conj().T @ u, np.eye(2))
    assert purity(apply_gate(rho, gate, .41)) == pytest.approx(purity(rho))


def test_plots_use_calculated_results():
    state = STATES["|0⟩ · H"]
    frame = noise_sweep(state, [0, .3, 1], models=("Depolarizing",))
    assert np.allclose(frame.fidelity, 1-frame.strength/2)
    figure = line_chart(frame)
    assert np.allclose(figure.data[0].y, frame.fidelity)


def test_uniform_benchmark():
    frame = classical_benchmark(NoiseSpec("Depolarizing", .3), samples=40)
    assert np.allclose(frame.fidelity, .85)
