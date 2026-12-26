# AI-Assisted V-Model Workflow & Governance

| Stage | LLM / Agent Role | Deterministic Gate |
| :--- | :--- | :--- |
| Requirements & Specs | Draft & structure `docs/SRS.md` with IP sanitization | Human review & requirement ID check |
| Simulation & Drivers | Scaffold `src/bms_driver.py`, `src/sim_bus.py`, `tests/cases/matrix.json` | `pytest` unit, integration & fault-injection suite |
| Traceability & CI | Assist operator docs & test-matrix expansion | `automation/check_traceability.py` + `.github/workflows/qa.yml` |
