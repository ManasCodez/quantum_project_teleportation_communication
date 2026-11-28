"""Rebuild all report evidence from actual circuits: python -m scripts.generate_results."""
import json
from pathlib import Path
from importlib.metadata import version
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from core.quantum_states import STATES
from core.teleportation import simulate
from core.noise_models import NoiseSpec
from core.mitigation import readout_experiment, zero_noise_experiment
from experiments.ideal_experiment import run_ideal
from experiments.noise_sweep import noise_sweep, state_dependence
from experiments.mitigation_comparison import repeated_trials
from experiments.benchmark import classical_benchmark
from visualizations.plots import line_chart

ROOT = Path(__file__).resolve().parents[1]


def main():
    results = ROOT/"results"
    graphs = results/"graphs"
    graphs.mkdir(parents=True, exist_ok=True)
    seed, shots = 42, 4096
    state = STATES["|+i⟩ · circular"]
    frames = {"ideal": run_ideal(), "noise_sweep": noise_sweep(state, np.linspace(0,1,21)),
              "state_dependence": state_dependence("Phase flip", .3),
              "benchmark": classical_benchmark(NoiseSpec("Depolarizing", .3), 150, seed)}
    # Use +Z so the readout target is nonzero and noise bias is visible.
    target = STATES["|0⟩ · H"]
    spec = NoiseSpec("Depolarizing", .15)
    frames["readout_trials"] = repeated_trials(target, spec, "Z", shots, 12, seed)
    frames["zne_trials"] = repeated_trials(target, spec, "Z", shots, 12, seed, "ZNE")
    # A valid failure/variance experiment: no readout bias to remove, finite calibration still fluctuates.
    frames["readout_failure_trials"] = repeated_trials(STATES["|+⟩ · D"], NoiseSpec(strength=0), "Z", 256, 20, seed,
                                                        "Readout", .02, .02)
    nonlinear = NoiseSpec("Amplitude damping", .3, "Local quantum gates")
    frames["zne_nonlinear_trials"] = repeated_trials(target, nonlinear, "Z", shots, 12, seed, "ZNE")
    readout = readout_experiment(target, spec, "Z", shots, 8192, .12, .18, seed)
    zne = zero_noise_experiment(target, spec, "Z", shots, seed)
    frames["readout_calibration"] = pd.DataFrame(readout["calibration"], columns=["prepared_0", "prepared_1"])
    frames["zne_scaling"] = zne["data"]
    for name, frame in frames.items():
        frame.to_csv(results/f"{name}.csv", index=False)
    summary = {
        "ideal_mean_fidelity": frames["ideal"].fidelity.mean(),
        "benchmark_mean": frames["benchmark"].fidelity.mean(),
        "benchmark_se": frames["benchmark"].fidelity.std(ddof=1)/np.sqrt(len(frames["benchmark"])),
        "readout": {k: float(readout[k]) for k in ["raw", "mitigated", "stderr", "raw_stderr", "target", "ideal"]},
        "zne": {k: float(zne[k]) for k in ["raw", "mitigated", "stderr", "raw_stderr", "ideal"]},
    }
    for name in ("readout_trials", "zne_trials", "readout_failure_trials", "zne_nonlinear_trials"):
        f = frames[name]
        summary[name] = dict(trials=len(f), improved=int(f.improved.sum()), raw_sd=float(f.raw.std(ddof=1)),
            mitigated_sd=float(f.mitigated.std(ddof=1)), mean_raw_error=float(f.raw_error.mean()), mean_mitigated_error=float(f.mitigated_error.mean()))
    (results/"summary.json").write_text(json.dumps(summary, indent=2))
    manifest = dict(seed=seed, main_shots=shots, calibration_shots=8192, sweep_state="|+i⟩", sweep_points=21,
                    sweep_location="Quantum communication channel", strengths=[0,1], trials=12,
                    failure_readout=dict(state="|+⟩", basis="Z", shots=256, trials=20, e01=.02, e10=.02),
                    nonlinear_zne=dict(model="Amplitude damping", location="Local quantum gates", strength=.3),
                    versions={p:version(p) for p in ["qiskit", "qiskit-aer", "streamlit", "numpy", "pandas", "scipy", "plotly"]})
    (results/"manifest.json").write_text(json.dumps(manifest, indent=2))
    plt.rcParams.update({"figure.facecolor":"white", "axes.spines.top":False, "axes.spines.right":False, "font.size":10})
    sweep = frames["noise_sweep"]
    fig, ax = plt.subplots(figsize=(8,4.2))
    for (model, sub), color in zip(sweep.groupby("model"), ["#5d3bb5", "#168a8a", "#e08b30", "#486bb7"]):
        ax.plot(sub.strength, sub.fidelity, label=model, color=color, linewidth=2)
    ax.set(xlabel="Channel strength p", ylabel="Exact teleportation fidelity", ylim=(0,1.04), title="Circular input · noise on Bob's shared resource")
    ax.grid(alpha=.18); ax.legend(fontsize=9)
    fig.tight_layout(); fig.savefig(graphs/"noise_sweep.png", dpi=180); plt.close(fig)
    line_chart(sweep).write_html(graphs/"noise_sweep.html", include_plotlyjs=True)
    fig, ax = plt.subplots(figsize=(8,4.2))
    f = frames["state_dependence"]
    ax.bar(["H", "V", "D", "A", "+i", "−i"], f.fidelity, color="#6047b7")
    ax.set(ylim=(0,1.06), ylabel="Fidelity", title="Phase flip p=0.30 · state dependence")
    fig.tight_layout(); fig.savefig(graphs/"state_dependence.png", dpi=180); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8,4.2))
    f = frames["zne_scaling"]
    ax.errorbar(f.scale, f.observable, yerr=f.stderr, fmt="o", capsize=4, label="Measured ±1 SE")
    x = np.linspace(0,3,60); ax.plot(x,zne["mitigated"]+zne["slope"]*x,label="Linear fit")
    ax.axhline(zne["ideal"], color="#de8d2c", ls="--", label="Ideal")
    ax.set(xlabel="Noise scaling factor", ylabel="Z expectation", title="Zero-noise extrapolation · depolarizing channel")
    ax.legend(); fig.tight_layout(); fig.savefig(graphs/"zne.png", dpi=180); plt.close(fig)
    fig, ax = plt.subplots(figsize=(8,4.2))
    f = frames["readout_trials"]
    ax.plot(f.trial, f.raw_error, "o-",label="Raw absolute error")
    ax.plot(f.trial, f.mitigated_error, "o-",label="Mitigated absolute error")
    ax.set(xlabel="Independent trial", ylabel="Error relative to noisy-state target", title="Readout mitigation · repeated calibrations")
    ax.legend(); fig.tight_layout(); fig.savefig(graphs/"readout_trials.png", dpi=180); plt.close(fig)
    result = simulate(target, shots=shots, seed=seed)
    figure = result.circuit.draw("mpl", fold=25, scale=.8)
    figure.savefig(graphs/"teleportation_circuit.png", dpi=170, bbox_inches="tight"); plt.close(figure)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
