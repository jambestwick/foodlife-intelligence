# FoodLife Intelligence

Food quality history and shelf-life risk management software. V1 calculates transparent temperature-exposure indicators from recorded storage history and creates traceable review alerts. It is not a food-safety certification system and must never declare food safe or unsafe from a model score alone.

## Run
Python 3.11+: `python -m pip install -e '.[dev]' && pytest`

## V1 boundary
- Validate time-ordered temperature observations.
- Calculate cumulative temperature-exposure index using a configurable Q10-style heuristic.
- Flag excursions against user-configured product limits.
- Keep model assumptions visible and return human-review status.
- Synthetic fixtures only; no validated product-specific shelf-life or pathogen model is included.

## Future integrations
Computer vision and product-specific kinetic models require validated datasets, food-science review, and calibration per product/packaging/storage conditions. No generic image classifier can establish microbiological safety.

## AI and registration integrity
AI tools can help implement and test software, but never fabricate shelf-life studies, lab results, source code, release dates, or authorship. Soft-copyright materials must be generated from the actual released version and verified ownership chain.
