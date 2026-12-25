import math
import pytest
from foodlife import assess_temperature_history

def test_exposure_and_excursion():
    rows = [{"timestamp":"2026-01-01T00:00:00Z","temperature_c":4}, {"timestamp":"2026-01-01T02:00:00Z","temperature_c":14}]
    result = assess_temperature_history(rows, reference_c=4, q10=2, allowed_max_c=5)
    assert result["equivalent_exposure_hours"] == pytest.approx(2 / math.log(2))
    assert result["excursion_minutes"] == pytest.approx(108)
    assert result["requires_human_review"] is True

def test_out_of_order_rejected():
    rows = [{"timestamp":"2026-01-01T02:00:00Z","temperature_c":4},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":4}]
    with pytest.raises(ValueError): assess_temperature_history(rows, 4)


def test_timezone_and_minimum_history_are_required():
    with pytest.raises(ValueError, match="timezone"):
        assess_temperature_history([{"timestamp":"2026-01-01T00:00:00","temperature_c":4},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":4}],4)
    with pytest.raises(ValueError, match="two observations"):
        assess_temperature_history([{"timestamp":"2026-01-01T00:00:00Z","temperature_c":4}],4)

def test_non_finite_product_limit_rejected():
    rows=[{"timestamp":"2026-01-01T00:00:00Z","temperature_c":4},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":4}]
    with pytest.raises(ValueError, match="allowed_max_c"):
        assess_temperature_history(rows,4,allowed_max_c=float("nan"))
