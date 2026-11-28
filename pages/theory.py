from pathlib import Path
import numpy as np
import streamlit as st
from ui import heading
from core.quantum_states import STATES, density
from visualizations.bloch_sphere import bloch_sphere

heading("06 / FOUNDATIONS & LITERATURE", "Theory, findings & documentation",
        "Understand the protocol, its experimental connection, and the limits of the evidence. Literature observations and locally generated simulation results have different meanings.")
tabs = st.tabs(["Protocol", "Photonic literature", "Research documents", "Viva practice"])
root = Path(__file__).resolve().parents[1]
with tabs[0]:
    state_name = st.selectbox("Inspect a polarization state", list(STATES), key="theory_state")
    a, b = st.columns(2)
    a.plotly_chart(bloch_sphere(density(STATES[state_name]), state_name), width="stretch")
    with b:
        st.markdown("### The teleportation identity")
        st.latex(r"|\psi\rangle_0|\Phi^+\rangle_{12}\ \longrightarrow\ \frac12\sum_{m_0,m_1}|m_0m_1\rangle X^{m_1}Z^{m_0}|\psi\rangle_2")
        st.write("Alice measures q0 and q1. Bob applies X when m1=1, then Z when m0=1. The operator order differs by a harmless global phase in one branch.")
        st.latex(r"F=\langle\psi|\rho_{out}|\psi\rangle,\quad \rho=\tfrac12(I+xX+yY+zZ)")
        st.write("|0⟩ ↔ horizontal; |1⟩ ↔ vertical; |±⟩ ↔ diagonal and anti-diagonal; |±i⟩ ↔ circular under the stated algebraic convention. No material object is teleported. Two classical bits are required, so there is no faster-than-light message.")
    st.markdown("### Measurement, noise, and estimation")
    st.write("A density matrix describes mixed states without forcing the Bloch vector to unit length. Purity is Tr(ρ²), in [1/2,1] for a qubit. Fidelity is not interference visibility. Readout mitigation estimates pre-detector probabilities; zero-noise extrapolation estimates a chosen noise-free observable. Statistical estimates can leave the physical range.")
with tabs[1]:
    st.markdown("### Connection to a photonic experiment")
    st.write("Bouwmeester et al., Nature 390, 575–579 (1997), is a likely match to the apparatus described in the notes. Its authors' arXiv copy describes down-conversion, beam-splitter interference, coincidence detection, and polarization analysis. The handwritten notes themselves were not supplied, so their exact source attribution remains provisional.")
    st.markdown("[Original article DOI](https://doi.org/10.1038/37539) · [Authors' full text, Table 1 and Results](https://arxiv.org/html/1901.11004v1)")
    st.warning("The proposed 57% → 66% background-subtraction improvement is not verified. Table 1 instead reports 0.57 ± 0.02 for circular input and 0.66 ± 0.02 for 0° input, both after the stated spurious-background subtraction. They are different polarizations, not a before/after pair. These are literature values, never simulation outputs.")
    st.write("The gate circuit resolves all four Bell outcomes and applies feed-forward. The cited optical setup identifies a selected antisymmetric Bell outcome through coincidences and succeeds probabilistically. Real detector loss, multi-pair emission, temporal distinguishability, and optical interference are outside this model.")
    st.write("Visibility measures contrast in a specified coincidence experiment. State fidelity measures agreement between a target and an output state. A visibility-to-fidelity conversion requires an explicit model and measurement assumptions; the two quantities are not interchangeable.")
    st.markdown("[Bennett et al. (1993), teleportation protocol](https://doi.org/10.1103/PhysRevLett.70.1895) · [Massar & Popescu (1995), state estimation](https://doi.org/10.1103/PhysRevLett.74.1259) · [Temme, Bravyi & Gambetta (2017), error mitigation](https://arxiv.org/abs/1612.02058)")
    st.markdown("[Qiskit classical control flow](https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow) · [Aer density-matrix simulation](https://qiskit.github.io/qiskit-aer/tutorials/1_aersimulator.html)")
with tabs[2]:
    files = sorted(p for p in (root/"docs").glob("*.md"))
    selected = st.selectbox("Open project document", files, format_func=lambda p:p.stem.replace("_", " ").title())
    content = selected.read_text(encoding="utf-8")
    st.markdown(content)
    st.download_button("Download document", content, selected.name, "text/markdown")
    report = root/"output/pdf/college_report.pdf"
    if report.exists():
        st.download_button("Download college report · PDF", report.read_bytes(), report.name, "application/pdf")
    deck = root/"docs/presentation.html"
    if deck.exists():
        st.download_button("Download 15-slide presentation · HTML", deck.read_bytes(), deck.name, "text/html")
with tabs[3]:
    text = (root/"docs/viva_questions.md").read_text(encoding="utf-8")
    questions = [section for section in text.split("\n## ")[1:]]
    idx = st.selectbox("Practice question", range(len(questions)), format_func=lambda i:questions[i].split("\n", 1)[0])
    if questions:
        question, answer = questions[idx].split("\n", 1)
        st.markdown("### " + question)
        if st.toggle("Reveal answer"):
            st.markdown(answer)
