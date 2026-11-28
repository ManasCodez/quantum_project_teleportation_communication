import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st


def show_circuit(circuit):
    """Qiskit native drawer; text fallback keeps circuits accessible on small installs."""
    try:
        figure = circuit.draw("mpl", fold=34, style="iqp-dark", scale=.8, idle_wires=True)
        st.pyplot(figure, width="stretch")
        plt.close(figure)
    except (ImportError, ValueError) as exc:
        st.caption(f"Using Qiskit's text circuit drawer: {exc}")
        st.code(str(circuit.draw("text", fold=110)), language=None)
