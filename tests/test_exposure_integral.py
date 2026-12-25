import math
import pytest
from foodlife.exposure import assess_temperature_history

@pytest.mark.parametrize("a,b",[(4,14),(14,4)])
def test_exact_linear_exposure(a,b):
    rows=[{"timestamp":"2026-01-01T00:00:00Z","temperature_c":a},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":b}]
    assert assess_temperature_history(rows,4,2)["equivalent_exposure_hours"]==pytest.approx(1/math.log(2))
    assert assess_temperature_history(rows,4,1)["equivalent_exposure_hours"]==pytest.approx(1)
