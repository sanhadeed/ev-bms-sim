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

## AI-Assisted Workflow & Orchestration

This repository documents an **AI-assisted, end-to-end V-Model verification workflow** combining **LLMs**, **AI agents**, and **human-in-the-loop orchestration** with deterministic engineering gates:

- **Agentic Orchestration:** Coordinated multi-step drafting and verification passes (requirements structuring, driver scaffolding, fault-injection bus design, and operator docs) where each stage produces a reviewable artifact rather than an unverified commit.
- **LLM & Prompt Governance:** Used **Gemini** for iterative specification drafting and test-matrix expansion under strict IP sanitization so automotive BMS concepts remain generic and reproducible.
- **Deterministic Quality Gates:** All AI-assisted outputs must pass objective checks before merge:
  - Requirements-to-test mapping via `automation/check_traceability.py`
  - Parametrized unit, integration, and fault-injection suites in `pytest` (`OPEN_WIRE`, `STUCK_HIGH`, `BOUNCE_BURST`, `OUT_OF_RANGE`, thermal, and imbalance scenarios)
  - Automated CI reporting via `.github/workflows/qa.yml` (`artifacts/junit.xml` and `TEST_REPORT.md`)
