"""Run locally when Streamlit is installed; domain tests do not require a server."""
from pathlib import Path
import pytest
st=pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest


def test_portfolio_and_navigation():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app"/"main.py"),default_timeout=30).run()
    assert not app.exception
    assert any("Where should Contoso" in t.value for t in app.title)
    app.button(key="nav-Evidence Chain").click().run()
    assert not app.exception
    assert any("Customer Support Agent" in t.value for t in app.title)
    assert any(m.label == "Included economic value (estimate)" and m.value == "$114,000" for m in app.metric)
    assert any(m.label == "Recorded value / cost" and m.value == "1.43×" for m in app.metric)
    assert any("Current value / cost: 1.43×" in text.value for text in app.markdown)
    app.button(key="nav-Investment lab").click().run()
    assert not app.exception
    app.button(key="nav-Decision & reassessment").click().run()
    assert not app.exception


def test_legacy_evidence_view_session_migrates():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app"/"main.py"),default_timeout=30).run()
    app.session_state["view"]="Evidence Spine"
    app.run()
    assert not app.exception
    assert app.session_state["view"]=="Evidence Chain"
    assert any("Customer Support Agent" in title.value for title in app.title)
