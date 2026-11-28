import numpy as np
import streamlit as st
from ui import heading, get_state, state_table, state_summary
from core.quantum_states import density, apply_gate
from core.metrics import purity
from visualizations.bloch_sphere import bloch_sphere

heading("02 / QUANTUM STATE GEOMETRY", "Interactive 3D Bloch sphere",
        "Rotate, zoom, and inspect a qubit. Each gate transforms the density matrix, including mixed states imported from the noise laboratory.")
signature = tuple(get_state())
if st.session_state.get("bloch_input_signature") != signature:
    st.session_state.bloch_rho = density(get_state())
    st.session_state.gate_history = []
    st.session_state.bloch_input_signature = signature
controls, view = st.columns([1, 2])
with controls:
    st.markdown("### Quantum gate console")
    gate = st.selectbox("Apply gate", ["X", "Y", "Z", "H", "S", "T", "Rx", "Ry", "Rz"])
    angle = st.slider("Rotation angle (degrees)", -360, 360, 45, disabled=not gate.startswith("R"))
    if st.button("Apply quantum gate", type="primary", width="stretch"):
        st.session_state.bloch_rho = apply_gate(st.session_state.bloch_rho, gate, np.deg2rad(angle))
        st.session_state.gate_history.append(gate + (f"({angle}°)" if gate.startswith("R") else ""))
    if st.button("Reset to selected input", width="stretch"):
        st.session_state.bloch_rho = density(get_state())
        st.session_state.gate_history = []
    noisy = st.session_state.get("noise_result")
    if st.button("Load Bob's noisy state", disabled=noisy is None, width="stretch"):
        st.session_state.bloch_rho = noisy.output.copy()
        st.session_state.gate_history = ["Imported noisy Bob"]
    st.caption("History: " + (" → ".join(st.session_state.gate_history[-12:]) or "No gates applied"))
    st.metric("State purity", f"{purity(st.session_state.bloch_rho):.6f}")
    st.caption("A mixed state's vector stays inside the sphere. Unitary gates preserve its length and purity.")
with view:
    st.plotly_chart(bloch_sphere(st.session_state.bloch_rho, "Current quantum state"), width="stretch", key="interactive_bloch")
    state_summary(st.session_state.bloch_rho)
st.markdown("### Reference and transformed state")
a, b = st.columns(2)
a.plotly_chart(bloch_sphere(density(get_state()), "Input reference"), width="stretch")
b.plotly_chart(bloch_sphere(st.session_state.bloch_rho, "After gate operations", "#ad92ff"), width="stretch")
st.dataframe(state_table(st.session_state.bloch_rho), width="stretch")
st.caption("Drag to rotate, scroll to zoom; use Plotly's camera controls to pan where supported. |H⟩=|0⟩, |V⟩=|1⟩; circular handedness depends on the propagation convention.")
