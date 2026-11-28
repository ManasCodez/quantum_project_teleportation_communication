"""Polarization qubits. Circular states use the +/-i algebraic convention."""
import numpy as np
from qiskit.quantum_info import DensityMatrix, Operator

STATES = {
    "|0⟩ · H": np.array([1, 0], complex),
    "|1⟩ · V": np.array([0, 1], complex),
    "|+⟩ · D": np.array([1, 1], complex) / np.sqrt(2),
    "|−⟩ · A": np.array([1, -1], complex) / np.sqrt(2),
    "|+i⟩ · circular": np.array([1, 1j], complex) / np.sqrt(2),
    "|−i⟩ · circular": np.array([1, -1j], complex) / np.sqrt(2),
}
I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], complex)
Y = np.array([[0, -1j], [1j, 0]], complex)
Z = np.diag([1, -1]).astype(complex)
PAULIS = {"X": X, "Y": Y, "Z": Z}


def validate_state(state):
    state = np.asarray(state, dtype=complex)
    if state.shape != (2,) or not np.all(np.isfinite(state)):
        raise ValueError("Input must contain two finite complex amplitudes.")
    if not np.isclose(np.vdot(state, state), 1, atol=1e-10, rtol=0):
        raise ValueError("Input state must be normalized.")
    return state.copy()


def custom_state(theta, phi):
    if not np.isfinite(theta) or not np.isfinite(phi) or not 0 <= theta <= np.pi:
        raise ValueError("Theta must lie in [0, pi]; phi must be finite.")
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def density(state):
    return DensityMatrix(validate_state(state)).data


def gate_matrix(name, angle=0):
    fixed = {**PAULIS, "H": (X + Z) / np.sqrt(2), "S": np.diag([1, 1j]),
             "T": np.diag([1, np.exp(1j * np.pi / 4)])}
    if name in fixed:
        return fixed[name]
    if name not in ("Rx", "Ry", "Rz") or not np.isfinite(angle):
        raise ValueError("Unknown gate or invalid rotation angle.")
    return np.cos(angle / 2) * I - 1j * np.sin(angle / 2) * PAULIS[name[-1].upper()]


def apply_gate(rho, name, angle=0):
    return DensityMatrix(rho).evolve(Operator(gate_matrix(name, angle))).data
