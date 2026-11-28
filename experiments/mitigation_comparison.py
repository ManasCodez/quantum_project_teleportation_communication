import pandas as pd
from core.mitigation import readout_experiment, zero_noise_experiment


def repeated_trials(state, spec, basis="Z", shots=1024, trials=5, seed=42, method="Readout", e01=.12, e10=.18):
    if not 2 <= trials <= 30:
        raise ValueError("Trials must be in [2, 30].")
    rows = []
    for i in range(trials):
        if method == "Readout":
            result = readout_experiment(state, spec, basis, shots, shots*2, e01, e10, seed+i*101)
            target = result["target"]
        elif method == "ZNE":
            result = zero_noise_experiment(state, spec, basis, shots, seed+i*101)
            target = result["ideal"]
        else:
            raise ValueError("Unknown mitigation method.")
        raw_error, mitigated_error = abs(result["raw"]-target), abs(result["mitigated"]-target)
        rows.append(dict(trial=i+1, seed=seed+i*101, method=method, model=spec.model,strength=spec.strength,
            location=spec.location,basis=basis,shots=shots,e01=e01 if method=="Readout" else None,
            e10=e10 if method=="Readout" else None,alpha_real=float(state[0].real),alpha_imag=float(state[0].imag),
            beta_real=float(state[1].real),beta_imag=float(state[1].imag),target=target, ideal=result["ideal"],
            raw=result["raw"], mitigated=result["mitigated"], raw_error=raw_error,
            mitigated_error=mitigated_error, stderr=result["stderr"], improved=mitigated_error<raw_error))
    return pd.DataFrame(rows)
