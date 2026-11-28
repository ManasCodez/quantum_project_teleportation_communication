import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui import heading, get_state, noise_controls, export_data, state_table
from core.mitigation import readout_experiment, zero_noise_experiment
from experiments.mitigation_comparison import repeated_trials

heading("04 / BETTER ESTIMATES, MEASURED HONESTLY", "Error mitigation laboratory",
        "Calibrate Bob's readout or extrapolate a measured observable toward zero noise. Compare bias and statistical uncertainty without changing the underlying quantum state.")
method = st.radio("Mitigation technique", ["Readout calibration", "Zero-noise extrapolation"], horizontal=True)
spec = noise_controls("mit", max_strength=.33 if method == "Zero-noise extrapolation" else 1.)
basis = st.selectbox("Measured Pauli observable", ["Z", "X", "Y"], key="mit_basis")
key = "readout_result" if method == "Readout calibration" else "zne_result"
if method == "Readout calibration":
    a, b, c = st.columns(3)
    e01 = a.slider("P(report 1 | true 0)", 0., .4, .12, step=.01)
    e10 = b.slider("P(report 0 | true 1)", 0., .4, .18, step=.01)
    calibration_shots = c.select_slider("Shots per calibration state", [512, 1024, 2048, 4096, 8192, 16384], value=4096)
    st.caption("Bob's basis rotation and calibration state preparation are ideal. Detector errors affect only Bob's final readout; Alice's Bell bits remain ideal classical records.")
else:
    e01, e10 = .12, .18
    st.caption("Simulation-controlled scaling p → sp for s = 1, 2, 3, followed by an ordinary linear fit. This is not hardware gate folding. All scaled strengths remain valid. Nonlinear channel responses can cause extrapolation bias.")
if st.button("Run mitigation experiment", type="primary"):
    try:
        with st.spinner("Executing observable circuits and estimating uncertainty…"):
            if method == "Readout calibration":
                result = readout_experiment(get_state(), spec, basis, int(st.session_state.shots), calibration_shots,
                    e01, e10, int(st.session_state.seed))
            else:
                result = zero_noise_experiment(get_state(), spec, basis, int(st.session_state.shots), int(st.session_state.seed))
            result["label"] = f"{basis} · {st.session_state.input_name} · {spec.model} · p={spec.strength:.2f} · {spec.location}"
            st.session_state[key] = result
    except ValueError as exc:
        st.error(str(exc))
result = st.session_state.get(key)
if result is not None:
    st.caption("SAVED EXPERIMENT · " + result["label"])
    target = result["target"] if key == "readout_result" else result["ideal"]
    target_label = "Noisy-state observable (readout target)" if key == "readout_result" else "Ideal observable (ZNE target)"
    rows = pd.DataFrame([dict(estimate="Ideal reference", value=result["ideal"], stderr=0., absolute_error=abs(result["ideal"]-target)),
        dict(estimate=target_label, value=target, stderr=0., absolute_error=0.),
        dict(estimate="Noisy measured", value=result["raw"], stderr=result["raw_stderr"], absolute_error=abs(result["raw"]-target)),
        dict(estimate="Mitigated estimate", value=result["mitigated"], stderr=result["stderr"], absolute_error=abs(result["mitigated"]-target))])
    a, b, c = st.columns(3)
    a.metric("Ideal reference", f"{result['ideal']:+.4f}")
    b.metric("Noisy measured", f"{result['raw']:+.4f}", help="Uncertainty is one estimated standard error.")
    c.metric("Mitigated estimate", f"{result['mitigated']:+.4f}")
    st.dataframe(rows, hide_index=True, width="stretch")
    raw_error, mitigated_error = abs(result["raw"]-target), abs(result["mitigated"]-target)
    improvement = (1-mitigated_error/raw_error)*100 if raw_error > 1e-10 else None
    st.write(f"Relative error reduction: {improvement:+.1f}%" if improvement is not None else "Relative improvement is undefined when the raw error is zero.")
    if mitigated_error >= raw_error:
        st.warning("Mitigation did not improve this run. Calibration noise, sampling variance, or extrapolation bias can outweigh bias reduction.")
    if key == "readout_result":
        left, right = st.columns(2)
        left.markdown("**Measured confusion matrix**")
        left.dataframe(pd.DataFrame(result["calibration"], index=["observed 0", "observed 1"], columns=["prepared 0", "prepared 1"]))
        right.markdown("**Corrected quasi-probabilities**")
        right.write(result["quasi"])
        right.caption(f"Bootstrap SE: {result['stderr']:.4f}; 95% percentile interval: [{result['ci95'][0]:.4f}, {result['ci95'][1]:.4f}]. Resampling includes data and finite calibration counts.")
        chart = go.Figure(go.Bar(x=["Raw", "Mitigated", "Target"], y=[result["raw"], result["mitigated"], target],
            error_y=dict(type="data", array=[result["raw_stderr"], result["stderr"], 0]), marker_color=["#ad92ff", "#56e4dc", "#ffb568"]))
        chart.update_layout(template="plotly_dark", title="Observable estimates · ±1 standard error", paper_bgcolor="rgba(0,0,0,0)")
    else:
        frame = result["data"]
        chart = go.Figure(go.Scatter(x=frame.scale, y=frame.observable, mode="markers", name="Actual measurements",
            error_y=dict(type="data", array=frame.stderr), marker=dict(color="#56e4dc", size=10)))
        x = np.linspace(0, 3, 100)
        chart.add_trace(go.Scatter(x=x, y=result["mitigated"]+result["slope"]*x, name="Linear extrapolation", line=dict(color="#ad92ff")))
        chart.add_hline(y=result["ideal"], line_dash="dash", line_color="#ffb568", annotation_text="Ideal")
        chart.update_layout(template="plotly_dark", xaxis_title="Noise scale s", yaxis_title="Pauli expectation", paper_bgcolor="rgba(0,0,0,0)")
        st.dataframe(frame, hide_index=True)
        st.caption("Propagated sampling SE assumes independent scaled runs; it does not include fit-model bias. Values outside [−1,1] are retained as statistical estimates.")
    st.plotly_chart(chart, width="stretch")
    export_data(rows, chart, key)
    with st.expander("Underlying physical state (unchanged by estimation)"):
        st.dataframe(state_table(result["physical_output"]))
        st.write("Readout mitigation targets the noisy state's measurement probabilities. ZNE targets the zero-noise observable. Neither result is automatically a physical reconstructed density matrix, and teleportation's X/Z feed-forward is not quantum error correction.")
st.divider()
st.markdown("### Repeated trials and failure cases")
trials = st.slider("Independent trials", 2, 15, 5)
if st.button("Measure trial-to-trial variation"):
    with st.spinner("Repeating complete calibration / observable experiments…"):
        st.session_state.mit_trials = repeated_trials(get_state(), spec, basis, int(st.session_state.shots), trials,
            int(st.session_state.seed), "Readout" if method == "Readout calibration" else "ZNE", e01, e10)
if "mit_trials" in st.session_state:
    frame = st.session_state.mit_trials
    st.dataframe(frame, hide_index=True, width="stretch")
    st.write(f"Improved in {int(frame.improved.sum())}/{len(frame)} trials. Standard deviation: raw {frame.raw.std(ddof=1):.5f}, mitigated {frame.mitigated.std(ddof=1):.5f}.")
    export_data(frame, prefix="mitigation_trials")
