"""Run locally when Streamlit is installed; domain tests do not require a server."""
from pathlib import Path
import pytest
st=pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest


def test_portfolio_and_navigation():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app"/"main.py"),default_timeout=30).run()
    assert not app.exception
    assert any("Where should Contoso" in t.value for t in app.title)
    app.button(key="nav-Evidence spine").click().run()
    assert not app.exception
    assert any("Customer Support Agent" in t.value for t in app.title)
    app.button(key="nav-Investment lab").click().run()
    assert not app.exception
    app.button(key="nav-Decision & reassessment").click().run()
    assert not app.exception
