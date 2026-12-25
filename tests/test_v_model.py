import json
from pathlib import Path
import pytest

from src.sim_bus import SimBus
from src.bms_driver import BMSDriver


MATRIX_PATH = Path(__file__).parent / "cases" / "matrix.json"
CASES = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))["cases"]


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_v_model_case(case):
    bus = SimBus()
    driver = BMSDriver(bus)
    req_id = case["req_id"]

    if req_id == "REQ-BMS-001":
        assert "temp_c" in case, f"{case['id']} missing temp_c"
        bus.temps_c = [case["temp_c"]] * 4
        driver.step()
        assert bus.hv_contactor_pin == case["expected_contactor"]
        assert bus.fault_led_pin == case["expected_fault_led"]

    elif req_id == "REQ-BMS-002":
        assert "temp_c" in case, f"{case['id']} missing temp_c"
        bus.temps_c = [case["temp_c"]] * 4
        driver.step()
        assert case["min_pwm"] <= bus.fan_pwm_pin <= case["max_pwm"]

    elif req_id == "REQ-BMS-003":
        assert "delta_mv" in case, f"{case['id']} missing delta_mv"
        bus.cells_mv = [3700, 3700 + case["delta_mv"], 3700, 3700, 3700, 3700]
        driver.step()
        assert driver.state.charge_allowed is case["charge_allowed"]

    elif req_id == "REQ-BMS-004":
        fault = case.get("fault")
        assert fault, f"{case['id']} missing fault"
        bus.inject_fault("temp_0", fault)
        temps = bus.read_temps()
        if case.get("reject_zero_c"):
            assert temps[0] is None
        driver.step()
        assert driver.state.sensor_fault is True
        assert bus.hv_contactor_pin == 0
        assert bus.fault_led_pin == 1

    elif req_id == "REQ-BMS-005":
        fault_active = case.get("fault_active", False)
        if fault_active:
            bus.temps_c = [65.0] * 4
            driver.step()
            assert driver.reset(min_dwell_ticks=0) is False
        else:
            driver.step()
            assert driver.reset(min_dwell_ticks=1) is True
        assert bus.hv_contactor_pin == case["expected_contactor"]

    else:
        pytest.fail(f"Unhandled req_id: {req_id}")
