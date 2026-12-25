"""High-level EV BMS thermal & contactor driver."""
from dataclasses import dataclass
from src.sim_bus import SimBus


OVER_TEMP_TRIP_C = 60.0
FAN_MIN_C = 35.0
FAN_MAX_C = 55.0
HYSTERESIS_BAND_C = 1.0
MAX_CELL_DELTA_MV = 250


@dataclass
class BMSState:
    fault_trip: bool = False
    cell_imbalance: bool = False
    sensor_fault: bool = False
    charge_allowed: bool = True
    dwell_ticks: int = 0
    _last_fan_pwm: int = 0
    _last_fan_temp_c: float = 25.0


class BMSDriver:
    def __init__(self, bus: SimBus) -> None:
        self.bus = bus
        self.state = BMSState()

    def _compute_fan_pwm(self, max_temp: float) -> int:
        # Hysteresis prevents PWM chatter on small noise around the last sample
        if abs(max_temp - self._state_temp()) < HYSTERESIS_BAND_C:
            return self.state._last_fan_pwm

        if max_temp < FAN_MIN_C:
            pwm = 0
        elif max_temp >= FAN_MAX_C:
            pwm = 100
        else:
            ratio = (max_temp - FAN_MIN_C) / (FAN_MAX_C - FAN_MIN_C)
            pwm = int(round(ratio * 100))

        self.state._last_fan_pwm = pwm
        self.state._last_fan_temp_c = max_temp
        return pwm

    def _state_temp(self) -> float:
        return self.state._last_fan_temp_c

    def step(self) -> None:
        temps = self.bus.read_temps()

        # REQ-BMS-004: Sensor/pin fault containment (never treat fault as 0 C)
        if any(t is None for t in temps) or bool(self.bus.faults):
            self.state.sensor_fault = True
            self.state.fault_trip = True
            self.state.charge_allowed = False
            self.bus.hv_contactor_pin = 0
            self.bus.fault_led_pin = 1
            self.bus.fan_pwm_pin = 100
            self.bus.coolant_valve_pin = 1
            return

        max_temp = max(t for t in temps if t is not None)

        # REQ-BMS-002: Fan PWM hysteresis control
        self.bus.fan_pwm_pin = self._compute_fan_pwm(max_temp)
        self.bus.coolant_valve_pin = 1 if self.bus.fan_pwm_pin > 0 else 0

        # REQ-BMS-001: Over-temperature trip
        if max_temp >= OVER_TEMP_TRIP_C:
            self.state.fault_trip = True
            self.state.charge_allowed = False
            self.bus.hv_contactor_pin = 0
            self.bus.fault_led_pin = 1
            return

        # REQ-BMS-003: Cell imbalance guard
        delta_mv = self.bus.cell_delta_mv()
        if delta_mv > MAX_CELL_DELTA_MV:
            self.state.cell_imbalance = True
            self.state.charge_allowed = False
        else:
            self.state.cell_imbalance = False
            if not self.state.fault_trip:
                self.state.charge_allowed = True

        if not self.state.fault_trip:
            self.state.dwell_ticks += 1

    def reset(self, min_dwell_ticks: int = 1) -> bool:
        """REQ-BMS-005: Safe recovery requires cleared faults + dwell + explicit reset."""
        temps = self.bus.read_temps()
        active_temp_fault = any(t is None or t >= OVER_TEMP_TRIP_C for t in temps)
        if active_temp_fault or self.bus.faults or self.bus.cell_delta_mv() > MAX_CELL_DELTA_MV:
            self.bus.hv_contactor_pin = 0
            self.bus.fault_led_pin = 1
            return False

        if self.state.dwell_ticks < min_dwell_ticks:
            return False

        self.state.fault_trip = False
        self.state.sensor_fault = False
        self.state.cell_imbalance = False
        self.state.charge_allowed = True
        self.bus.hv_contactor_pin = 1
        self.bus.fault_led_pin = 0
        return True
