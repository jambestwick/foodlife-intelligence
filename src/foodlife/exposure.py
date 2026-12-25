"""Temperature-history exposure indicator; not a validated safety or shelf-life model."""
from datetime import datetime
from math import isfinite, log, expm1

def assess_temperature_history(observations, reference_c, q10=2.0, allowed_max_c=None):
    """Compute heuristic equivalent exposure hours at reference temperature.

    observations: ordered iterable of {timestamp: ISO-8601, temperature_c: number}.
    Q10 is an explicitly user-supplied heuristic. Output is a review indicator,
    never a food-safety determination or validated remaining-shelf-life estimate.
    """
    if not isfinite(reference_c) or not isfinite(q10) or q10 <= 0:
        raise ValueError("reference_c and positive finite q10 are required")
    rows = list(observations)
    parsed = []
    if len(rows) < 2:
        raise ValueError("at least two observations are required to calculate exposure")
    for row in rows:
        t = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
        if t.tzinfo is None or t.utcoffset() is None:
            raise ValueError("timestamps must include an explicit timezone")
        temp = float(row["temperature_c"])
        if not isfinite(temp): raise ValueError("temperature must be finite")
        parsed.append((t, temp))
    if any(parsed[i][0] >= parsed[i+1][0] for i in range(len(parsed)-1)):
        raise ValueError("timestamps must be strictly increasing")
    if allowed_max_c is not None and not isfinite(float(allowed_max_c)):
        raise ValueError("allowed_max_c must be finite")
    exposure = 0.0; excursion_minutes = 0.0
    for (t0, c0), (t1, c1) in zip(parsed, parsed[1:]):
        hours = (t1-t0).total_seconds()/3600
        # Exact integral of the Q10 rate under linear temperature interpolation.
        low, high = sorted((c0,c1))
        if q10 < 1:
            low, high = high, low
        delta = log(q10)*(high-low)/10
        peak = q10 ** ((high-reference_c)/10)
        exposure += hours * peak * (-expm1(-delta)/delta if delta else 1.0)
        if not isfinite(exposure):
            raise ValueError("exposure exceeds numeric range")
        if allowed_max_c is not None:
            limit=float(allowed_max_c)
            if min(c0,c1)>limit:
                excursion_minutes+=hours*60
            elif max(c0,c1)>limit:
                excursion_minutes+=hours*60*(max(c0,c1)-limit)/abs(c1-c0)
    return {"equivalent_exposure_hours": exposure,
            "excursion_minutes": excursion_minutes,
            "requires_human_review": bool(excursion_minutes),
            "model_status": "heuristic_not_validated_for_food_safety"}
