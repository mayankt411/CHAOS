"""
Central Configuration for Fault Awareness and Alarm Persistence Simulator.
Standardized industrial engineering parameters and experimental variables.
"""

import os
from dataclasses import dataclass, field
from typing import List, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
LOGS_DIR = os.path.join(DATA_DIR, "logs")
CONFIGS_DIR = os.path.join(DATA_DIR, "configurations")
EXPORTS_DIR = os.path.join(DATA_DIR, "exports")

# Ensure required directories exist
for directory in [DATA_DIR, LOGS_DIR, CONFIGS_DIR, EXPORTS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Screen & Display Settings
SCREEN_WIDTH = 1440
SCREEN_HEIGHT = 900
FPS = 60
TRACKING_SAMPLE_RATE_HZ = 30  # Approx 30 Hz logging for tracking data

# UI Theme - Thesis-Quality Industrial HMI Dark Restrained Palette
# Main background: #111820
COLOR_BG_DARK = (17, 24, 32)
# Panel background: #1C2631
COLOR_PANEL_BG = (28, 38, 49)
# Secondary panel / sub-chassis: #242F3B
COLOR_PANEL_SECONDARY = (36, 47, 59)
# Subtle panel borders: refined slate border
COLOR_PANEL_BORDER = (48, 62, 78)
COLOR_PANEL_BORDER_LIGHT = (64, 82, 102)
# Panel header bar
COLOR_PANEL_HEADER = (23, 31, 41)

# Primary & Secondary Typography
# Primary text: #E2E8EE
COLOR_TEXT_WHITE = (226, 232, 238)
# Secondary text: #A6B2BF
COLOR_TEXT_MUTED = (166, 178, 191)
# Subtle tertiary / caption / tick text: #6E7F91
COLOR_TEXT_DIM = (110, 127, 145)

# Semantic Status Colors (Rigorous Industrial Palette)
# Normal state: #36A879
COLOR_NORMAL = (54, 168, 121)
COLOR_NORMAL_MUTED = (22, 68, 50)
COLOR_NORMAL_BORDER = (40, 128, 92)

# Cleared / Retained state: #D9A441 (Restrained Amber)
COLOR_CLEARED = (217, 164, 65)
COLOR_CLEARED_MUTED = (78, 58, 20)
COLOR_CLEARED_BORDER = (168, 126, 48)

# Active fault: #D94B45 (Process Warning Red)
COLOR_FAULT = (217, 75, 69)
COLOR_FAULT_MUTED = (78, 24, 22)
COLOR_FAULT_BORDER = (170, 52, 48)

# Selected Control / Highlight: Restrained Amber Accent
COLOR_SELECTED = (217, 164, 65)
COLOR_SELECTED_BG = (38, 54, 70)

# Inactive / Disabled Control
COLOR_DISABLED_BG = (22, 29, 37)
COLOR_DISABLED_BORDER = (38, 48, 58)
COLOR_DISABLED_TEXT = (75, 88, 102)

# Gauge & Process Instrument Colors
COLOR_GAUGE_DIAL = (20, 27, 35)
COLOR_GAUGE_NEEDLE = (230, 236, 242)
COLOR_GAUGE_ZONE_NORMAL = (54, 168, 121)
COLOR_GAUGE_ZONE_WARNING = (217, 164, 65)
COLOR_GAUGE_ZONE_FAULT = (217, 75, 69)

# Tracking Task Colors
COLOR_TRACKING_BG = (14, 19, 26)
COLOR_TRACKING_GRID = (26, 36, 48)
COLOR_TARGET = (72, 175, 245)         # Crisp technical cyan/blue
COLOR_CURSOR_CROSS = (255, 255, 255)  # Cursor alignment aid

# Process Model Parameters
DEFAULT_NORMAL_PRESSURE = 5.0        # bar
DEFAULT_NORMAL_MIN = 4.0             # bar
DEFAULT_NORMAL_MAX = 6.0             # bar
DEFAULT_FAULT_PRESSURE = 7.5         # bar
DEFAULT_GAUGE_MIN = 0.0              # bar
DEFAULT_GAUGE_MAX = 10.0             # bar
PROCESS_RESPONSE_RATE = 4.5          # Smoothing speed for pressure needle transition
PRESSURE_NOISE_STD = 0.04            # Small controlled fluctuation in normal state

# Experimental Parameter Options
VALID_CONDITIONS = ["A", "B", "C"]
VALID_SCENARIOS = [1, 2, 3, 4]

# Configurable Timing Choices
AVAILABLE_RETENTION_DURATIONS = [0.0, 1.5, 3.0, 6.0]   # seconds after recovery
AVAILABLE_RECURRENCE_INTERVALS = [2.0, 5.0, 9.0]       # seconds between fault 1 recovery & fault 2 onset
DEFAULT_FAULT_DURATION = 1.5                           # seconds
DEFAULT_RESPONSE_DEADLINE = 5.0                        # seconds after fault onset

# Tracking Difficulty Settings
TRACKING_SPEEDS = {
    "EASY": 1.2,
    "MEDIUM": 2.0,
    "HARD": 3.0
}
DEFAULT_TRACKING_DIFFICULTY = "MEDIUM"


@dataclass
class ExperimentConfig:
    """Holds configuration parameters for an experimental trial."""
    participant_id: str = "P001"
    trial_id: str = "T01"
    display_condition: str = "A"        # 'A', 'B', or 'C'
    scenario_id: int = 2               # 1: No Fault, 2: Single Brief, 3: Continuing, 4: Two Brief
    fault_duration: float = 1.5        # Duration of brief fault(s) in seconds
    retention_duration: float = 3.0    # Seconds cue remains visible after recovery
    recurrence_interval: float = 2.0   # Seconds between Fault 1 recovery and Fault 2 onset
    response_deadline: float = 5.0     # Seconds allowed to acknowledge fault
    tracking_difficulty: str = "MEDIUM"
    random_seed: int = 42
    is_practice: bool = False
    is_researcher_mode: bool = False
    enable_pauses: bool = True
    pause_times: List[float] = field(default_factory=list)

    def validate(self) -> Tuple[bool, str]:
        if not self.participant_id.strip():
            return False, "Participant ID cannot be empty."
        if not self.trial_id.strip():
            return False, "Trial ID cannot be empty."
        if self.display_condition not in VALID_CONDITIONS:
            return False, f"Condition must be one of {VALID_CONDITIONS}."
        if self.scenario_id not in VALID_SCENARIOS:
            return False, f"Scenario must be one of {VALID_SCENARIOS}."
        if self.fault_duration <= 0.2:
            return False, "Fault duration must be at least 0.2s."
        if self.retention_duration not in AVAILABLE_RETENTION_DURATIONS:
            if self.retention_duration < 0:
                return False, "Retention duration cannot be negative."
        if self.recurrence_interval < 0.5:
            return False, "Recurrence interval must be at least 0.5s."
        if self.response_deadline < 1.0:
            return False, "Response deadline must be at least 1.0s."
        return True, "Valid configuration."
