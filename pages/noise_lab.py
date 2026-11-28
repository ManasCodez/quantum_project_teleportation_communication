import numpy as np
import streamlit as st
from ui import heading, get_state, noise_controls, run_simulation, compare_states, state_table, export_data
from core.quantum_states import density
from experiments.noise_sweep import noise_sweep, repeated_noise_trials
from visualizations.bloch_sphere import bloch_sphere
from visualizations.circuit_viewer import show_circuit
from visualizations.plots import line_chart

heading("03 / CHANNEL STRESS TEST", "Quantum noise laboratory",
        "Expose the protocol to four physical quantum channels. Inspect where each channel acts and how the reconstructed polarization depends on the input.")
spec = noise_controls()
if st.button("Run noisy teleportation", type="primary"):
    with st.spinner("Propagating the noisy circuit…"):
        st.session_state.noise_result = run_simulation(spec)
result = st.session_state.get("noise_result")
if result is not None:
    if result.noise != spec:
        st.info("Showing the saved run below. Run again to apply the new channel settings.")
    st.caption(f"SAVED RUN · {result.noise.model} · p={result.noise.strength:.2f} · {result.noise.location} · {result.shots} shots · seed {result.seed}")
    compare_states(result.state, result.output, "noise")
    with st.expander("Ideal output, density matrix, and explicit noise locations"):
        a, b = st.columns(2)
        a.plotly_chart(bloch_sphere(density(result.state), "Ideal Bob reference"), width="stretch")
        b.dataframe(state_table(result.output), width="stretch")
        st.caption("Labeled Kraus instruction boxes mark noise. They are intentionally retained in the displayed circuit.")
        show_circuit(result.circuit)
        st.write("Bell outcomes (m0m1):", result.counts)
st.divider()
st.markdown("### Channel-response experiment")
points = st.select_slider("Sweep points", [5, 11, 21], value=11)
if st.button("Calculate all four noise curves"):
    with st.spinner("Calculating exact density matrices for every sweep point…"):
        st.session_state.noise_sweep_frame = noise_sweep(get_state(), np.linspace(0, 1, points), spec.location)
        st.session_state.noise_sweep_label = f"{st.session_state.input_name} · {spec.location}"
if "noise_sweep_frame" in st.session_state:
    frame = st.session_state.noise_sweep_frame
    st.caption(st.session_state.noise_sweep_label + " · exact ensemble metrics, no shot uncertainty")
    chart = line_chart(frame, title="Calculated fidelity versus channel strength")
    st.plotly_chart(chart, width="stretch")
    st.dataframe(frame, hide_index=True, width="stretch")
    export_data(frame, chart, "noise_sweep")
st.info("Noise sensitivity depends on the state and channel location. A phase flip preserves Z eigenstates; a bit flip preserves X eigenstates. Relaxation on an entangled resource need not act like direct relaxation on the teleported input.")
st.markdown("### Repeated noisy measurements")
a,b=st.columns(2)
basis=a.selectbox("Trial observable", ["Z", "X", "Y"])
trials=b.slider("Number of repeated trials", 2, 15, 5)
if st.button("Run repeated noisy trials"):
    st.session_state.noise_trials = repeated_noise_trials(get_state(),spec,basis,int(st.session_state.shots),trials,int(st.session_state.seed))
    st.session_state.noise_trials_label = f"{st.session_state.input_name} · {spec.model} · p={spec.strength:.2f} · {spec.location}"
if "noise_trials" in st.session_state:
    frame=st.session_state.noise_trials
    st.caption("SAVED TRIALS · "+st.session_state.noise_trials_label)
    st.dataframe(frame,hide_index=True,width="stretch")
    st.write(f"Observable mean = {frame.measured.mean():.5f}; sample SD = {frame.measured.std(ddof=1):.5f}. Exact state fidelity remains fixed; variation is from measurement shots.")
    export_data(frame,prefix="noise_trials")
