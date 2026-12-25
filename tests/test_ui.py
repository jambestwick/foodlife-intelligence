from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_dashboard_interaction(tmp_path,monkeypatch):
    script=Path(__file__).resolve().parents[1]/"src"/"foodlife"/"dashboard.py"
    monkeypatch.chdir(tmp_path)
    app=AppTest.from_file(str(script)).run(timeout=30)
    assert not app.exception
    app.button[0].click().run(timeout=30)
    assert not app.exception
    assert not app.error
    assert (tmp_path/"reports.sqlite3").exists()
