"""
Deterministic Real-Time Event Engine.
Executes scheduled experimental events based on a high-resolution monotonic clock,
tracks event transitions, pause states, and notifies observers.
"""

import time
from typing import List, Callable, Optional, Dict, Any
from scenarios.scenario_definitions import ScheduledEvent, EventType
from core.process_model import ProcessModel
from core.cue_manager import CueManager

class EventEngine:
    def __init__(self,
                 events: List[ScheduledEvent],
                 process_model: ProcessModel,
                 cue_manager: CueManager):
        self.scheduled_events: List[ScheduledEvent] = sorted(events, key=lambda e: e.time)
        self.process_model = process_model
        self.cue_manager = cue_manager
        
        self.current_event_index: int = 0
        self.elapsed_time: float = 0.0          # Monotonic active experimental time (excludes pause)
        self.is_running: bool = False
        self.is_paused: bool = False
        self.is_completed: bool = False
        
        self.active_fault_id: Optional[str] = None
        self.fault_onset_timestamps: Dict[str, float] = {}
        self.fault_recovery_timestamps: Dict[str, float] = {}
        
        # Event callbacks
        self.on_event_triggered: Optional[Callable[[str, ScheduledEvent, float, str, str], None]] = None
        self.on_cue_expired: Optional[Callable[[float], None]] = None
        self.on_pause_requested: Optional[Callable[[ScheduledEvent, float, Dict[str, Any]], None]] = None
        self.on_trial_completed: Optional[Callable[[float], None]] = None

    def start(self):
        """Starts experimental execution."""
        self.elapsed_time = 0.0
        self.current_event_index = 0
        self.is_running = True
        self.is_paused = False
        self.is_completed = False

    def pause(self):
        """Pauses the experimental clock."""
        self.is_paused = True

    def resume(self):
        """Resumes the experimental clock."""
        self.is_paused = False

    def update(self, dt: float):
        """
        Main tick method. Advances experimental clock if not paused.
        Processes scheduled events and updates cue retention.
        """
        if not self.is_running or self.is_paused or self.is_completed:
            return

        self.elapsed_time += dt

        # 1. Update Cue Manager retention timer
        cue_expired = self.cue_manager.update(dt)
        if cue_expired and self.on_cue_expired:
            self.on_cue_expired(self.elapsed_time)

        # 2. Check and fire scheduled events that have reached or passed their scheduled time
        while (self.current_event_index < len(self.scheduled_events) and 
               self.elapsed_time >= self.scheduled_events[self.current_event_index].time):
            
            event = self.scheduled_events[self.current_event_index]
            self._execute_event(event)
            self.current_event_index += 1
            
            # If the event triggered a pause (e.g. comprehension question), stop processing further events for this tick
            if self.is_paused:
                break

    def _execute_event(self, event: ScheduledEvent):
        """Executes state changes and fires event listeners."""
        actual_time = self.elapsed_time
        
        if event.event_type == EventType.TRIAL_START:
            if self.on_event_triggered:
                self.on_event_triggered("TRIAL_START", event, actual_time, 
                                        self.process_model.get_actual_state(), 
                                        self.cue_manager.cue_state.value)

        elif event.event_type == EventType.FAULT_ONSET:
            self.active_fault_id = event.event_id
            self.fault_onset_timestamps[event.event_id] = actual_time
            self.process_model.trigger_fault()
            self.cue_manager.on_fault_onset(event.event_id, actual_time)
            
            if self.on_event_triggered:
                self.on_event_triggered("FAULT_ONSET", event, actual_time,
                                        self.process_model.get_actual_state(),
                                        self.cue_manager.cue_state.value)

        elif event.event_type == EventType.FAULT_RECOVERY:
            self.fault_recovery_timestamps[event.event_id] = actual_time
            self.process_model.trigger_recovery()
            self.cue_manager.on_fault_recovery(event.event_id, actual_time)
            self.active_fault_id = None
            
            if self.on_event_triggered:
                self.on_event_triggered("FAULT_RECOVERY", event, actual_time,
                                        self.process_model.get_actual_state(),
                                        self.cue_manager.cue_state.value)

        elif event.event_type == EventType.PAUSE_QUESTION:
            # Capture exact pre-pause state snapshot for scoring
            snapshot = {
                "pre_pause_time": actual_time,
                "process_state": self.process_model.get_actual_state(),
                "cue_state": self.cue_manager.cue_state.value,
                "is_cleared_cue_visible": self.cue_manager.is_cleared_cue_visible(),
                "is_active_cue_visible": self.cue_manager.is_active_cue_visible(),
                "expected_state": event.metadata.get("expected_state", self.process_model.get_actual_state()),
                "expected_fault_count": event.metadata.get("expected_fault_count", len(self.fault_onset_timestamps))
            }
            # Pause clock immediately
            self.pause()
            
            if self.on_event_triggered:
                self.on_event_triggered("PAUSE_STARTED", event, actual_time,
                                        self.process_model.get_actual_state(),
                                        self.cue_manager.cue_state.value)
            if self.on_pause_requested:
                self.on_pause_requested(event, actual_time, snapshot)

        elif event.event_type == EventType.TRIAL_END:
            self.is_completed = True
            self.is_running = False
            if self.on_event_triggered:
                self.on_event_triggered("TRIAL_COMPLETED", event, actual_time,
                                        self.process_model.get_actual_state(),
                                        self.cue_manager.cue_state.value)
            if self.on_trial_completed:
                self.on_trial_completed(actual_time)

    def get_time_to_next_event(self) -> float:
        """Returns seconds until the next scheduled event or 0.0 if done."""
        if self.current_event_index < len(self.scheduled_events):
            return max(0.0, self.scheduled_events[self.current_event_index].time - self.elapsed_time)
        return 0.0
