"""Virtual I/O pin and sensor bus with fault-injection hooks."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


VALID_FAULTS = {"OPEN_WIRE", "STUCK_HIGH", "STUCK_LOW", "OUT_OF_RANGE", "BOUNCE_BURST"}


@dataclass
class SimBus:
    temps_c: List[float] = field(default_factory=lambda: [25.0, 25.0, 25.0, 25.0])
    cells_mv: List[int] = field(default_factory=lambda: [3700, 3700, 3700, 3700, 3700, 3700])
    faults: Dict[str, str] = field(default_factory=dict)

    # Virtual output pins
    hv_contactor_pin: int = 1
    fan_pwm_pin: int = 0
    coolant_valve_pin: int = 0
    fault_led_pin: int = 0

    def inject_fault(self, channel: str, fault_type: str) -> None:
        if fault_type not in VALID_FAULTS:
            raise ValueError(f"Unsupported fault type: {fault_type}")
        self.faults[channel] = fault_type

    def clear_faults(self) -> None:
        self.faults.clear()

    def read_temps(self) -> List[Optional[float]]:
        readings: List[Optional[float]] = []
        for idx, value in enumerate(self.temps_c):
            key = f"temp_{idx}"
            if key in self.faults:
                readings.append(None)  # Faulted sensor must never map to 0.0 C
            else:
                readings.append(value)
        return readings

    def cell_delta_mv(self) -> int:
        return max(self.cells_mv) - min(self.cells_mv)
