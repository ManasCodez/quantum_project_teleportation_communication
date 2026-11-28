# Architecture and implementation plan

The app is a local Python 3.11+ project. Streamlit's `st.navigation` and `st.Page` route seven pages. Session state preserves inputs, execution stage, results, experiments, and visualization gates. No account, hardware, or paid service is needed.

Dependencies: Qiskit 2.x (circuits, density matrices, Kraus maps), Qiskit Aer 0.17-0.18 (dynamic measured circuits), NumPy/SciPy (linear algebra and constrained calibration), Pandas (experiment tables), Plotly (rotatable Bloch spheres and data charts), Matplotlib/pylatexenc (Qiskit circuit drawings), Streamlit (UI), pytest (validation). Optional document build dependencies are separate.

## Data flow

1. `quantum_states` validates the normalized input ket. Preparation uses RY then RZ, with a physically irrelevant global phase.
2. `noise_models` constructs trace-preserving Kraus channels. Explicit instructions mark each physical noise location.
3. `teleportation` builds a real three-qubit circuit with mid-circuit measurements and `if_test` feed-forward. Aer produces actual Bell counts. An independent exact branch sum projects the same Qiskit premeasurement density matrix onto each Bell outcome, reduces to Bob, and applies that branch's correction. Exact density metrics and finite-shot counts are deliberately labeled separately.
4. `metrics` derives fidelity, purity, Bloch coordinates, and probabilities from density matrices.
5. `mitigation` samples Bob's observables with Aer. It calibrates Bob readout independently and bootstraps calibration and data; zero-noise extrapolation runs teleportation at multiple scaled channel strengths. Neither method overwrites Bob's density matrix.
6. `experiments` builds reproducible tables from these engines; `visualizations` renders only supplied states and calculated data.
7. `pages` composes controls and displays. Animation displays stages of the saved simulation and its actual sampled Bell outcome. A timed Streamlit fragment advances the stage without a blocking loop.

## Validation and limits

Validate ideal arbitrary inputs and all four correction branches first; then channels, mitigation, plots, and page controls. Save raw CSVs and environment versions with generated results. Three qubits keep exact simulation inexpensive. Experiments cap shots, sweep points, and repeated trials to suit a laptop. This is a polarization-qubit abstraction, not an optical apparatus or a photon propagation model.
