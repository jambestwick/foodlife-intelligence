# V1.0 acceptance record

The default software runs offline with Python 3.11+ and a browser. The actual independent-directory installation, HTTP workflow and restart persistence were exercised locally. The CI test and release jobs passed. Chromium UI acceptance tested all business flows plus one actual JSON import, saved history, and downloaded reports. All screenshot artifact bytes were verified by SHA-256.

- Tested source commit: f0b9a83f68ef72753797fe42c096ea5c7e67487e
- CI: https://github.com/jambestwick/foodlife-intelligence/actions/runs/51871579536
- Screenshot artifact: 17880989021
- SHA-256: sha256:a731dc6abd13ec7f9019188e04ca444bc03bad448f75983e42d548c48211cd63
- Local tests: two unittest cases (domain mode coverage and install/run/persistence scenario).
- Registration application field draft: prepared, applicant-specific fields blank.

A code freeze is an immutable source commitment; the release branch will point to this source plus documentary updates. Default mode does not require external datasets. The sample scenarios are simulated. The user interface and database are real; no claim of industry calibration is made.
