"""Build and simulate a three-qubit teleportation protocol."""

from dataclasses import dataclass
from itertools import product

import numpy as np
from numpy.typing import NDArray
from qiskit import ClassicalRegister, QuantumCircuit, transpile
from qiskit.quantum_info import DensityMatrix, Kraus, partial_trace
from qiskit.result import Result
from qiskit_aer import AerSimulator
from qiskit_aer.noise import (
    NoiseModel, ReadoutError, amplitude_damping_error, depolarizing_error, pauli_error,
)

SEED = 42
MESSAGE_LIMIT = 8
NOISE_TYPES = ("Depolarizing", "Bit flip", "Phase flip", "Amplitude damping")
DETECTOR_ZERO_TO_ONE = 0.12
DETECTOR_ONE_TO_ZERO = 0.18
CALIBRATION_SHOTS = 8192
READOUT_SHOTS = 4096
ZNE_SHOTS = 4096
STATE_VECTORS = {
    "zero": np.array([1, 0], dtype=complex),
    "one": np.array([0, 1], dtype=complex),
    "plus": np.array([1, 1], dtype=complex) / np.sqrt(2),
    "minus": np.array([1, -1], dtype=complex) / np.sqrt(2),
    "circular_plus": np.array([1, 1j], dtype=complex) / np.sqrt(2),
    "circular_minus": np.array([1, -1j], dtype=complex) / np.sqrt(2),
}
MESSAGE_PARTNERS = {
    "zero": "one", "one": "zero", "plus": "minus", "minus": "plus",
    "circular_plus": "circular_minus", "circular_minus": "circular_plus",
}
CORRECTIONS = {
    "00": "No correction",
    "01": "Apply X",
    "10": "Apply Z",
    "11": "Apply X, then Z",
}
CORRECTION_GATES = ((1, "x"), (0, "z"))
BOB = 2
State = str | NDArray[np.complex128]


@dataclass(frozen=True)
class AliceBits:
    m0: int
    m1: int

    @property
    def label(self) -> str:
        return f"{self.m0}{self.m1}"

    @property
    def correction(self) -> str:
        return CORRECTIONS[self.label]


@dataclass(frozen=True)
class AliceMeasurement:
    bits: AliceBits
    bob_before: DensityMatrix


@dataclass(frozen=True)
class Branch:
    bits: AliceBits
    probability: float
    bob_before: DensityMatrix
    bob_after: DensityMatrix


@dataclass(frozen=True)
class ExactResult:
    branches: tuple[Branch, ...]
    output: DensityMatrix
    probabilities: NDArray[np.float64]
    fidelity: float


@dataclass(frozen=True)
class MitigationResult:
    raw_fidelity: float
    half_strength_fidelity: float
    estimated_fidelity: float
    ideal_fidelity: float
    standard_error: float = 0.0


@dataclass(frozen=True)
class ReadoutResult:
    raw_fidelity: float
    adjusted_fidelity: float
    noisy_reference: float
    calibration: NDArray[np.float64]


@dataclass(frozen=True)
class MessageBit:
    sent: int
    alice: AliceBits
    received: int


@dataclass(frozen=True)
class MessageResult:
    bits: tuple[MessageBit, ...]

    @property
    def sent_binary(self) -> str:
        return "".join(str(bit.sent) for bit in self.bits)

    @property
    def received_binary(self) -> str:
        return "".join(str(bit.received) for bit in self.bits)

    @property
    def received_bytes(self) -> bytes:
        return bits_to_bytes(self.received_binary)

    @property
    def incorrect_bits(self) -> int:
        return sum(bit.sent != bit.received for bit in self.bits)

    @property
    def accuracy(self) -> float:
        return 1.0 - self.incorrect_bits / len(self.bits)


def input_vector(state: State) -> NDArray[np.complex128]:
    if isinstance(state, str):
        return STATE_VECTORS[state].copy()
    vector = np.asarray(state, dtype=complex)
    if vector.shape != (2,) or not np.isclose(np.linalg.norm(vector), 1, atol=1e-10, rtol=0):
        raise ValueError("Provide a normalized two-amplitude input state.")
    return vector


def prepare_input(circuit: QuantumCircuit, state: State) -> None:
    """Prepare the input on the first qubit."""
    if isinstance(state, str):
        if state not in STATE_VECTORS:
            raise ValueError("Choose one of the supported input states.")
        if state in ("one", "minus", "circular_minus"):
            circuit.x(0)
        if state not in ("zero", "one"):
            circuit.h(0)
        if state in ("circular_plus", "circular_minus"):
            circuit.s(0)
    else:
        circuit.prepare_state(input_vector(state), [0])


def before_measurement(
    state: State, strength: float, classical_bits: int, *, noise_type: str = "Depolarizing"
) -> QuantumCircuit:
    """Build the common circuit up to Alice's measurements."""
    if not 0 <= strength <= 1:
        raise ValueError("Noise strength must be between 0 and 1.")
    if noise_type not in NOISE_TYPES:
        raise ValueError("Choose one of the supported noise types.")

    circuit = QuantumCircuit(3, classical_bits)
    prepare_input(circuit, state)
    circuit.h(1)
    circuit.cx(1, BOB)
    if strength:
        if noise_type == "Depolarizing":
            # Aer's parameter already uses (1-p)ρ + pI/2 for one qubit.
            error = depolarizing_error(strength, 1)
        elif noise_type == "Amplitude damping":
            error = amplitude_damping_error(strength)
        else:
            pauli = "X" if noise_type == "Bit flip" else "Z"
            error = pauli_error([("I", 1 - strength), (pauli, strength)])
        circuit.append(Kraus(error.to_quantumchannel()).to_instruction(), [BOB])
    circuit.cx(0, 1)
    circuit.h(0)
    return circuit


def build_circuit(
    state: State, strength: float = 0.0, *, measure_bob: bool = False,
    noise_type: str = "Depolarizing", measurement_basis: QuantumCircuit | None = None,
) -> QuantumCircuit:
    """Build the full circuit with measurement-controlled corrections."""
    circuit = before_measurement(state, strength, 3 if measure_bob else 2, noise_type=noise_type)
    circuit.measure([0, 1], [0, 1])
    for bit_index, gate in CORRECTION_GATES:
        with circuit.if_test((circuit.clbits[bit_index], 1)):
            getattr(circuit, gate)(BOB)
    if measure_bob:
        if measurement_basis is not None:
            circuit.compose(measurement_basis, [BOB], inplace=True)
        circuit.measure(BOB, 2)
    return circuit


def correction_circuit(bits: AliceBits) -> QuantumCircuit:
    """Build the one-qubit correction after both classical bits are known."""
    circuit = QuantumCircuit(1)
    values = (bits.m0, bits.m1)
    for bit_index, gate in CORRECTION_GATES:
        if values[bit_index]:
            getattr(circuit, gate)(0)
    return circuit


def run_circuits(
    circuits: QuantumCircuit | list[QuantumCircuit],
    *,
    shots: int,
    seed: int = SEED,
    memory: bool = False,
    noise_model: NoiseModel | None = None,
) -> Result:
    backend = AerSimulator(method="density_matrix", max_parallel_threads=1, noise_model=noise_model)
    compiled = transpile(circuits, backend, optimization_level=0, num_processes=1)
    result = backend.run(compiled, shots=shots, seed_simulator=seed, memory=memory).result()
    if not result.success:
        raise RuntimeError(result.status)
    return result


def decode_memory(memory: str) -> tuple[AliceBits, int]:
    """Decode the register stored as [Bob][m1][m0], with Bob optional."""
    value = int(memory.replace(" ", ""), 2)
    return AliceBits(value & 1, (value >> 1) & 1), (value >> 2) & 1


def measure_alice(state: State, *, seed: int = SEED) -> AliceMeasurement:
    """Sample Alice's bits and hold Bob's uncorrected qubit from that shot."""
    circuit = before_measurement(state, 0.0, 2)
    circuit.measure([0, 1], [0, 1])
    # Saving the full state makes Aer retain the collapse of Alice's qubits.
    # A save on Bob alone can be moved before the terminal measurements.
    circuit.save_density_matrix()
    result = run_circuits(circuit, shots=1, seed=seed, memory=True)
    bits, _ = decode_memory(result.get_memory(0)[0])
    bob_before = partial_trace(result.data(0)["density_matrix"], [0, 1])
    return AliceMeasurement(bits, bob_before)


def complete_teleportation(measurement: AliceMeasurement) -> DensityMatrix:
    """Resume from the held qubit once Alice's sampled bits are sent."""
    circuit = QuantumCircuit(1)
    circuit.set_density_matrix(measurement.bob_before)
    circuit.compose(correction_circuit(measurement.bits), inplace=True)
    circuit.save_density_matrix()
    return run_circuits(circuit, shots=1).data(0)["density_matrix"]


def state_match(state: State, output: DensityMatrix) -> float:
    vector = input_vector(state)
    fidelity = np.vdot(vector, output.data @ vector).real
    return float(np.clip(fidelity, 0, 1))


def bloch_vector(output: DensityMatrix) -> tuple[float, float, float]:
    """Return the X, Y and Z expectation values of a single-qubit state."""
    rho = output.data
    return float(2 * rho[0, 1].real), float(-2 * rho[0, 1].imag), float((rho[0, 0] - rho[1, 1]).real)


def simulate_exact(state: State, strength: float = 0.0, *, noise_type: str = "Depolarizing") -> ExactResult:
    """Project Aer’s pre-measurement state into all four Alice outcomes."""
    circuit = before_measurement(state, strength, 0, noise_type=noise_type)
    circuit.save_density_matrix()
    full_state = run_circuits(circuit, shots=1).data(0)["density_matrix"].data

    branches = []
    averaged_output = np.zeros((2, 2), dtype=complex)
    for m0, m1 in product((0, 1), repeat=2):
        bits = AliceBits(m0, m1)
        # Qiskit orders basis states as |q2 q1 q0>. Select the two Bob indices
        # with Alice's q0 and q1 fixed to this outcome.
        alice_index = m0 + 2 * m1
        indices = [alice_index, alice_index + 4]
        block = full_state[np.ix_(indices, indices)]
        probability = float(np.trace(block).real)
        bob_before = DensityMatrix(block / probability)
        bob_after = bob_before.evolve(correction_circuit(bits))
        averaged_output += probability * bob_after.data
        branches.append(Branch(bits, probability, bob_before, bob_after))

    output = DensityMatrix(averaged_output)
    probabilities = np.clip(output.probabilities(), 0, 1)
    return ExactResult(tuple(branches), output, probabilities, state_match(state, output))


def extrapolate_zero_noise(state: State, strength: float, *,
                           noise_type: str = "Depolarizing") -> MitigationResult:
    """Estimate fidelity at zero noise using only two noisy circuit outputs."""
    if not 0 < strength <= 1:
        raise ValueError("Choose a noise strength above 0 and at most 1.")
    return extrapolate_zero_noise_sweep(state, [strength], noise_type=noise_type)[0]


def extrapolate_zero_noise_sweep(
    state: State, strengths: list[float], *, noise_type: str = "Depolarizing",
    shots: int | None = None, seed: int = SEED,
) -> list[MitigationResult]:
    """Fit two positive noise levels using exact or sampled circuit results."""
    if shots is not None and shots < 2:
        raise ValueError("Use at least two shots for a sampled estimate.")

    ideal = simulate_exact(state, noise_type=noise_type).fidelity
    needed = (set(strengths) | {strength / 2 for strength in strengths}) - {0.0}
    levels = sorted(needed)
    scores = {0.0: ideal}
    if shots is None:
        for level in levels:
            scores[level] = simulate_exact(state, level, noise_type=noise_type).fidelity
    elif levels:
        counts = sample_fidelity_counts(state, levels, shots=shots, noise_type=noise_type, seed=seed)
        scores.update((level, successes / shots) for level, (successes, _) in zip(levels, counts))

    results = []
    for strength in strengths:
        raw = scores[strength]
        half = scores[strength / 2]
        # Independent sets of shots enter the intercept with weights -1 and 2.
        error = 0.0
        if shots is not None and strength > 0:
            error = float(np.sqrt((raw * (1 - raw) + 4 * half * (1 - half)) / shots))
        results.append(MitigationResult(raw, half, 2 * half - raw, ideal, error))
    return results


def bob_counts(measured: dict[str, int]) -> tuple[int, int]:
    counts = [0, 0]
    for memory, count in measured.items():
        _, bob = decode_memory(memory)
        counts[bob] += count
    return counts[0], counts[1]


def sample_bob(state: State, shots: int = 1024, *, seed: int = SEED) -> tuple[int, int]:
    circuit = build_circuit(state, measure_bob=True)
    return bob_counts(run_circuits(circuit, shots=shots, seed=seed).get_counts(0))


def detector_noise_model() -> NoiseModel:
    """Add incorrect reports to Bob's measurement alone."""
    model = NoiseModel()
    model.add_readout_error(ReadoutError([
        [1 - DETECTOR_ZERO_TO_ONE, DETECTOR_ZERO_TO_ONE],
        [DETECTOR_ONE_TO_ZERO, 1 - DETECTOR_ONE_TO_ZERO],
    ]), [BOB])
    return model


def calibrate_detector(*, seed: int = SEED) -> NDArray[np.float64]:
    """Estimate columns of P(reported outcome | prepared state) from calibration shots."""
    zero, one = QuantumCircuit(3, 3), QuantumCircuit(3, 3)
    one.x(BOB)
    for circuit in (zero, one):
        circuit.measure(BOB, 2)
    result = run_circuits([zero, one], shots=CALIBRATION_SHOTS, seed=seed,
                          noise_model=detector_noise_model())
    return np.column_stack([bob_counts(result.get_counts(index)) for index in (0, 1)]) / CALIBRATION_SHOTS


def readout_adjusted_probability(
    counts: tuple[int, int], calibration: NDArray[np.float64], outcome: int
) -> float:
    reported = np.array(counts) / sum(counts)
    adjusted = np.linalg.solve(calibration, reported)
    return float(np.clip(adjusted[outcome], 0, 1))


def mitigate_readout(state: State, strength: float, *, noise_type: str = "Depolarizing",
                     seed: int = SEED) -> ReadoutResult:
    """Measure overlap with the known input and adjust Bob's detector statistics."""
    return mitigate_readout_sweep(state, [strength], noise_type=noise_type, seed=seed)[0]


def sample_fidelity_counts(
    state: State, strengths: list[float], *, shots: int, noise_type: str, seed: int,
    noise_model: NoiseModel | None = None,
) -> list[tuple[int, int]]:
    """Count measurement outcomes when checking if Bob matches the known input."""
    # Undo the known input preparation on Bob, so outcome 0 measures overlap.
    preparation = QuantumCircuit(1)
    prepare_input(preparation, state)
    measurement_basis = preparation.inverse()
    circuits = []
    for strength in strengths:
        circuit = build_circuit(state, strength, noise_type=noise_type)
        circuit.compose(measurement_basis, [BOB], inplace=True)
        circuit.add_register(ClassicalRegister(1, "bob"))
        circuit.measure(BOB, 2)
        circuits.append(circuit)

    measured = run_circuits(circuits, shots=shots, seed=seed, noise_model=noise_model)
    return [bob_counts(measured.get_counts(index)) for index in range(len(circuits))]


def mitigate_readout_sweep(
    state: State, strengths: list[float], *, noise_type: str = "Depolarizing", seed: int = SEED
) -> list[ReadoutResult]:
    """Measure all strengths with the same detector calibration."""
    counts_by_strength = sample_fidelity_counts(
        state, strengths, shots=READOUT_SHOTS, noise_type=noise_type, seed=seed + 1,
        noise_model=detector_noise_model(),
    )
    calibration = calibrate_detector(seed=seed)
    results = []
    for strength, counts in zip(strengths, counts_by_strength):
        reference = simulate_exact(state, strength, noise_type=noise_type).fidelity
        results.append(ReadoutResult(counts[0] / READOUT_SHOTS,
                                     readout_adjusted_probability(counts, calibration, 0),
                                     reference, calibration))
    return results


def encode_ascii(message: str) -> str:
    if not 1 <= len(message) <= MESSAGE_LIMIT:
        raise ValueError(f"Enter between 1 and {MESSAGE_LIMIT} ASCII characters.")
    try:
        return "".join(f"{byte:08b}" for byte in message.encode("ascii"))
    except UnicodeEncodeError as error:
        raise ValueError(
            "Use basic ASCII characters, such as English letters, digits or punctuation."
        ) from error


def bits_to_bytes(bits: str) -> bytes:
    if len(bits) % 8 or set(bits) - {"0", "1"}:
        raise ValueError("Binary text must contain whole bytes of 0s and 1s.")
    return bytes(int(bits[index:index + 8], 2) for index in range(0, len(bits), 8))


def display_bytes(data: bytes) -> str:
    return "".join(chr(byte) if 32 <= byte <= 126 else f"\\x{byte:02X}" for byte in data)


def send_message(message: str, strength: float = 0.0, *, noise_type: str = "Depolarizing",
                 readout_error: bool = False, seed: int = SEED,
                 encoding_state: str = "zero") -> MessageResult:
    sent_bits = encode_ascii(message)
    preparation = QuantumCircuit(1)
    prepare_input(preparation, encoding_state)
    decoder = preparation.inverse()
    bit_circuits = {
        str(bit): build_circuit(state, strength, measure_bob=True, noise_type=noise_type,
                                measurement_basis=decoder)
        for bit, state in enumerate((encoding_state, MESSAGE_PARTNERS[encoding_state]))
    }
    # One experiment and one shot per bit, each with its own three fresh qubits.
    circuits = [bit_circuits[bit] for bit in sent_bits]
    model = detector_noise_model() if readout_error else None
    result = run_circuits(circuits, shots=1, seed=seed, memory=True, noise_model=model)
    received = []
    for index, sent in enumerate(sent_bits):
        alice, bob = decode_memory(result.get_memory(index)[0])
        received.append(MessageBit(int(sent), alice, bob))
    return MessageResult(tuple(received))


def extrapolate_message_accuracy(message: MessageResult, strength: float,
                                 *, noise_type: str, encoding_state: str = "zero") -> tuple[float, float]:
    raw = estimate = 0.0
    sent_bits = message.sent_binary
    for bit, state in enumerate((encoding_state, MESSAGE_PARTNERS[encoding_state])):
        weight = sent_bits.count(str(bit)) / len(sent_bits)
        if weight:
            result = extrapolate_zero_noise(state, strength, noise_type=noise_type)
            raw += weight * result.raw_fidelity
            estimate += weight * result.estimated_fidelity
    return raw, estimate


def adjust_message_readout(message: MessageResult, *, seed: int = SEED) -> float:
    calibration = calibrate_detector(seed=seed)
    adjusted = 0.0
    for bit in (0, 1):
        received = [row.received for row in message.bits if row.sent == bit]
        if received:
            counts = (received.count(0), received.count(1))
            adjusted += len(received) * readout_adjusted_probability(counts, calibration, bit)
    return adjusted / len(message.bits)
