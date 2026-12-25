import pytest
from foodlife.exposure import assess_temperature_history

@pytest.mark.parametrize("a,b",[(4,8),(8,4)])
def test_crossing(a,b):
    result=assess_temperature_history([{"timestamp":"2026-01-01T00:00:00Z","temperature_c":a},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":b}],4,2,6)
    assert result["excursion_minutes"]==pytest.approx(30)
    assert result["requires_human_review"]
