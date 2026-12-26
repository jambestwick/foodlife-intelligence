# V1.0 local workbench

Python 3.11+ only for the default local workbench. Extract this source package, then run `python start.py` (Windows: start.bat; macOS/Linux: sh start.sh). The application opens http://127.0.0.1:8765 and stores data in data/workbench.sqlite3. Use `--port 8766` to run alongside another product. For a copy installation: `python start.py --install-dir /path/to/new/folder --install-only`.

The default workbench provides business calculations, JSON sample/import/edit, report display, SQLite analysis history, search/reuse/deletion and complete JSON export. Simulated examples are labeled. This release is decision support only; no validated industry accuracy is claimed. The optional Streamlit/third-party professional adapters from previous revisions remain available using `python start_advanced.py`; they are separate from the default offline distribution's acceptance scope.

## Prior development notes (optional adapters)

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
