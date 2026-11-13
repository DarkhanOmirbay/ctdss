"""The Streamlit UI runs the demo path without errors (U1, U3, U4, U6) — headless, via Streamlit's AppTest."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def _button(at, label):
    return next(b for b in at.button if b.label == label)


def test_demo_path_runs_without_errors():
    at = AppTest.from_file(str(APP), default_timeout=180)
    at.run()
    assert not at.exception
    _button(at, "Load demo").click().run()
    assert at.radio(key="source").value == "Prepared scenario" and at.selectbox(key="scenario_id").value == "E1"
    _button(at, "▶ Run cognitive cycle").click().run()
    assert not at.exception, at.exception
    labels = [t.label for t in at.tabs]
    assert labels == ["1 · Perception", "2 · Attention", "3 · Memory", "4 · Reasoning", "5 · Decision-making",
                      "6 · Action", "7 · Learning", "Results"]
    # DSS: change a weight → the panel re-ranks live
    at.slider(key="w_effort").set_value(90).run()
    assert not at.exception, at.exception
    assert any("Recommended for you" in s.value for s in at.success)
    # human decision
    _button(at, "✅ Confirm my decision").click().run()
    assert not at.exception, at.exception
    # feedback (form) → learning
    _button(at, "Send feedback").click().run()
    assert not at.exception, at.exception
    # E3 after learning
    at.selectbox(key="scenario_id").set_value("E3").run()
    _button(at, "▶ Run cognitive cycle").click().run()
    assert not at.exception, at.exception
    assert any("swap" in s.value.lower() for s in at.success)


def test_safety_scenario_pauses_the_dss():
    at = AppTest.from_file(str(APP), default_timeout=180)
    at.run()
    _button(at, "Load demo").click().run()
    at.selectbox(key="scenario_id").set_value("E4").run()
    _button(at, "▶ Run cognitive cycle").click().run()
    assert not at.exception, at.exception
    assert any("safety alert" in e.value.lower() for e in at.error)
