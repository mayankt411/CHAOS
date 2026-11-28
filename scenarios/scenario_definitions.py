"""
Scenario Definitions and Deterministic Timing Scheduler.
Generates experimental event schedules for the four research scenarios:
1. Scenario 1: No Fault
2. Scenario 2: One brief fault followed by recovery
3. Scenario 3: One continuing fault
4. Scenario 4: Two brief faults separated by normal operation
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple
from enum import Enum

class EventType(Enum):
    TRIAL_START = "TRIAL_START"
    FAULT_ONSET = "FAULT_ONSET"
    FAULT_RECOVERY = "FAULT_RECOVERY"
    TRIAL_END = "TRIAL_END"
    PAUSE_QUESTION = "PAUSE_QUESTION"

@dataclass
class ScheduledEvent:
    time: float                    # Scheduled offset from trial start (seconds)
    event_type: EventType
    event_id: Optional[str] = None # Unique fault event ID (e.g., 'FAULT_01', 'FAULT_02')
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


Tuple_Schedule = Tuple[List[ScheduledEvent], float, List[float]]


class ScenarioBuilder:
    @staticmethod
    def build_schedule(scenario_id: int,
                       fault_duration: float = 1.5,
                       recurrence_interval: float = 2.0,
                       include_pause: bool = True) -> Tuple_Schedule:
        """
        Builds the deterministic event sequence for a given scenario.
        Returns a tuple of (events_list, total_trial_duration, pause_times).
        """
        events: List[ScheduledEvent] = []
        pause_times: List[float] = []
        
        # Consistent initial baseline monitoring period before first fault
        initial_baseline = 4.0
        
        # Always start trial at t = 0.0
        events.append(ScheduledEvent(time=0.0, event_type=EventType.TRIAL_START))
        
        if scenario_id == 1:
            # SCENARIO 1: NO FAULT
            # Total duration 18.0s
            total_duration = 18.0
            if include_pause:
                # Pause at t = 10.0s during normal baseline
                pause_time = 10.0
                pause_times.append(pause_time)
                events.append(ScheduledEvent(time=pause_time, event_type=EventType.PAUSE_QUESTION,
                                             metadata={"expected_state": "NORMAL", "expected_fault_count": 0}))
            events.append(ScheduledEvent(time=total_duration, event_type=EventType.TRIAL_END))
            
        elif scenario_id == 2:
            # SCENARIO 2: ONE BRIEF FAULT FOLLOWED BY RECOVERY
            # t = 4.0s: Fault 1 onset
            t_fault1_onset = initial_baseline
            t_fault1_rec = t_fault1_onset + fault_duration
            
            events.append(ScheduledEvent(time=t_fault1_onset, event_type=EventType.FAULT_ONSET, event_id="FAULT_01"))
            events.append(ScheduledEvent(time=t_fault1_rec, event_type=EventType.FAULT_RECOVERY, event_id="FAULT_01"))
            
            # Post-recovery monitoring window
            total_duration = t_fault1_rec + 9.0
            if include_pause:
                # Pause at t = t_fault1_rec + 2.0s (evaluates cleared/recovered cue awareness)
                pause_time = t_fault1_rec + 2.0
                pause_times.append(pause_time)
                events.append(ScheduledEvent(time=pause_time, event_type=EventType.PAUSE_QUESTION,
                                             metadata={"expected_state": "NORMAL", "expected_fault_count": 1}))
            events.append(ScheduledEvent(time=total_duration, event_type=EventType.TRIAL_END))
            
        elif scenario_id == 3:
            # SCENARIO 3: ONE CONTINUING FAULT
            # t = 4.0s: Fault 1 onset, remains active for 10.0s before recovering
            t_fault1_onset = initial_baseline
            continuing_duration = 10.0
            t_fault1_rec = t_fault1_onset + continuing_duration
            
            events.append(ScheduledEvent(time=t_fault1_onset, event_type=EventType.FAULT_ONSET, event_id="FAULT_01"))
            
            if include_pause:
                # Pause while fault is actively continuing at t = 8.0s
                pause_time = t_fault1_onset + 4.0
                pause_times.append(pause_time)
                events.append(ScheduledEvent(time=pause_time, event_type=EventType.PAUSE_QUESTION,
                                             metadata={"expected_state": "ABNORMAL", "expected_fault_count": 1}))
                                             
            events.append(ScheduledEvent(time=t_fault1_rec, event_type=EventType.FAULT_RECOVERY, event_id="FAULT_01"))
            total_duration = t_fault1_rec + 4.0
            events.append(ScheduledEvent(time=total_duration, event_type=EventType.TRIAL_END))
            
        elif scenario_id == 4:
            # SCENARIO 4: TWO BRIEF FAULTS SEPARATED BY NORMAL OPERATION
            # Crucial condition for alarm persistence research:
            # t = 4.0: Fault 1 onset
            # t = 4.0 + fault_duration: Fault 1 recovery
            # t = 4.0 + fault_duration + recurrence_interval: Fault 2 onset (DISTINCT EVENT ID)
            # t = 4.0 + fault_duration + recurrence_interval + fault_duration: Fault 2 recovery
            t_f1_onset = initial_baseline
            t_f1_rec = t_f1_onset + fault_duration
            t_f2_onset = t_f1_rec + recurrence_interval
            t_f2_rec = t_f2_onset + fault_duration
            
            events.append(ScheduledEvent(time=t_f1_onset, event_type=EventType.FAULT_ONSET, event_id="FAULT_01"))
            events.append(ScheduledEvent(time=t_f1_rec, event_type=EventType.FAULT_RECOVERY, event_id="FAULT_01"))
            events.append(ScheduledEvent(time=t_f2_onset, event_type=EventType.FAULT_ONSET, event_id="FAULT_02"))
            events.append(ScheduledEvent(time=t_f2_rec, event_type=EventType.FAULT_RECOVERY, event_id="FAULT_02"))
            
            total_duration = t_f2_rec + 6.0
            if include_pause:
                # Pause after second fault recovery
                pause_time = t_f2_rec + 1.5
                pause_times.append(pause_time)
                events.append(ScheduledEvent(time=pause_time, event_type=EventType.PAUSE_QUESTION,
                                             metadata={"expected_state": "NORMAL", "expected_fault_count": 2}))
            events.append(ScheduledEvent(time=total_duration, event_type=EventType.TRIAL_END))
            
        else:
            raise ValueError(f"Unknown scenario ID: {scenario_id}")
            
        # Ensure events are sorted strictly by scheduled time
        events.sort(key=lambda ev: ev.time)
        return events, total_duration, pause_times


Tuple_Schedule = tuple[List[ScheduledEvent], float, List[float]]
