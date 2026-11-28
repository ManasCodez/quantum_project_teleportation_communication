from pathlib import Path
import json
import subprocess
import sys
import numpy as np
import pytest
from core.noise_models import NoiseSpec
from core.quantum_states import STATES
from experiments.noise_sweep import repeated_noise_trials

ROOT=Path(__file__).resolve().parents[1]


def test_fresh_thread_import_for_streamlit():
    # Regression for a native Qiskit 2.6.2 macOS import crash; project pins 2.2.3.
    code="import threading\ndef run():\n from qiskit import QuantumCircuit\n assert QuantumCircuit(3,2).num_qubits == 3\nt=threading.Thread(target=run);t.start();t.join()\n"
    run=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True,timeout=30)
    assert run.returncode == 0,run.stderr


def test_repeated_noise_trials_separate_exact_and_sampled():
    frame=repeated_noise_trials(STATES["|0⟩ · H"],NoiseSpec("Depolarizing",.2),shots=512,trials=4)
    assert np.allclose(frame.exact_fidelity,.9)
    assert np.allclose(frame.exact_observable,.8)
    assert frame.seed.nunique()==4
    assert frame.stderr.gt(0).all()


def test_generated_report_structure():
    source=ROOT/"docs/report_sections.json"
    if not source.exists():
        pytest.skip("Build report material before artifact checks.")
    sections=json.loads(source.read_text())
    assert 30<=len(sections)<=40
    assert all(s["paragraphs"] for s in sections)
    assert len(json.loads((ROOT/"docs/presentation_slides.json").read_text()))==15
