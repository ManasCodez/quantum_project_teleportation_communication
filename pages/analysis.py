import numpy as np
import streamlit as st
from ui import heading, get_state, noise_controls, export_data
from experiments.ideal_experiment import run_ideal
from experiments.noise_sweep import noise_sweep, state_dependence
from experiments.benchmark import classical_benchmark
from experiments.mitigation_comparison import repeated_trials
from visualizations.plots import line_chart
import plotly.express as px

heading("05 / REPRODUCIBLE RESEARCH", "Comparative experimental analysis",
        "Generate real result tables, compare state dependence, and quantify statistical variation. Exact state fidelity and sampled observable estimates are reported separately.")
experiment = st.selectbox("Experiment", ["1 · Ideal teleportation", "2 · Noise comparison", "3 · State dependence",
    "4 · Error mitigation", "5 · Noise probability sweep", "6 · Repeated trials", "7 · Classical benchmark"])
spec = noise_controls("analysis")
points = st.select_slider("Sweep points / ensemble sample count", [5, 11, 21, 50, 100], value=11)
trials = st.slider("Repeated measurement trials", 2, 15, 5)
if st.button("Run selected experiment", type="primary"):
    with st.spinner("Running experiment…"):
        if experiment.startswith("1"):
            frame = run_ideal()
        elif experiment.startswith(("2", "5")):
            frame = noise_sweep(get_state(), np.linspace(0, 1, min(points, 31)), spec.location,
                                models=(spec.model,) if experiment.startswith("5") else ("Bit flip", "Phase flip", "Depolarizing", "Amplitude damping"))
        elif experiment.startswith("3"):
            frame = state_dependence(spec.model, spec.strength, spec.location)
        elif experiment.startswith(("4", "6")):
            frame = repeated_trials(get_state(), spec, "Z", int(st.session_state.shots), trials, int(st.session_state.seed))
        else:
            frame = classical_benchmark(spec, max(30, points), int(st.session_state.seed))
        st.session_state.experiment_frame = frame
        st.session_state.experiment_label = f"{experiment} · {st.session_state.input_name} · {spec.model} p={spec.strength:.2f} · {spec.location} · shots={st.session_state.shots} · seed={st.session_state.seed}"
frame = st.session_state.get("experiment_frame")
if frame is not None:
    st.caption("SAVED DATA · " + st.session_state.experiment_label)
    if "raw_error" in frame:
        chart = px.line(frame, x="trial", y=["raw_error", "mitigated_error"], markers=True, template="plotly_dark", title="Observable estimation error across independent trials")
        a, b, c = st.columns(3)
        a.metric("Raw estimate SD", f"{frame.raw.std(ddof=1):.5f}")
        b.metric("Mitigated estimate SD", f"{frame.mitigated.std(ddof=1):.5f}")
        c.metric("Trials improved", f"{frame.improved.sum()} / {len(frame)}")
        st.caption("Recalibration and shot sampling are repeated with distinct seeds. Error is measured against the noisy-state readout target, not against a restored quantum state.")
    elif "sample" in frame:
        chart = px.histogram(frame, x="fidelity", template="plotly_dark", title="Fidelity over Haar-uniform pure input states")
        chart.add_vline(x=2/3, line_color="#ffb568", line_dash="dash", annotation_text="Classical average benchmark")
        mean, se = frame.fidelity.mean(), frame.fidelity.std(ddof=1)/np.sqrt(len(frame))
        st.metric("Uniform-ensemble mean fidelity", f"{mean:.6f}")
        st.caption(f"Monte Carlo ensemble SE = {se:.6f}; this quantifies input sampling, not quantum measurement shots. Approximate 95% interval: [{mean-1.96*se:.5f}, {mean+1.96*se:.5f}].")
        st.info("The 2/3 limit assumes a single uniformly random unknown pure qubit, measure-and-prepare communication, and no shared entanglement. It constrains an ensemble average, not individual states. Finite simulation averages alone do not certify an optical device.")
    elif "strength" in frame and "state" not in frame:
        chart = line_chart(frame)
        st.metric("Mean over selected sweep points", f"{frame.fidelity.mean():.5f}")
        st.caption("This mean pools the explicitly selected models and strengths. It is not a uniform-state benchmark.")
    else:
        chart = px.bar(frame, x="state", y="fidelity", color="state", template="plotly_dark", title="Calculated fidelity by input polarization")
        chart.update_yaxes(range=[0, 1.05])
        st.metric("Six-state mean fidelity", f"{frame.fidelity.mean():.6f}")
        st.caption("Six-state mean uses equally weighted Pauli eigenstates. Between-state dispersion is not repeated-shot uncertainty.")
    st.plotly_chart(chart, width="stretch")
    st.dataframe(frame, hide_index=True, width="stretch")
    export_data(frame, chart, "comparative_analysis")
