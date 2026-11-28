import pandas as pd
from core.quantum_states import STATES
from core.teleportation import exact_output
from core.metrics import fidelity, purity, bloch_vector


def run_ideal():
    rows = []
    for name, state in STATES.items():
        rho = exact_output(state)
        x, y, z = bloch_vector(rho)
        rows.append(dict(state=name, fidelity=fidelity(state, rho), purity=purity(rho), x=x, y=y, z=z))
    return pd.DataFrame(rows)
