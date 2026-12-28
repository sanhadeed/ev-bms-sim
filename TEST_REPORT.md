# Test & Verification Report (Pure C11)

- **Standard:** ISO/IEC 9899:2011 (C11)
- **Verification suite:** `scripts/check_traceability.sh`, `make test`, `make san` (AddressSanitizer + UndefinedBehaviorSanitizer)
- **Static analysis:** `cppcheck` (`--std=c11 --error-exitcode=1`)
- **Scope:** Core BMS state machine, fault bitmasks, reentrancy, and boundary/hysteresis checks
