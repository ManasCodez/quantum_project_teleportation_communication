"""Metrics use the pure-target convention F = <psi|rho|psi>."""
import numpy as np
from .quantum_states import PAULIS, validate_state


def validate_density(rho):
    rho = np.asarray(rho, complex)
    if rho.shape != (2, 2) or not np.all(np.isfinite(rho)):
        raise ValueError("Expected a finite 2 x 2 density matrix.")
    if not np.allclose(rho, rho.conj().T, atol=1e-9):
        raise ValueError("Density matrix must be Hermitian.")
    if not np.isclose(np.trace(rho), 1, atol=1e-9) or np.linalg.eigvalsh(rho).min() < -1e-9:
        raise ValueError("Density matrix must have trace one and be positive semidefinite.")
    return rho


def fidelity(state, rho):
    state = validate_state(state)
    return float(np.clip(np.vdot(state, validate_density(rho) @ state).real, 0, 1))


def bloch_vector(rho):
    rho = validate_density(rho)
    return np.array([np.trace(rho @ p).real for p in PAULIS.values()])


def purity(rho):
    rho = validate_density(rho)
    return float(np.trace(rho @ rho).real)


def probabilities(rho):
    return np.clip(np.diag(validate_density(rho)).real, 0, 1)


def observable(rho, basis="Z"):
    if basis not in PAULIS:
        raise ValueError("Observable must be X, Y, or Z.")
    return float(np.trace(validate_density(rho) @ PAULIS[basis]).real)
