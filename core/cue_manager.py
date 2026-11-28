"""
Cue State Manager.
Manages visual alarm indicators, retention timers, and presentation states
for Conditions A, B, and C.
Crucially keeps Cue State distinct from physical Process State.
"""

from enum import Enum
from typing import Optional, Dict, Any

class CueVisualState(Enum):
    NONE = "NONE"             # No indicator visible
    ACTIVE = "ACTIVE"         # Active fault visual (Red, high priority)
    CLEARED = "CLEARED"       # Cleared/retained visual (Amber, process recovered)


class CueManager:
    def __init__(self, condition: str, retention_duration: float = 3.0):
        self.condition = condition.upper()  # 'A', 'B', or 'C'
        self.retention_duration = retention_duration
        
        self.cue_state = CueVisualState.NONE
        self.active_event_id: Optional[str] = None
        self.retained_event_id: Optional[str] = None
        self.retention_timer: float = 0.0
        self.retention_active: bool = False
        
        # Condition C specific tracking: maintains dedicated current state and recent history
        self.current_process_cue: str = "NORMAL"  # "NORMAL" or "ABNORMAL"
        self.history_event_id: Optional[str] = None
        self.history_status: Optional[str] = None # None, "ACTIVE", or "CLEARED"
        self.history_timer: float = 0.0

    def on_fault_onset(self, event_id: str, timestamp: float):
        """
        Handle fault onset.
        Condition A: Shows immediate fault indicator.
        Condition B: Shows ACTIVE indicator. If previous cleared cue was visible, it is replaced by ACTIVE.
        Condition C: Current status -> ABNORMAL. Recent event -> ACTIVE for this event_id.
        """
        self.active_event_id = event_id
        self.retention_active = False
        self.retention_timer = 0.0
        
        if self.condition == "A":
            self.cue_state = CueVisualState.ACTIVE
        elif self.condition == "B":
            self.cue_state = CueVisualState.ACTIVE
            self.retained_event_id = None
        elif self.condition == "C":
            self.current_process_cue = "ABNORMAL"
            self.cue_state = CueVisualState.ACTIVE
            self.history_event_id = event_id
            self.history_status = "ACTIVE"
            self.history_timer = 0.0

    def on_fault_recovery(self, event_id: str, timestamp: float):
        """
        Handle fault recovery.
        Condition A: Cue removed immediately.
        Condition B: If retention_duration > 0, cue transitions to CLEARED and timer starts.
                     Otherwise (retention_duration == 0), cue disappears immediately.
        Condition C: Current status -> NORMAL. Recent event -> CLEARED (if retention > 0).
        """
        if self.condition == "A":
            self.cue_state = CueVisualState.NONE
            self.active_event_id = None
            self.retention_active = False
            self.retention_timer = 0.0
        elif self.condition == "B":
            if self.retention_duration > 0:
                self.cue_state = CueVisualState.CLEARED
                self.retained_event_id = event_id
                self.active_event_id = None
                self.retention_active = True
                self.retention_timer = self.retention_duration
            else:
                self.cue_state = CueVisualState.NONE
                self.active_event_id = None
                self.retained_event_id = None
                self.retention_active = False
                self.retention_timer = 0.0
        elif self.condition == "C":
            self.current_process_cue = "NORMAL"
            if self.retention_duration > 0:
                self.history_status = "CLEARED"
                self.history_event_id = event_id
                self.cue_state = CueVisualState.CLEARED
                self.retention_active = True
                self.retention_timer = self.retention_duration
            else:
                self.history_status = None
                self.history_event_id = None
                self.cue_state = CueVisualState.NONE
                self.retention_active = False
                self.retention_timer = 0.0
            self.active_event_id = None

    def update(self, dt: float) -> bool:
        """
        Update retention timers.
        Returns True if a cue expired and was removed during this update step.
        """
        expired = False
        if self.retention_active:
            self.retention_timer -= dt
            if self.retention_timer <= 0:
                self.retention_timer = 0.0
                self.retention_active = False
                expired = True
                
                if self.condition == "B":
                    self.cue_state = CueVisualState.NONE
                    self.retained_event_id = None
                elif self.condition == "C":
                    self.history_status = None
                    self.history_event_id = None
                    if self.cue_state == CueVisualState.CLEARED:
                        self.cue_state = CueVisualState.NONE
        return expired

    def is_cleared_cue_visible(self) -> bool:
        """Check if a previously cleared cue is currently being retained."""
        if self.condition == "A":
            return False
        if self.condition == "B":
            return self.cue_state == CueVisualState.CLEARED
        if self.condition == "C":
            return self.history_status == "CLEARED"
        return False

    def is_active_cue_visible(self) -> bool:
        """Check if an active fault cue is currently visible."""
        if self.condition in ["A", "B"]:
            return self.cue_state == CueVisualState.ACTIVE
        if self.condition == "C":
            return self.current_process_cue == "ABNORMAL"
        return False

    def get_cue_display_data(self) -> Dict[str, Any]:
        """Provides structured visual representation data for UI renderers."""
        return {
            "condition": self.condition,
            "cue_state": self.cue_state.value,
            "is_active": self.is_active_cue_visible(),
            "is_cleared": self.is_cleared_cue_visible(),
            "active_event_id": self.active_event_id,
            "retained_event_id": self.retained_event_id,
            "retention_timer": max(0.0, self.retention_timer),
            "current_process_cue": self.current_process_cue,
            "history_event_id": self.history_event_id,
            "history_status": self.history_status
        }

    def reset(self):
        self.cue_state = CueVisualState.NONE
        self.active_event_id = None
        self.retained_event_id = None
        self.retention_timer = 0.0
        self.retention_active = False
        self.current_process_cue = "NORMAL"
        self.history_event_id = None
        self.history_status = None
