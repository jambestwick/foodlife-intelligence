# V1.0 default offline workbench acceptance

Scope: the dependency-free local workbench; prior optional Streamlit, EPANET, IFC or image adapters are retained outside the required default workflow.

- [x] Install into a clean directory; launch a real HTTP server.
- [x] Exercise every domain mode with labeled synthetic examples; verify output.
- [x] Report export, input validation, reuse and history.
- [x] Restart process and retrieve the same saved report; delete one test record.
- [x] Run dependency-free local workflow with Python 3.12.
- [ ] Capture actual browser screenshots and verify browser controls via CI.
- [ ] Confirm applicable ownership and application evidence with registrant.

Run `python tests/test_release_workbench.py` for local acceptance. The GitHub CI release job runs the browser acceptance and uploads actual PNG screenshots. No field accuracy or registration approval is claimed.
