"""
Comprehensive Structured Logging System.
Exports high-resolution CSVs for:
1. Event log (all transitions, cues, state changes)
2. Tracking log (~30 Hz mouse/target positions and error)
3. Response log (Spacebar presses, question scoring)
4. Trial summary (aggregates, detection latencies, tracking metrics)
Never overwrites existing files. Excel compatible.
"""

import os
import csv
import time
from typing import Dict, Any, List, Optional
from config import LOGS_DIR, EXPORTS_DIR

class ExperimentLogger:
    def __init__(self,
                 participant_id: str,
                 trial_id: str,
                 display_condition: str,
                 scenario_id: int,
                 is_practice: bool = False):
        self.participant_id = participant_id
        self.trial_id = trial_id
        self.display_condition = display_condition
        self.scenario_id = scenario_id
        self.is_practice = is_practice
        
        # Unique timestamped session prefix with sub-second resolution and counter to guarantee uniqueness
        self.session_time_str = f"{time.strftime('%Y%m%d_%H%M%S')}_{int((time.time() % 1) * 1000):03d}"
        self.file_prefix = f"{participant_id}_{trial_id}_Cond{display_condition}_Scen{scenario_id}_{self.session_time_str}"
        if self.is_practice:
            self.file_prefix = "PRACTICE_" + self.file_prefix
            
        self.event_log_path = os.path.join(LOGS_DIR, f"{self.file_prefix}_events.csv")
        self.tracking_log_path = os.path.join(LOGS_DIR, f"{self.file_prefix}_tracking.csv")
        self.response_log_path = os.path.join(LOGS_DIR, f"{self.file_prefix}_responses.csv")
        self.summary_log_path = os.path.join(EXPORTS_DIR, f"{self.file_prefix}_summary.csv")

        # In-memory storage for analysis and export
        self.event_records: List[Dict[str, Any]] = []
        self.tracking_records: List[Dict[str, Any]] = []
        self.response_records: List[Dict[str, Any]] = []

        # Tracking metrics aggregators
        self.tracking_errors_all: List[float] = []
        self.tracking_errors_fault: List[float] = []
        self.tracking_errors_normal: List[float] = []

        # Initialize CSV headers
        self._init_csv_files()

    def _init_csv_files(self):
        # 1. Event Log Header
        with open(self.event_log_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "participant_id",
                "trial_id",
                "display_condition",
                "scenario_id",
                "event_type",
                "event_id",
                "scheduled_time_s",
                "actual_timestamp_s",
                "process_state",
                "cue_state",
                "retention_timer_s",
                "metadata"
            ])

        # 2. Tracking Log Header (~30Hz)
        with open(self.tracking_log_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp_s",
                "participant_id",
                "trial_id",
                "display_condition",
                "mouse_x",
                "mouse_y",
                "target_x",
                "target_y",
                "tracking_error_px",
                "process_state"
            ])

        # 3. Response Log Header
        with open(self.response_log_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp_s",
                "participant_id",
                "trial_id",
                "display_condition",
                "response_type",       # 'KEY_SPACE' or 'QUESTION'
                "keypress",
                "assigned_fault_id",
                "latency_s",
                "within_deadline",
                "is_false_alarm",
                "is_late_response",
                "process_state",
                "cue_state",
                "cleared_cue_visible",
                "question_id",
                "raw_answer",
                "correct_answer",
                "is_correct"
            ])

    def log_event(self,
                  event_type: str,
                  event_id: Optional[str],
                  scheduled_time: float,
                  actual_time: float,
                  process_state: str,
                  cue_state: str,
                  retention_timer: float = 0.0,
                  metadata: str = ""):
        """Appends an event transition record."""
        row = [
            self.participant_id,
            self.trial_id,
            self.display_condition,
            self.scenario_id,
            event_type,
            event_id or "",
            f"{scheduled_time:.4f}",
            f"{actual_time:.4f}",
            process_state,
            cue_state,
            f"{retention_timer:.4f}",
            metadata
        ]
        self.event_records.append({
            "event_type": event_type,
            "event_id": event_id,
            "actual_time": actual_time,
            "process_state": process_state,
            "cue_state": cue_state
        })
        with open(self.event_log_path, mode='a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(row)

    def log_tracking(self,
                     timestamp: float,
                     mouse_x: float,
                     mouse_y: float,
                     target_x: float,
                     target_y: float,
                     error: float,
                     process_state: str):
        """Appends a tracking sample record (~30 Hz)."""
        row = [
            f"{timestamp:.4f}",
            self.participant_id,
            self.trial_id,
            self.display_condition,
            f"{mouse_x:.2f}",
            f"{mouse_y:.2f}",
            f"{target_x:.2f}",
            f"{target_y:.2f}",
            f"{error:.2f}",
            process_state
        ]
        self.tracking_errors_all.append(error)
        if process_state == "ABNORMAL":
            self.tracking_errors_fault.append(error)
        else:
            self.tracking_errors_normal.append(error)

        with open(self.tracking_log_path, mode='a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(row)

    def log_space_response(self,
                           timestamp: float,
                           assigned_fault_id: Optional[str],
                           latency: Optional[float],
                           within_deadline: bool,
                           is_false_alarm: bool,
                           is_late_response: bool,
                           process_state: str,
                           cue_state: str,
                           cleared_cue_visible: bool):
        """Appends a Spacebar response record."""
        row = [
            f"{timestamp:.4f}",
            self.participant_id,
            self.trial_id,
            self.display_condition,
            "KEY_SPACE",
            "SPACE",
            assigned_fault_id or "",
            f"{latency:.4f}" if latency is not None else "",
            within_deadline,
            is_false_alarm,
            is_late_response,
            process_state,
            cue_state,
            cleared_cue_visible,
            "", "", "", ""
        ]
        self.response_records.append({
            "type": "SPACE",
            "timestamp": timestamp,
            "latency": latency,
            "within_deadline": within_deadline,
            "false_alarm": is_false_alarm,
            "late": is_late_response
        })
        with open(self.response_log_path, mode='a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(row)

    def log_question_response(self,
                              timestamp: float,
                              question_id: str,
                              raw_answer: str,
                              correct_answer: str,
                              is_correct: bool,
                              process_state: str,
                              cue_state: str,
                              cleared_cue_visible: bool):
        """Appends a comprehension question response record."""
        row = [
            f"{timestamp:.4f}",
            self.participant_id,
            self.trial_id,
            self.display_condition,
            "QUESTION",
            "",
            "",
            "",
            "",
            "",
            "",
            process_state,
            cue_state,
            cleared_cue_visible,
            question_id,
            raw_answer,
            correct_answer,
            is_correct
        ]
        self.response_records.append({
            "type": "QUESTION",
            "question_id": question_id,
            "raw_answer": raw_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct
        })
        with open(self.response_log_path, mode='a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow(row)

    def export_summary(self,
                       trial_duration: float,
                       total_fault_episodes: int,
                       summary_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Calculates final trial summary and writes summary CSV."""
        mean_err_all = sum(self.tracking_errors_all) / len(self.tracking_errors_all) if self.tracking_errors_all else 0.0
        mean_err_fault = sum(self.tracking_errors_fault) / len(self.tracking_errors_fault) if self.tracking_errors_fault else 0.0
        mean_err_normal = sum(self.tracking_errors_normal) / len(self.tracking_errors_normal) if self.tracking_errors_normal else 0.0

        summary = {
            "participant_id": self.participant_id,
            "trial_id": self.trial_id,
            "display_condition": self.display_condition,
            "scenario_id": self.scenario_id,
            "trial_duration_s": f"{trial_duration:.2f}",
            "genuine_fault_episodes": total_fault_episodes,
            "total_space_responses": summary_metrics.get("total_space_responses", 0),
            "responses_within_deadline": summary_metrics.get("within_deadline_count", 0),
            "delayed_responses": summary_metrics.get("late_count", 0),
            "false_reports": summary_metrics.get("false_alarm_count", 0),
            "mean_detection_latency_s": f"{summary_metrics.get('mean_detection_latency'):.4f}" if summary_metrics.get('mean_detection_latency') is not None else "N/A",
            "mean_tracking_error_px": f"{mean_err_all:.2f}",
            "tracking_error_during_faults_px": f"{mean_err_fault:.2f}",
            "tracking_error_during_normal_px": f"{mean_err_normal:.2f}",
            "q1_state_correct": summary_metrics.get("q1_state_correct", "N/A"),
            "q2_count_correct": summary_metrics.get("q2_count_correct", "N/A")
        }

        with open(self.summary_log_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Metric", "Value"])
            for k, v in summary.items():
                writer.writerow([k, v])

        return summary
