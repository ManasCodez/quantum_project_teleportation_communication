# Quantum Teleportation & Communication

**Interactive Simulation of Quantum State Teleportation, Channel Noise, and Error Mitigation**

A local seven-page Streamlit research dashboard, built around genuine Qiskit teleportation circuits and Qiskit Aer dynamic measurement. Includes rotatable Plotly Bloch spheres, step-by-step circuits and animation, four quantum channels, calibrated readout mitigation, sampled zero-noise extrapolation, seven comparative experiments, CSV/chart exports, project reports, a 15-slide offline presentation, a 12-slide presentation prompt, and viva material.

## Windows setup (PowerShell)

Install 64-bit Python **3.11** from python.org, including the Python launcher. Open a terminal in this project directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit (normally http://localhost:8501). Directly invoking the environment's Python avoids PowerShell activation-policy issues. Alternatively activate the environment with `.\.venv\Scripts\Activate.ps1`, then run the required launch command:

```bash
streamlit run app.py
```

With Python 3.11 installed, `start_windows.bat` also creates a missing environment, installs dependencies, and launches the app. It requires internet for its first setup.

Stop with Ctrl+C. No cloud account, API key, physical quantum hardware, or paid service is needed. Internet is required for initial package installation; the application and exported charts then work locally. Literature hyperlinks require internet when opened. If the port is occupied, add `--server.port 8502`. If installation fails, confirm 64-bit Python 3.11 and update pip before retrying.

## macOS / Linux

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Walkthrough

1. Select a standard polarization state or custom θ/φ in the sidebar. Shots and seed are shared across pages.
2. Run the complete teleportation or follow the seven ordered stage buttons. Inspect the actual sampled Bell outcome and its X/Z feed-forward. Play/pause/next/previous/restart animate the saved simulation.
3. Rotate Bloch spheres; apply X/Y/Z/H/S/T or arbitrary axis rotations. Import Bob's noisy mixed state to see that gates preserve its mixedness.
4. In Noise Laboratory, choose a channel, strength, and application location. Run it and generate all four channel-response curves.
5. In Mitigation Laboratory, calibrate Bob's detector or fit a zero-noise observable. Read the target and uncertainty labels; run repeated trials to observe failures and variance.
6. Generate comparative experiments and export CSVs and offline interactive HTML charts. Plotly's toolbar exports PNGs. Enable presentation mode for a classroom display.

## First noise experiment

1. Open **Quantum noise laboratory** and select horizontal input (`|0⟩ · H`) in the sidebar.
2. Set **Simulation shots** to 4096 and **Random seed** to 42.
3. Select **Depolarizing** and **Quantum communication channel**.
4. Set **Channel strength p** to 0.00 and click **Run noisy teleportation**. Expect fidelity approximately 1.00.
5. Change p to 0.30 and click **Run noisy teleportation** again. Expect fidelity 0.85 and `P(Bob = 0)` equal to 0.85.
6. Under **Channel-response experiment**, choose 11 sweep points and click **Calculate all four noise curves**. Export the table as CSV.

Changing a noise control does not rerun an existing result; click the run button again. Increasing shots reduces sampling variation in measured estimates, but does not change the exact state fidelity or remove quantum noise.

## Stopping the app

Press **Ctrl+C** in the terminal that launched Streamlit. Closing a browser tab does not stop the Python server. A browser can also retain an old page after the server stops; reload it to check the connection.

If you lost the launching terminal, identify the listener before stopping its process:

```bash
# macOS / Linux
lsof -nP -iTCP:8501 -sTCP:LISTEN
kill <PID>
```

```powershell
# Windows PowerShell
Get-NetTCPConnection -LocalPort 8501 -State Listen | Select-Object OwningProcess
Stop-Process -Id <PID>
```

Replace `<PID>` with the process ID for this app. If you chose a different port, substitute that port in the commands.

## Scientific model and conventions

q0=input, q1=Alice's Bell resource, q2=Bob. RY/RZ prepare the state; H(q1), CX(q1,q2) create Φ+; CX(q0,q1), H(q0), measurements m0/m1 and conditional X(m1), Z(m0) implement teleportation. Qiskit `if_test` performs the actual feed-forward. The source never assigns the input state to Bob.

Qiskit internal bit order is q2q1q0; the UI explicitly displays **m0 m1**. Exact density matrices are computed by Qiskit evolution followed by all four measurement projections and probability-weighted corrected branches. A separately executed Aer dynamic circuit supplies sampled Bell counts, a saved first-shot branch, and a sampled output density check. The exact fidelity F=⟨ψ|ρout|ψ⟩ does not fluctuate with shots. Measured observables do.

|0⟩=H, |1⟩=V, |±⟩=diagonal/anti-diagonal, |±i⟩=circular under the algebraic convention. This is a polarization-qubit abstraction, not a full optical apparatus. It transfers state information, not matter, and requires ordinary classical communication.

Bit/phase flip apply X/Z with probability p. Depolarization uses E(ρ)=(1−p)ρ+pI/2. Amplitude damping is two-level |1⟩→|0⟩ relaxation, not photon loss. All p ranges are [0,1]. Locations and ideal operations are documented in [methodology](docs/methodology.md).

Readout mitigation uses actual calibration counts and inverse confusion matrices. Quasi-probabilities are retained. It targets an observable of the noisy physical state and never changes that state. ZNE executes measured circuits at p,2p,3p and linearly extrapolates one observable; this is controlled simulator noise scaling, not hardware folding. Error bars cover sampling, not all systematic bias. Neither method guarantees improvement. X/Z feed-forward is part of teleportation, not quantum noise correction.

The 2/3 benchmark applies to the ensemble average for a uniformly unknown single pure qubit with classical measure-and-prepare communication and no entanglement. It is not an individual-state pass/fail rule.

## Validation and reproducible results

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.generate_results
```

On macOS/Linux use `.venv/bin/python` instead. The generation script creates raw tables, PNG/HTML graphs, mitigation trials, and an environment manifest under results/. It uses explicit seeds; dependency changes can change finite-shot counts. The exact tested environment is recorded in `requirements-lock.txt`; use that optional lock for closer reproduction. The broad requirements file is preferable for different supported operating systems. Windows instructions are provided; Windows itself was not available for testing on this development host.

## Report and presentation

The latest beginner-friendly report and presentation prompt are:

- [Simplified report](output/report/Quantum%20Teleportation%20and%20Communication%20Simplified%20Report.docx): 16 pages, practical noise instructions and eight Matplotlib graphs, including five additional comparisons.
- [Original report](output/report/Quantum%20Teleportation%20and%20Communication%20Report.docx): retained separately with the same cover.
- [12-slide presentation prompt](output/report/12%20Slide%20Presentation%20Prompt.txt): slide-by-slide instructions, graph values and speaker-note guidance. This is a prompt, not a generated PowerPoint file.
- `output/report/graphs/`: the three original report figures.
- `output/report/simple_revision/graphs/`: five additional figures and their CSV data.

Recreate the report graphs with the application environment:

```bash
.venv/bin/python -m scripts.simple_report_graphs
.venv/bin/python -m scripts.expanded_report_graphs
```

On Windows, use `.\.venv\Scripts\python.exe` instead of `.venv/bin/python` in these commands.

The Word builders (`create_simple_report.py` and `create_simplified_revision.py`) use `python-docx`. They were run with the document-authoring runtime and are not part of the app setup. The original builder also references the supplied cover template at a machine-specific path; update that path before using it on another computer. The revision builder requires the original report and all eight graph images. Installing `requirements-docs.txt` below rebuilds the separate PDF/HTML materials, not these Word reports.

Additional project materials:

- `output/pdf/college_report.pdf`: formal 34-page report with actual generated results.
- `scripts/report_content.py`: editable report source; generated section data is in `docs/report_sections.json`.
- `docs/presentation.html`: 15-slide offline deck; open in any modern browser, use arrows or controls, press F for full screen, and print to PDF if needed.
- `output/pdf/presentation.pdf`: companion 15-slide presentation PDF.
- `docs/presentation_outline.md`: slide content and speaker guidance.
- `docs/demo_script.md`: five-minute live demonstration.
- `docs/viva_questions.md`: 34 questions with answers.
- `docs/architecture.md` and `docs/methodology.md`: implementation and scientific assumptions.

The deck is an HTML presentation, not a PowerPoint file. Rebuild report and deck after regenerating results:

```bash
python -m pip install -r requirements-docs.txt
python -m scripts.build_documents
```

## Literature accuracy

Bouwmeester et al., *Nature* 390, 575–579 (1997), DOI [10.1038/37539](https://doi.org/10.1038/37539), is a likely match for the described experimental setup. The [authors' text, Table 1](https://arxiv.org/html/1901.11004v1) reports 57% and 66% visibility for different polarization inputs, both after the stated background subtraction. A 57%→66% before/after improvement is **not verified**. The handwritten notes were not attached. Visibility is not teleportation fidelity, and these literature numbers are never treated as our simulated results. See [references](docs/references.md).

## Project layout

`core/` contains UI-independent quantum calculations; `pages/` the seven Streamlit pages; `visualizations/` Plotly, Qiskit drawing, and protocol animation; `experiments/` reusable research routines; `tests/` scientific and UI validation; `scripts/` reproducible results/document builders; `docs/` research material; `results/` generated data and figures.

## Practical limitations

All preparation, basis rotations, and classical communication are ideal unless a documented channel is inserted. Channels are independent and memoryless. No detector drift, photon loss, multi-mode optical interference, or full quantum tomography is modeled. The animation is conceptual and uses the saved simulation, not physical photon trajectories. The engine simulates three qubits efficiently; repeated-trial and ensemble experiments take longer and are bounded in the UI for a normal laptop.

## Files to keep and files to ignore

`.gitignore` excludes virtual environments, Python and test caches, local secrets, logs, temporary render files under `tmp/`, the packaged project ZIP, Word reports under `output/report/`, and the 12-slide presentation prompt. Keep `.streamlit/config.toml`, dependency files, source code, documentation, and saved result data and graphs when sharing this project. The ignored reports and prompt remain available locally. Never put credentials in the tracked Streamlit configuration; use `.streamlit/secrets.toml` or environment variables.
