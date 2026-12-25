# ev-bms-sim

V-Model verification and simulation suite for an EV Battery Management System (BMS) driver (`src/bms_driver.py`) and fault-injecting bus (`src/sim_bus.py`).

## Docs & Reports
- Requirements & manuals: `docs/` (including `docs/manuals/OPERATOR_MANUAL.md`)
- Latest generated report: `TEST_REPORT.md`
- CI workflow: `.github/workflows/qa.yml`

## Reproduce Locally
```bash
python3 automation/check_traceability.py
PYTHONPATH=. pytest -v --junitxml=artifacts/junit.xml
python3 reports/generate_report.py
```
