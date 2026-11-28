"""Exercise real Streamlit scripts and controls without a browser server."""
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from streamlit.runtime.pages_manager import PagesManager

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def modern_navigation(monkeypatch):
    # Streamlit 1.67 AppTest resets uses_pages_directory on every .run(),
    # re-enabling legacy routing for a repo whose pages/ use st.navigation.
    # A live server sets this flag once when st.navigation is first called.
    # Reproduce that live modern-navigation state at each test-run creation.
    original = PagesManager.__init__
    def initialize(self, *args, **kwargs):
        PagesManager.uses_pages_directory = False
        original(self, *args, **kwargs)
    monkeypatch.setattr(PagesManager, "__init__", initialize)


def app_at(page):
    app = AppTest.from_file(str(ROOT/"app.py"), default_timeout=45).run()
    if page != "home":
        app.switch_page(f"pages/{page}.py").run()
    return app


def button(app, text):
    return next(x for x in app.button if x.label == text)


@pytest.mark.parametrize("page", ["home", "teleportation_lab", "bloch_visualizer", "noise_lab", "mitigation_lab", "analysis", "theory"])
def test_all_pages(page):
    app = app_at(page)
    assert not app.exception, [e.message for e in app.exception]
    assert len(app.title) == 1


def test_teleportation_run_and_reset():
    app = app_at("teleportation_lab")
    button(app, "Run Complete Teleportation").click().run()
    assert not app.exception, [e.message for e in app.exception]
    assert app.session_state["stage"] == 7
    assert app.session_state["teleportation_result"].fidelity > .999999
    button(app, "Reset").click().run()
    assert app.session_state["stage"] == 0


def test_step_buttons_and_parameter_invalidation():
    app = app_at("teleportation_lab")
    for label in ["Prepare State", "Create Bell Pair", "Apply Teleportation Gates", "Perform Bell Measurement", "Send Classical Bits", "Apply Correction", "Verify State"]:
        button(app, label).click().run()
        assert not app.exception, [e.message for e in app.exception]
    app.selectbox(key="input_name").select("|1⟩ · V").run()
    assert app.session_state["stage"] == 0


def test_noise_and_gate_controls():
    app = app_at("noise_lab")
    button(app, "Run noisy teleportation").click().run()
    assert not app.exception, [e.message for e in app.exception]
    assert app.session_state["noise_result"].noise.strength == .2
    button(app, "Calculate all four noise curves").click().run()
    assert not app.exception
    assert len(app.session_state["noise_sweep_frame"]) == 44
    app.switch_page("pages/bloch_visualizer.py").run()
    button(app, "Load Bob's noisy state").click().run()
    button(app, "Apply quantum gate").click().run()
    assert not app.exception


def test_mitigation_and_analysis_controls():
    app = app_at("mitigation_lab")
    button(app, "Run mitigation experiment").click().run()
    assert not app.exception, [e.message for e in app.exception]
    assert "physical_output" in app.session_state["readout_result"]
    app.radio[0].set_value("Zero-noise extrapolation").run()
    button(app, "Run mitigation experiment").click().run()
    assert not app.exception, [e.message for e in app.exception]
    assert len(app.session_state["zne_result"]["data"]) == 3
    app.switch_page("pages/analysis.py").run()
    button(app, "Run selected experiment").click().run()
    assert not app.exception
    assert len(app.session_state["experiment_frame"]) == 6
