import numpy as np
import pandas as pd
from core.teleportation import exact_output
from core.quantum_states import STATES
from core.noise_models import NoiseSpec, MODELS, LOCATIONS
from core.metrics import fidelity, purity, probabilities, bloch_vector


def noise_sweep(state, strengths=None, location=LOCATIONS[0], models=MODELS):
    strengths = np.linspace(0, 1, 11) if strengths is None else strengths
    rows = []
    for model in models:
        for p in strengths:
            rho = exact_output(state, NoiseSpec(model, float(p), location))
            x, y, z = bloch_vector(rho)
            rows.append(dict(model=model, strength=p, location=location, fidelity=fidelity(state, rho),
                             purity=purity(rho), p0=probabilities(rho)[0], x=x, y=y, z=z,
                             alpha_real=float(state[0].real),alpha_imag=float(state[0].imag),
                             beta_real=float(state[1].real),beta_imag=float(state[1].imag)))
    return pd.DataFrame(rows)


def state_dependence(model="Phase flip", p=.25, location=LOCATIONS[0]):
    return pd.DataFrame([dict(state=name, model=model, strength=p,
        fidelity=fidelity(state, exact_output(state, NoiseSpec(model, p, location)))) for name, state in STATES.items()])


def repeated_noise_trials(state, spec, basis="Z", shots=1024, trials=5, seed=42):
    from core.mitigation import measure_observable
    from core.metrics import observable
    if not 2 <= trials <= 30:
        raise ValueError("Use 2-30 repeated trials.")
    rho = exact_output(state, spec)
    target = observable(rho, basis)
    rows=[]
    for i in range(trials):
        sample=measure_observable(state, spec, basis, shots, seed+i*101)
        rows.append(dict(trial=i+1, seed=seed+i*101, shots=shots, basis=basis,
            model=spec.model,strength=spec.strength,location=spec.location,
            exact_fidelity=fidelity(state,rho), exact_observable=target,
            measured=sample["value"], stderr=sample["stderr"], absolute_error=abs(sample["value"]-target)))
    return pd.DataFrame(rows)
