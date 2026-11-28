"""
Participant Response and Scoring Manager.
Handles Spacebar fault detection keypresses, response windows, latency calculation,
and pause-question scoring.
"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass

@dataclass
class KeyResponseRecord:
    timestamp: float
    keypress: str
    assigned_fault_id: Optional[str]
    latency: Optional[float]
    within_deadline: bool
    is_false_alarm: bool
    is_late_response: bool
    process_state: str
    cue_state: str
    cleared_cue_visible: bool


@dataclass
class QuestionResponseRecord:
    timestamp: float
    question_id: str
    raw_answer: str
    correct_answer: str
    is_correct: bool
    pre_pause_state: str
    cleared_cue_visible: bool


class ResponseManager:
    def __init__(self, response_deadline: float = 5.0):
        self.response_deadline = response_deadline
        self.key_responses: List[KeyResponseRecord] = []
        self.question_responses: List[QuestionResponseRecord] = []
        
        # Track answered fault events to prevent assigning multiple responses to the same fault
        self.detected_fault_ids: set = set()

    def handle_space_press(self,
                           timestamp: float,
                           process_state: str,
                           cue_state: str,
                           cleared_cue_visible: bool,
                           active_fault_id: Optional[str],
                           fault_onsets: Dict[str, float]) -> KeyResponseRecord:
        """
        Evaluates a Spacebar press according to rigorous experimental response rules.
        """
        assigned_fault_id = None
        latency = None
        within_deadline = False
        is_false_alarm = False
        is_late_response = False

        if active_fault_id is not None and active_fault_id in fault_onsets:
            # An active fault is ongoing!
            assigned_fault_id = active_fault_id
            onset_time = fault_onsets[active_fault_id]
            latency = max(0.0, timestamp - onset_time)
            
            if latency <= self.response_deadline:
                within_deadline = True
                self.detected_fault_ids.add(assigned_fault_id)
            else:
                is_late_response = True
        else:
            # No active fault at this moment: check if this is a late response to the most recent fault
            most_recent_fault = None
            most_recent_onset = -1.0
            for fid, onset in fault_onsets.items():
                if onset <= timestamp and onset > most_recent_onset:
                    most_recent_onset = onset
                    most_recent_fault = fid

            if most_recent_fault is not None:
                delta = timestamp - most_recent_onset
                if delta <= self.response_deadline and most_recent_fault not in self.detected_fault_ids:
                    # Still within the deadline window of the recently recovered fault
                    assigned_fault_id = most_recent_fault
                    latency = delta
                    within_deadline = True
                    self.detected_fault_ids.add(assigned_fault_id)
                elif delta <= (self.response_deadline + 2.0) and most_recent_fault not in self.detected_fault_ids:
                    # Slightly beyond deadline: classified as late response, NOT false alarm
                    assigned_fault_id = most_recent_fault
                    latency = delta
                    is_late_response = True
                else:
                    is_false_alarm = True
            else:
                # No fault had ever occurred yet: pure false report
                is_false_alarm = True

        record = KeyResponseRecord(
            timestamp=timestamp,
            keypress="SPACE",
            assigned_fault_id=assigned_fault_id,
            latency=latency,
            within_deadline=within_deadline,
            is_false_alarm=is_false_alarm,
            is_late_response=is_late_response,
            process_state=process_state,
            cue_state=cue_state,
            cleared_cue_visible=cleared_cue_visible
        )
        self.key_responses.append(record)
        return record

    def record_question_response(self,
                                 timestamp: float,
                                 question_id: str,
                                 raw_answer: str,
                                 correct_answer: str,
                                 pre_pause_state: str,
                                 cleared_cue_visible: bool) -> QuestionResponseRecord:
        """Records participant answer to comprehension question."""
        is_correct = (str(raw_answer).strip().upper() == str(correct_answer).strip().upper())
        record = QuestionResponseRecord(
            timestamp=timestamp,
            question_id=question_id,
            raw_answer=raw_answer,
            correct_answer=correct_answer,
            is_correct=is_correct,
            pre_pause_state=pre_pause_state,
            cleared_cue_visible=cleared_cue_visible
        )
        self.question_responses.append(record)
        return record

    def get_summary_metrics(self, total_fault_episodes: int) -> Dict[str, Any]:
        """Calculates experimental summary statistics."""
        total_space_responses = len(self.key_responses)
        within_deadline_count = sum(1 for r in self.key_responses if r.within_deadline)
        late_count = sum(1 for r in self.key_responses if r.is_late_response)
        false_alarm_count = sum(1 for r in self.key_responses if r.is_false_alarm)
        
        valid_latencies = [r.latency for r in self.key_responses if r.within_deadline and r.latency is not None]
        mean_detection_latency = sum(valid_latencies) / len(valid_latencies) if valid_latencies else None

        # Question accuracies
        q1_records = [q for q in self.question_responses if q.question_id == "Q1_PROCESS_STATE"]
        q2_records = [q for q in self.question_responses if q.question_id == "Q2_FAULT_COUNT"]
        
        q1_correct = all(q.is_correct for q in q1_records) if q1_records else None
        q2_correct = all(q.is_correct for q in q2_records) if q2_records else None

        return {
            "total_fault_episodes": total_fault_episodes,
            "total_space_responses": total_space_responses,
            "within_deadline_count": within_deadline_count,
            "late_count": late_count,
            "false_alarm_count": false_alarm_count,
            "mean_detection_latency": mean_detection_latency,
            "q1_state_correct": q1_correct,
            "q2_count_correct": q2_correct
        }

    def reset(self):
        self.key_responses.clear()
        self.question_responses.clear()
        self.detected_fault_ids.clear()
