# ev-bms-sim

High-level pure C11 application-layer simulator and verification suite for EV Battery Management System (BMS) state and fault logic.

## Build & Verification Targets

Built with `-std=c11 -Wall -Wextra -Wpedantic -Werror -O2 -Iinclude`:

- `make trace`: Maps `REQ-001`..`REQ-003` from `docs/SRS.md` to `src/bms_core.c` and `tests/test_bms.c`
- `make test`: Builds and runs the native C11 test suite
- `make san`: Builds and runs with AddressSanitizer and UBSan
- `make clean`: Removes `build/`

## States (`bms_state_t`)

- `BMS_STATE_INIT`
- `BMS_STATE_PRECHARGE`
- `BMS_STATE_HV_ACTIVE`
- `BMS_STATE_FAULT_SAFE`
- `BMS_STATE_SHUTDOWN`

## Fault Masks (`bms_fault_mask_t`)

- `BMS_FAULT_NONE` (`0U`)
- `BMS_FAULT_OPEN_WIRE` (`1U << 0`)
- `BMS_FAULT_STUCK_HIGH` (`1U << 1`)
- `BMS_FAULT_BOUNCE_BURST` (`1U << 2`)
- `BMS_FAULT_OUT_OF_RANGE` (`1U << 3`)
- `BMS_FAULT_THERMAL_HIGH` (`1U << 4`)
- `BMS_FAULT_IMBALANCE` (`1U << 5`)
