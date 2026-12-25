# FoodLife Intelligence V0.1 User Guide

## Purpose
This release computes a configurable, heuristic temperature-exposure indicator from ordered storage observations and flags configured temperature excursions. It is not a validated remaining-shelf-life estimator and cannot determine microbiological safety.

## Input JSON
Provide `reference_c`, optional `q10` (default 2), optional `allowed_max_c`, and `observations` containing ISO-8601 `timestamp` and numeric `temperature_c`.

```json
{"reference_c":4,"q10":2,"allowed_max_c":5,"observations":[{"timestamp":"2026-01-01T00:00:00Z","temperature_c":4},{"timestamp":"2026-01-01T02:00:00Z","temperature_c":8}]}
```

## Run
Install with `python -m pip install -e '.[dev]'`; run `python -m foodlife.cli sample.json`; run tests with `pytest -q`.

## Interpretation and safety
Equivalent exposure hours are calculated by trapezoidal integration of a Q10-style rate multiplier between adjacent observations. This generic heuristic requires product-specific scientific validation before operational use. An excursion is a review flag only. Follow applicable food-safety procedures and laboratory/authority guidance; never use this software alone to release or reject food.
