"""
Process Simulation Model.
Simulates a physical pressure vessel system with realistic dynamics,
controlled fluctuations, and abnormal fault states.
Completely decoupled from visual alarm conditions.
"""

import math
import random
from enum import Enum
from config import (
    DEFAULT_NORMAL_PRESSURE,
    DEFAULT_NORMAL_MIN,
    DEFAULT_NORMAL_MAX,
    DEFAULT_FAULT_PRESSURE,
    PROCESS_RESPONSE_RATE,
    PRESSURE_NOISE_STD
)

class ProcessState(Enum):
    NORMAL = "NORMAL"
    ABNORMAL = "ABNORMAL"


class ProcessModel:
    def __init__(self,
                 normal_pressure: float = DEFAULT_NORMAL_PRESSURE,
                 normal_min: float = DEFAULT_NORMAL_MIN,
                 normal_max: float = DEFAULT_NORMAL_MAX,
                 fault_pressure: float = DEFAULT_FAULT_PRESSURE,
                 seed: int = 42):
        self.normal_pressure = normal_pressure
        self.normal_min = normal_min
        self.normal_max = normal_max
        self.fault_pressure = fault_pressure
        
        self.target_pressure = normal_pressure
        self.current_pressure = normal_pressure
        self.state = ProcessState.NORMAL
        
        self._rng = random.Random(seed)
        self._noise_phase = self._rng.uniform(0, 100)
        self._step_count = 0

    def trigger_fault(self, fault_target_pressure: float = None):
        """Transition underlying process state to ABNORMAL."""
        self.state = ProcessState.ABNORMAL
        self.target_pressure = fault_target_pressure if fault_target_pressure is not None else self.fault_pressure

    def trigger_recovery(self):
        """Transition underlying process state to NORMAL."""
        self.state = ProcessState.NORMAL
        self.target_pressure = self.normal_pressure

    def update(self, dt: float) -> float:
        """
        Update dynamic simulation step.
        Uses exponential response towards target pressure plus slight physical harmonic noise.
        """
        self._step_count += 1
        
        # Exponential approach to target
        rate = PROCESS_RESPONSE_RATE * dt
        if rate > 1.0:
            rate = 1.0
        self.current_pressure += (self.target_pressure - self.current_pressure) * rate
        
        # Small physical process fluctuations (sinusoidal + low-amplitude noise)
        self._noise_phase += dt * 1.5
        harmonic_noise = 0.025 * math.sin(self._noise_phase) + 0.015 * math.cos(self._noise_phase * 2.3)
        stochastic_noise = self._rng.gauss(0, PRESSURE_NOISE_STD * 0.4)
        
        effective_noise = harmonic_noise + stochastic_noise
        display_val = self.current_pressure + effective_noise
        
        # Clamp to realistic physical safety limits
        return max(0.0, min(10.0, display_val))

    def is_abnormal(self) -> bool:
        return self.state == ProcessState.ABNORMAL

    def get_actual_state(self) -> str:
        return self.state.value

    def reset(self):
        self.state = ProcessState.NORMAL
        self.target_pressure = self.normal_pressure
        self.current_pressure = self.normal_pressure
