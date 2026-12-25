import json
from foodlife.cli import main

def test_cli_exposure_report(tmp_path,capsys):
    p=tmp_path/"case.json"; p.write_text(json.dumps({"reference_c":4,"observations":[{"timestamp":"2026-01-01T00:00:00Z","temperature_c":4},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":4}]}))
    assert main([str(p)]) == 0
    assert '"equivalent_exposure_hours": 1.0' in capsys.readouterr().out
