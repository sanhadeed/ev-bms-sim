# Software Requirements Specification (SRS) — ev-bms-sim

- **Document ID:** SRS-BMS-001
- **Target OS:** Linux (Ubuntu / POSIX) + GitHub Actions (`ubuntu-latest`)
- **Workflow:** V-Model with automated requirements traceability and AI-assisted drafting

| ID | Level | Title | Requirement Specification | Verification |
| :--- | :--- | :--- | :--- | :--- |
| REQ-BMS-001 | System | Over-Temperature Trip | If any pack thermistor exceeds `60.0 °C`, open `HV_CONTACTOR_PIN` (`0`), assert `FAULT_LED_PIN` (`1`), and latch `FAULT_TRIP`. | TC-UNIT-001..003, TC-SYS-033 |
| REQ-BMS-002 | Module | Fan Hysteresis Control | Ramp `FAN_PWM_PIN` across `35.0–55.0 °C` using hysteresis and dwell rules so small noise does not chatter the fan. | TC-UNIT-013..016 |
| REQ-BMS-003 | System | Cell Imbalance Guard | If `max(CELL_VOLT_MV) - min(CELL_VOLT_MV) > 250 mV`, inhibit charging and raise `CELL_IMBALANCE`. | TC-UNIT-006..008, TC-INT-024 |
| REQ-BMS-004 | Architecture | Sensor Fault Containment | Faulty inputs (`OPEN_WIRE`, `STUCK_HIGH`, `STUCK_LOW`, `OUT_OF_RANGE`, `BOUNCE_BURST`) must never map to `0 °C` and must escalate to safe state. | TC-INT-021..028, TC-SYS-039 |
| REQ-BMS-005 | System | Safe Recovery | Re-closing `HV_CONTACTOR_PIN` after a fault requires cleared fault conditions, minimum dwell time, and an explicit reset command. | TC-SYS-031..038 |
