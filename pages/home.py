import streamlit as st
from ui import heading, get_state, run_simulation
from core.quantum_states import density
from visualizations.bloch_sphere import bloch_sphere
from visualizations.teleportation_animation import communication_scene

heading("QUANTUM COMMUNICATION / RESEARCH WORKSPACE", "Quantum Teleportation Lab",
        "Interactive simulation of quantum state teleportation, channel noise, and error mitigation. Explore how entanglement and two classical bits reconstruct a polarization qubit.")
left, right = st.columns([1.1, 1])
with left:
    st.markdown("### A state. An entangled pair.\n### A connection beyond intuition.")
    st.write("Prepare Alice's qubit, build a Bell pair, and follow the measured protocol to Bob. Then test how noise changes the result and when mitigation improves the estimates.")
    st.latex(r"|\psi\rangle=\alpha|H\rangle+\beta|V\rangle")
    if st.button("Open teleportation simulator →", type="primary"):
        st.switch_page("pages/teleportation_lab.py")
    st.caption("Gate-based polarization model · real Qiskit circuits · entirely local")
with right:
    st.plotly_chart(bloch_sphere(density(get_state()), "Your selected polarization state"), width="stretch")
a, b, c, d = st.columns(4)
a.metric("Protocol qubits", "03")
b.metric("Classical bits", "02")
c.metric("Noise channels", "04")
d.metric("Mitigation methods", "02")
st.markdown("### Your research pathway")
for columns, items in [(st.columns(3), [("01 / PROTOCOL", "Teleport an unknown state", "Follow each gate, measurement outcome, and conditional correction."),
    ("02 / GEOMETRY", "See the quantum state", "Rotate a Bloch sphere and apply quantum gates to the density matrix."),
    ("03 / NOISE", "Challenge the channel", "Compare stochastic flips, depolarization, and relaxation.")]),
    (st.columns(3), [("04 / MITIGATION", "Improve an estimate", "Calibrate detector errors and extrapolate measured observables."),
    ("05 / EVIDENCE", "Build an experiment", "Sweep noise, repeat trials, and export reproducible measurements."),
    ("06 / FOUNDATIONS", "Connect theory to research", "Distinguish gate teleportation from optical Bell-state discrimination.")])]:
    for col, (number, title, body) in zip(columns, items):
        col.markdown(f'<div class="card"><div class="number">{number}</div><h3>{title}</h3><p>{body}</p></div>', unsafe_allow_html=True)
with st.expander("Research question and objectives"):
    st.write("Can a photon's polarization state be transferred through entanglement and a Bell measurement? How does channel noise affect fidelity, and can selected mitigation methods reduce observable-estimation error?")
    st.write("Objectives: implement teleportation; represent polarization; create and measure entanglement; reconstruct Bob; model noise; analyze fidelity; evaluate mitigation; compare conditions; visualize 3D states; produce experimental findings.")
    if st.button("Calculate ideal reference now"):
        result = run_simulation()
        st.success(f"Actual dynamic circuit executed: fidelity {result.fidelity:.8f}, {result.shots} Bell measurements.")
        communication_scene(result, 7)
