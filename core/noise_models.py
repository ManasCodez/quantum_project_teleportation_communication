"""Explicit CPTP noise; p is a probability, not a hidden hardware error rate."""
from dataclasses import dataclass
import numpy as np
from qiskit.quantum_info import Kraus, DensityMatrix
from .quantum_states import I, X, Y, Z

MODELS = ("Bit flip", "Phase flip", "Depolarizing", "Amplitude damping")
LOCATIONS = ("Quantum communication channel", "Bell-pair preparation", "Local quantum gates", "Measurement operations")
DESCRIPTIONS = {
    LOCATIONS[0]: "One channel on Bob's q2 immediately after Bell-pair creation, before Alice's Bell gates.",
    LOCATIONS[1]: "Independent single-qubit channels on q1 and q2 after Bell-pair creation; this models an imperfect resource.",
    LOCATIONS[2]: "Independent channels after each H/CX participating wire in entanglement and Bell analysis, and after each executed correction. State preparation is ideal.",
    LOCATIONS[3]: "Quantum channels on q0 and q1 immediately before ideal Bell readout. This is premeasurement quantum noise, not classical detector misclassification. Bob readout errors are a separate mitigation experiment.",
}


@dataclass(frozen=True)
class NoiseSpec:
    model: str = "Depolarizing"
    strength: float = 0.0
    location: str = LOCATIONS[0]

    def __post_init__(self):
        if self.model not in MODELS or self.location not in LOCATIONS:
            raise ValueError("Unknown noise model or location.")
        if not np.isfinite(self.strength) or not 0 <= self.strength <= 1:
            raise ValueError("Noise strength must be in [0, 1].")


def kraus_operators(model, p):
    NoiseSpec(model, p)
    if model == "Bit flip":
        return [np.sqrt(1-p)*I, np.sqrt(p)*X]
    if model == "Phase flip":
        return [np.sqrt(1-p)*I, np.sqrt(p)*Z]
    if model == "Depolarizing":
        # E(rho) = (1-p) rho + p I/2; p=1 is complete mixing.
        return [np.sqrt(1-3*p/4)*I, *[np.sqrt(p/4)*a for a in (X, Y, Z)]]
    return [np.array([[1, 0], [0, np.sqrt(1-p)]], complex),
            np.array([[0, np.sqrt(p)], [0, 0]], complex)]


def channel(spec):
    return Kraus(kraus_operators(spec.model, spec.strength))


def apply_channel(rho, spec):
    return DensityMatrix(rho).evolve(channel(spec)).data


def insert_noise(qc, qubits, spec):
    if spec.strength:
        for q in qubits:
            inst = channel(spec).to_instruction()
            inst.label = f"{spec.model} p={spec.strength:.3g}"
            qc.append(inst, [q])
