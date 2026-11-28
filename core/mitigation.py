"""Observable-estimation experiments. No density matrix is 'repaired'."""
import numpy as np
import pandas as pd
from qiskit import QuantumCircuit, ClassicalRegister, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError
from .teleportation import build_circuit, exact_output, validate_sampling
from .noise_models import NoiseSpec
from .metrics import observable
from .quantum_states import density


def readout_matrix(e01, e10):
    if not all(np.isfinite(e) and 0 <= e <= 1 for e in (e01, e10)):
        raise ValueError("Readout probabilities must lie in [0, 1].")
    # Columns are prepared true values, rows observed values.
    return np.array([[1-e01, e10], [e01, 1-e10]], float)


def _model(e01, e10, qubit):
    model = NoiseModel()
    model.add_readout_error(ReadoutError(readout_matrix(e01, e10).T), [qubit])
    return model


def _counts(qc, shots, seed, model=None):
    sim = AerSimulator(method="density_matrix", noise_model=model, max_parallel_threads=1)
    result = sim.run(transpile(qc, sim, optimization_level=0), shots=shots, seed_simulator=seed).result()
    if not result.success:
        raise RuntimeError(result.status)
    return result.get_counts()


def calibrate_readout(e01=.12, e10=.18, shots=2048, seed=42):
    validate_sampling(shots, seed)
    columns = []
    for prepared in (0, 1):
        qc = QuantumCircuit(1, 1)
        if prepared:
            qc.x(0)
        qc.measure(0, 0)
        counts = _counts(qc, shots, seed+prepared, _model(e01, e10, 0))
        columns.append(np.array([counts.get("0", 0), counts.get("1", 0)])/shots)
    matrix = np.column_stack(columns)
    if np.linalg.cond(matrix) > 100:
        raise ValueError("Readout calibration is ill-conditioned; reduce errors or increase calibration shots.")
    return matrix


def measure_observable(state, spec=NoiseSpec(), basis="Z", shots=1024, seed=42, readout=None):
    validate_sampling(shots, seed)
    if basis not in ("X", "Y", "Z"):
        raise ValueError("Basis must be X, Y, or Z.")
    qc = build_circuit(state, spec)
    bob = ClassicalRegister(1, "bob_readout")
    qc.add_register(bob)
    if basis == "X":
        qc.h(2)
    elif basis == "Y":
        qc.sdg(2)
        qc.h(2)
    qc.measure(2, bob[0])
    model = _model(*readout, 2) if readout is not None else None
    counts = _counts(qc, shots, seed, model)
    # Last-added register is leftmost in the formatted classical count string.
    zeros = sum(n for key, n in counts.items() if key.replace(" ", "")[0] == "0")
    probs = np.array([zeros, shots-zeros], float)/shots
    value = float(probs[0]-probs[1])
    se = float(np.sqrt(max(0, 1-value**2)/shots))
    return {"value": value, "stderr": se, "probabilities": probs, "shots": shots}


def mitigate_probabilities(probabilities, calibration):
    p = np.asarray(probabilities, float)
    a = np.asarray(calibration, float)
    if p.shape != (2,) or a.shape != (2, 2) or not np.all(np.isfinite(a)):
        raise ValueError("Expected two probabilities and a finite 2 x 2 calibration.")
    if np.any(p < 0) or not np.isclose(p.sum(), 1) or np.any(a < 0) or not np.allclose(a.sum(axis=0), 1):
        raise ValueError("Probabilities and calibration columns must be normalized and nonnegative.")
    if np.linalg.cond(a) > 100:
        raise ValueError("Ill-conditioned calibration cannot be stably inverted.")
    return np.linalg.solve(a, p)  # Quasi-probabilities deliberately not clipped.


def readout_experiment(state, spec=NoiseSpec(), basis="Z", shots=2048,
                       calibration_shots=4096, e01=.12, e10=.18, seed=42, bootstraps=200):
    calibration = calibrate_readout(e01, e10, calibration_shots, seed)
    measured = measure_observable(state, spec, basis, shots, seed+10, (e01, e10))
    quasi = mitigate_probabilities(measured["probabilities"], calibration)
    estimate = float(quasi[0]-quasi[1])
    rng = np.random.default_rng(seed+20)
    samples = []
    for _ in range(bootstraps):
        a = np.column_stack([rng.multinomial(calibration_shots, calibration[:, j])/calibration_shots for j in (0, 1)])
        p = rng.multinomial(shots, measured["probabilities"])/shots
        if np.linalg.cond(a) <= 100:
            q = np.linalg.solve(a, p)
            samples.append(q[0]-q[1])
    physical = exact_output(state, spec)
    target = observable(physical, basis)
    ideal = observable(density(state), basis)
    se = float(np.std(samples, ddof=1)) if len(samples) > 1 else float("nan")
    return {"calibration": calibration, "quasi": quasi, "raw": measured["value"],
            "raw_stderr": measured["stderr"], "mitigated": estimate, "stderr": se,
            "ci95": np.quantile(samples, [.025, .975]) if samples else [np.nan, np.nan],
            "target": target, "ideal": ideal, "physical_output": physical.copy(),
            "shots": shots, "calibration_shots": calibration_shots, "valid_bootstraps": len(samples)}


def zero_noise_experiment(state, spec, basis="Z", shots=2048, seed=42, scales=(1., 2., 3.)):
    scales = np.asarray(scales, float)
    if scales.ndim != 1 or len(scales) < 3 or not np.all(np.isfinite(scales)) or np.any(scales < 1) or len(np.unique(scales)) != len(scales):
        raise ValueError("Use at least three distinct finite scale factors >= 1.")
    if spec.strength * max(scales) > 1:
        raise ValueError("Scaled channel strength exceeds 1; reduce base noise.")
    rows = []
    for i, scale in enumerate(scales):
        scaled = NoiseSpec(spec.model, float(spec.strength*scale), spec.location)
        estimate = measure_observable(state, scaled, basis, shots, seed+i)
        rows.append({"scale": scale, "strength": scaled.strength, "observable": estimate["value"],
                     "stderr": estimate["stderr"], "shots": shots})
    frame = pd.DataFrame(rows)
    design = np.column_stack([np.ones(len(scales)), scales])
    weights = np.linalg.pinv(design)[0]
    intercept, slope = np.linalg.lstsq(design, frame.observable.to_numpy(), rcond=None)[0]
    se = float(np.sqrt(np.sum(weights**2*frame.stderr.to_numpy()**2)))
    return {"data": frame, "mitigated": float(intercept), "slope": float(slope), "stderr": se,
            "raw": float(frame.observable.iloc[0]), "raw_stderr": float(frame.stderr.iloc[0]),
            "ideal": observable(density(state), basis), "physical_output": exact_output(state, spec),
            "weights": weights}
