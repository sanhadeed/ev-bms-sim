# ev-bms-sim SRS (High-Level Pure C11)

- **REQ-001:** High-level state transitions (`INIT -> PRECHARGE -> HV_ACTIVE -> SHUTDOWN`) driven by `bms_step()`.
- **REQ-002:** Debounced fault classification (`OPEN_WIRE`, `STUCK_HIGH`, `BOUNCE_BURST`, `OUT_OF_RANGE`, `THERMAL_HIGH`, `IMBALANCE`).
- **REQ-003:** Fault latching and transition to `FAULT_SAFE` with safe drive-enable withdrawal until explicit reset under nominal conditions.
