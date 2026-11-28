import numpy as np
import pandas as pd
from core.quantum_states import custom_state
from core.teleportation import exact_output
from core.metrics import fidelity
from core.noise_models import NoiseSpec


def classical_benchmark(spec=NoiseSpec(), samples=80, seed=42):
    """Haar-uniform pure qubits: cos(theta) uniform, phi uniform."""
    if not isinstance(samples, int) or samples < 2 or samples > 2000:
        raise ValueError("Use 2-2000 ensemble samples.")
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(samples):
        theta, phi = np.arccos(rng.uniform(-1, 1)), rng.uniform(0, 2*np.pi)
        state = custom_state(theta, phi)
        rows.append(dict(sample=i+1, theta=theta, phi=phi, model=spec.model,strength=spec.strength,
                         location=spec.location,seed=seed,fidelity=fidelity(state, exact_output(state, spec))))
    return pd.DataFrame(rows)
