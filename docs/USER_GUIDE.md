# FoodLife Intelligence V0.1 User Guide

## Purpose
This release computes a configurable, heuristic temperature-exposure indicator from ordered storage observations, flags configured temperature excursions, and provides basic image-quality measurements. It is not a validated remaining-shelf-life estimator and cannot determine microbiological safety.

## Temperature history
Provide `reference_c`, optional `q10` (default 2), optional `allowed_max_c`, and at least two observations containing timezone-aware ISO-8601 `timestamp` and numeric `temperature_c`. Run `python -m foodlife.cli sample.json`.

## Image-quality screening
Install `python -m pip install -e '.[vision]'`, then call:

```python
from foodlife.vision import inspect_image_quality
report = inspect_image_quality("sample.jpg")
print(report)
```

The module reports dimensions, mean brightness and Laplacian variance as image-quality indicators. It does not identify spoilage, pathogens, freshness, or food safety.

## Tests
Install `python -m pip install -e '.[dev,vision]'`; run `pytest -q`.

## Interpretation and safety
Equivalent exposure hours are calculated by trapezoidal integration of a Q10-style rate multiplier between adjacent observations. This generic heuristic requires product-specific scientific validation before operational use. An excursion is a review flag only. Follow applicable food-safety procedures and laboratory/authority guidance; never use this software alone to release or reject food.
