from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_advanced_analysis(monkeypatch,tmp_path):
    source=Path(__file__).resolve().parents[1]/"src"/"foodlife"/"dashboard.py"
    monkeypatch.chdir(tmp_path)
    app=AppTest.from_file(str(source),default_timeout=30).run()
    assert not app.exception
    next(b for b in app.button if b.label=="复核全部批次").click().run()
    assert not app.exception
    assert not app.error
    assert len(app.json)>0

    from foodlife.dashboard import history
    assert len(history(tmp_path / 'reports.sqlite3')) == 1
