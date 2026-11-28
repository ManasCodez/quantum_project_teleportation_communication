"""Measured Qiskit teleportation, plus exact branch enumeration for ensemble metrics.

Qiskit order is |q2 q1 q0>; displayed Bell bits are m0 m1 (q0, q1).
"""
from dataclasses import dataclass
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import DensityMatrix, partial_trace
from qiskit_aer import AerSimulator
from .quantum_states import validate_state, X, Z
from .noise_models import NoiseSpec, LOCATIONS, insert_noise, apply_channel
from .metrics import fidelity

STAGES = ["Ready", "Prepare State", "Create Bell Pair", "Apply Teleportation Gates",
          "Perform Bell Measurement", "Send Classical Bits", "Apply Correction", "Verify State"]


def validate_sampling(shots, seed):
    if not isinstance(shots, (int, np.integer)) or not 1 <= shots <= 100000:
        raise ValueError("Shots must be an integer in [1, 100000].")
    if not isinstance(seed, (int, np.integer)) or not 0 <= seed < 2**32:
        raise ValueError("Seed must be an unsigned 32-bit integer.")


def build_prefix(state, spec=NoiseSpec(), stage=3):
    state = validate_state(state)
    if not isinstance(stage, int) or not 0 <= stage <= 7:
        raise ValueError("Stage must be an integer in [0, 7].")
    qc = QuantumCircuit(3, 2, name="Teleportation")
    if stage < 1:
        return qc
    theta = 2*np.arctan2(abs(state[1]), abs(state[0]))
    phi = np.angle(state[1])-np.angle(state[0])
    qc.ry(float(theta), 0)
    qc.rz(float(phi), 0)
    qc.barrier(label="Input")
    if stage < 2:
        return qc
    qc.h(1)
    if spec.location == LOCATIONS[2]:
        insert_noise(qc, [1], spec)
    qc.cx(1, 2)
    if spec.location in (LOCATIONS[1], LOCATIONS[2]):
        insert_noise(qc, [1, 2], spec)
    if spec.location == LOCATIONS[0]:
        insert_noise(qc, [2], spec)
    qc.barrier(label="Shared pair")
    if stage < 3:
        return qc
    qc.cx(0, 1)
    if spec.location == LOCATIONS[2]:
        insert_noise(qc, [0, 1], spec)
    qc.h(0)
    if spec.location == LOCATIONS[2]:
        insert_noise(qc, [0], spec)
    if spec.location == LOCATIONS[3]:
        insert_noise(qc, [0, 1], spec)
    qc.barrier(label="Bell analysis")
    return qc


def build_circuit(state, spec=NoiseSpec(), stage=7, save=False):
    qc = build_prefix(state, spec, stage)
    if stage >= 4:
        qc.measure(0, 0)
        qc.measure(1, 1)
    if stage >= 5:
        qc.barrier(label="Send m0,m1")
    if stage >= 6:
        with qc.if_test((qc.clbits[1], 1)):
            qc.x(2)
            if spec.location == LOCATIONS[2]:
                insert_noise(qc, [2], spec)
        with qc.if_test((qc.clbits[0], 1)):
            qc.z(2)
            if spec.location == LOCATIONS[2]:
                insert_noise(qc, [2], spec)
    if save:
        qc.save_density_matrix([2], label="bob")
    return qc


def correction(m0, m1):
    if m0 not in (0, 1) or m1 not in (0, 1):
        raise ValueError("Bell bits must be zero or one.")
    # Apply X first, then Z. Difference from XZ is only global phase.
    return np.linalg.matrix_power(Z, m0) @ np.linalg.matrix_power(X, m1)


def exact_branches(state, spec=NoiseSpec()):
    full = DensityMatrix.from_instruction(build_prefix(state, spec)).data
    branches = []
    output = np.zeros((2, 2), complex)
    for m0 in (0, 1):
        for m1 in (0, 1):
            indices = [4*b + 2*m1 + m0 for b in (0, 1)]
            block = full[np.ix_(indices, indices)]
            prob = float(np.trace(block).real)
            if prob < 1e-14:
                continue
            before = block / prob
            after = before.copy()
            for bit, gate in ((m1, X), (m0, Z)):
                if bit:
                    after = gate @ after @ gate.conj().T
                    if spec.location == LOCATIONS[2]:
                        after = apply_channel(after, spec)
            output += prob * after
            branches.append({"m0": m0, "m1": m1, "probability": prob,
                             "before": before, "after": after})
    return output, branches


def exact_output(state, spec=NoiseSpec()):
    return exact_branches(state, spec)[0]


@dataclass
class TeleportationResult:
    state: np.ndarray
    noise: NoiseSpec
    output: np.ndarray
    sampled_output: np.ndarray
    branches: list
    counts: dict
    outcome: tuple
    circuit: QuantumCircuit
    shots: int
    seed: int

    @property
    def fidelity(self):
        return fidelity(self.state, self.output)


def simulate(state, spec=NoiseSpec(), shots=1024, seed=42):
    state = validate_state(state)
    validate_sampling(shots, seed)
    qc = build_circuit(state, spec, save=True)
    sim = AerSimulator(method="density_matrix", max_parallel_threads=1)
    compiled = transpile(qc, sim, optimization_level=0, seed_transpiler=seed)
    run = sim.run(compiled, shots=int(shots), seed_simulator=int(seed), memory=True).result()
    if not run.success:
        raise RuntimeError(run.status)
    # Qiskit memory string c1c0 -> user-facing m0,m1.
    first = run.get_memory()[0].replace(" ", "")
    counts = {f"{int(k[-1])}{int(k[-2])}": v for k, v in run.get_counts().items()}
    exact, branches = exact_branches(state, spec)
    return TeleportationResult(state, spec, exact, np.asarray(run.data()["bob"].data),
                               branches, counts, (int(first[-1]), int(first[-2])), qc, shots, seed)


def stage_bob(result, stage):
    if stage < 4:
        rho = DensityMatrix.from_instruction(build_prefix(result.state, result.noise, stage))
        return partial_trace(rho, [0, 1]).data
    branch = next(b for b in result.branches if (b["m0"], b["m1"]) == result.outcome)
    return branch["after"] if stage >= 6 else branch["before"]
