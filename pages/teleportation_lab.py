import numpy as np
import pandas as pd
import streamlit as st
from ui import heading, get_state, run_simulation, compare_states, state_table
from core.teleportation import STAGES, build_circuit, stage_bob
from visualizations.circuit_viewer import show_circuit
from visualizations.teleportation_animation import animation_controls, animated_result

heading("01 / MEASURED QUANTUM PROTOCOL", "Teleportation simulator",
        "Three qubits, a shared Bell pair, and real classical feed-forward. Follow one sampled measurement branch, then inspect the full output ensemble.")
st.session_state.setdefault("stage", 0)
st.session_state.setdefault("animation_playing", False)
st.session_state.setdefault("animation_speed", 1.)
top = st.columns([3, 1])
if top[0].button("Run Complete Teleportation", type="primary"):
    with st.spinner("Executing measured circuit in Aer…"):
        st.session_state.teleportation_result = run_simulation()
    st.session_state.stage = 7
    st.session_state.animation_playing = False
if top[1].button("Reset", width="stretch"):
    st.session_state.pop("teleportation_result", None)
    st.session_state.stage = 0
    st.session_state.animation_playing = False

with st.expander("Step-by-step execution", expanded=st.session_state.stage < 7):
    st.caption("Stages execute in order. The measured circuit is sampled once and the saved outcome is retained through the animation.")
    cols = st.columns(4)
    for idx, label in enumerate(STAGES[1:], 1):
        if cols[(idx-1) % 4].button(label, disabled=idx != st.session_state.stage+1, key=f"step_{idx}", width="stretch"):
            if "teleportation_result" not in st.session_state:
                st.session_state.teleportation_result = run_simulation()
            st.session_state.stage = idx
            st.rerun()

result = st.session_state.get("teleportation_result")
if result is None:
    st.info("Start with Prepare State, or run the complete protocol.")
    show_circuit(build_circuit(get_state(), stage=0))
    st.stop()
animation_controls()
animated_result(result)
stage = st.session_state.stage
tabs = st.tabs(["State comparison", "Quantum circuit", "Measurement record"])
with tabs[0]:
    output = result.output if stage >= 7 else stage_bob(result, stage)
    st.caption("Exact output ensemble" if stage >= 7 else "Bob's current state, conditioned on the saved Bell outcome after measurement")
    compare_states(result.state, output, "tele")
    a, b = st.columns(2)
    a.latex(r"|\psi\rangle = ("+f"{result.state[0]:.3f}"+r")|0\rangle + ("+f"{result.state[1]:.3f}"+r")|1\rangle")
    b.dataframe(state_table(output), width="stretch")
with tabs[1]:
    st.caption(f"Stage {stage}: {STAGES[stage]} · q0=input, q1=Alice resource, q2=Bob")
    show_circuit(build_circuit(result.state, stage=stage))
with tabs[2]:
    if stage < 4:
        st.info("Bell measurement outcomes are revealed at stage 4.")
    else:
        m0, m1 = result.outcome
        st.metric("Saved Bell outcome · m0 m1", f"{m0} {m1}")
        if stage >= 6:
            gates = [gate for bit, gate in ((m1, "X"), (m0, "Z")) if bit]
            st.write("Executed correction: " + (" then ".join(gates) or "identity") + ".")
        frame = pd.DataFrame([dict(outcome=f"{b['m0']}{b['m1']}", exact_probability=b["probability"],
            count=result.counts.get(f"{b['m0']}{b['m1']}", 0), correction={"00":"I", "01":"X", "10":"Z", "11":"X then Z"}[f"{b['m0']}{b['m1']}"]) for b in result.branches])
        frame["sampled_frequency"] = frame["count"]/result.shots
        st.dataframe(frame, hide_index=True, width="stretch")
        st.bar_chart(frame.set_index("outcome")[["exact_probability", "sampled_frequency"]])
        st.caption("Outcome ordering is m0 m1; Qiskit's raw strings use the reverse classical bit order. The selected outcome is the first actual Aer shot.")
st.info("Before the classical message, Bob's unconditioned state carries no usable information about the input. The animation's conditional branch is the simulator's view, not knowledge available to Bob before communication.")
