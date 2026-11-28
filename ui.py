"""Shared presentation helpers; quantum calculations stay in core/."""
import numpy as np
import pandas as pd
import streamlit as st
from core.quantum_states import STATES, custom_state, density
from core.metrics import bloch_vector, purity, probabilities, fidelity
from core.noise_models import MODELS, LOCATIONS, DESCRIPTIONS, NoiseSpec
from core.teleportation import simulate
from visualizations.bloch_sphere import bloch_sphere


def heading(eyebrow, title, subtitle):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<p class="subtitle">{subtitle}</p>', unsafe_allow_html=True)


def get_state():
    key = st.session_state.get("input_name", "|+⟩ · D")
    if key == "Custom quantum state":
        return custom_state(np.deg2rad(st.session_state.get("theta", 75)), np.deg2rad(st.session_state.get("phi", 40)))
    return STATES[key].copy()


def global_controls():
    with st.sidebar:
        st.markdown('### ◈ TELEPORTATION LAB')
        st.caption("POLARIZATION QUBIT SIMULATOR")
        st.toggle("Presentation mode", key="presentation_mode", value=False)
        st.divider()
        st.selectbox("Input polarization", [*STATES, "Custom quantum state"], index=2, key="input_name")
        st.slider("θ (degrees)", 0, 180, 75, key="theta", disabled=st.session_state.input_name != "Custom quantum state")
        st.slider("φ (degrees)", 0, 360, 40, key="phi", disabled=st.session_state.input_name != "Custom quantum state")
        st.select_slider("Simulation shots", [256, 512, 1024, 2048, 4096, 8192, 16384], value=1024, key="shots")
        st.number_input("Random seed", 0, 1000000, 42, key="seed")
        st.caption("Shots control sampled measurements. Exact ensemble density metrics do not fluctuate with shots.")
        st.divider()
        st.markdown('<span class="status-dot">●</span> LOCAL SIMULATOR ONLINE', unsafe_allow_html=True)
        st.caption("Qiskit + Aer · 3 qubits · no hardware required")
    # Widget state normally disappears when a conditional widget leaves the tree.
    # Retain angles explicitly so state switching and page navigation are stable.
    state = get_state()
    signature = (*state.real, *state.imag, st.session_state.shots, st.session_state.seed)
    if st.session_state.get("input_signature") != signature:
        for key in ("teleportation_result", "noise_result", "readout_result", "zne_result", "experiment_frame"):
            st.session_state.pop(key, None)
        st.session_state.stage = 0
        st.session_state.animation_playing = False
        st.session_state.input_signature = signature
    if st.session_state.presentation_mode:
        st.markdown('<style>.stMainBlockContainer{max-width:1600px} p,li{font-size:1.12rem!important} [data-testid="stMetricValue"]{font-size:2.5rem}</style>', unsafe_allow_html=True)


def noise_controls(prefix="noise", max_strength=1.):
    saved = st.session_state.get(f"{prefix}_saved_spec", NoiseSpec("Depolarizing", min(.2, max_strength)))
    for suffix, value in (("model", saved.model), ("location", saved.location), ("p", min(saved.strength, max_strength))):
        widget_key = f"{prefix}_{suffix}"
        if widget_key not in st.session_state:
            st.session_state[widget_key] = value
    if st.session_state[f"{prefix}_p"] > max_strength:
        st.session_state[f"{prefix}_p"] = max_strength
    a, b = st.columns(2)
    model = a.selectbox("Noise channel", MODELS, key=f"{prefix}_model")
    location = b.selectbox("Application location", LOCATIONS, key=f"{prefix}_location")
    p = st.slider("Channel strength p", 0., max_strength, step=.01, key=f"{prefix}_p")
    st.caption(DESCRIPTIONS[location])
    if model == "Depolarizing":
        st.caption("Convention: E(ρ) = (1−p)ρ + pI/2. p = 1 is complete mixing.")
    elif model == "Amplitude damping":
        st.caption("Relaxation |1⟩ → |0⟩ with probability p; a two-level relaxation abstraction, not optical photon loss.")
    else:
        st.caption("A stochastic Pauli error with probability p. p = 1 is a deterministic flip, so fidelity need not decrease monotonically.")
    spec = NoiseSpec(model, p, location)
    st.session_state[f"{prefix}_saved_spec"] = spec
    return spec


def run_simulation(spec=NoiseSpec()):
    return simulate(get_state(), spec, int(st.session_state.shots), int(st.session_state.seed))


def state_table(rho):
    return pd.DataFrame([[f"{z.real:.5f}{z.imag:+.5f}j" for z in row] for row in rho],
                        index=["⟨0|", "⟨1|"], columns=["|0⟩", "|1⟩"])


def state_summary(rho):
    x, y, z = bloch_vector(rho)
    st.caption(f"Bloch (x, y, z) = ({x:+.4f}, {y:+.4f}, {z:+.4f}) · length {np.linalg.norm([x,y,z]):.4f}")


def compare_states(state, output, key="compare"):
    left, right = st.columns(2)
    left.plotly_chart(bloch_sphere(density(state), "Alice's original state"), key=f"{key}_alice", width="stretch")
    right.plotly_chart(bloch_sphere(output, "Bob's reconstructed state", "#ad92ff"), key=f"{key}_bob", width="stretch")
    with left:
        state_summary(density(state))
    with right:
        state_summary(output)
    a, b, c = st.columns(3)
    a.metric("State fidelity", f"{fidelity(state, output):.6f}")
    b.metric("Output purity", f"{purity(output):.6f}")
    c.metric("P(Bob = 0)", f"{probabilities(output)[0]:.4f}")


def export_data(frame, chart=None, prefix="experiment"):
    st.download_button("↓ Export data · CSV", frame.to_csv(index=False).encode("utf-8"),
                       file_name=f"{prefix}.csv", mime="text/csv", key=f"{prefix}_csv")
    if chart is not None:
        st.download_button("↓ Export interactive chart · HTML", chart.to_html(include_plotlyjs=True).encode(),
                           file_name=f"{prefix}.html", mime="text/html", key=f"{prefix}_html")
        st.caption("Chart toolbar also exports PNG; downloaded HTML works offline.")
