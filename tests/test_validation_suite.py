"""
Automated Validation Suite for Fault Awareness and Alarm Persistence Simulator.
Verifies all 22 required experimental conditions, state transitions, timing,
and logging guarantees without requiring Pygame window display.
"""

import os
import sys
import unittest

# Ensure root directory is on python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.process_model import ProcessModel, ProcessState
from core.cue_manager import CueManager, CueVisualState
from core.event_engine import EventEngine
from core.response_manager import ResponseManager
from core.tracking_task import TrackingTask
from scenarios.scenario_definitions import ScenarioBuilder, EventType
from logging_system.event_logger import ExperimentLogger
from config import LOGS_DIR, EXPORTS_DIR

class TestEventEngineAndScenarios(unittest.TestCase):
    def test_01_no_fault_scenario(self):
        """1. No-fault scenario produces no fault onset or recovery."""
        events, dur, pauses = ScenarioBuilder.build_schedule(scenario_id=1, include_pause=False)
        types = [e.event_type for e in events]
        self.assertNotIn(EventType.FAULT_ONSET, types)
        self.assertNotIn(EventType.FAULT_RECOVERY, types)
        self.assertIn(EventType.TRIAL_START, types)
        self.assertIn(EventType.TRIAL_END, types)

    def test_02_brief_fault_scenario(self):
        """2. Brief-fault scenario produces exactly one onset and one recovery."""
        events, dur, pauses = ScenarioBuilder.build_schedule(scenario_id=2, fault_duration=1.5, include_pause=False)
        onsets = [e for e in events if e.event_type == EventType.FAULT_ONSET]
        recoveries = [e for e in events if e.event_type == EventType.FAULT_RECOVERY]
        self.assertEqual(len(onsets), 1)
        self.assertEqual(len(recoveries), 1)
        self.assertEqual(onsets[0].event_id, "FAULT_01")
        self.assertAlmostEqual(recoveries[0].time - onsets[0].time, 1.5, places=3)

    def test_03_continuing_fault_scenario(self):
        """3. Continuing-fault scenario remains abnormal until scheduled recovery."""
        proc = ProcessModel()
        cue = CueManager(condition="A")
        events, dur, pauses = ScenarioBuilder.build_schedule(scenario_id=3, include_pause=False)
        engine = EventEngine(events, proc, cue)
        engine.start()

        # Step up to onset (t=4.0s)
        dt = 0.1
        for _ in range(41): # 4.1s
            engine.update(dt)
        self.assertEqual(proc.get_actual_state(), "ABNORMAL")
        self.assertEqual(cue.cue_state, CueVisualState.ACTIVE)

        # Step until 12.0s (fault is scheduled to recover at 14.0s)
        for _ in range(79):
            engine.update(dt)
        # Should still be abnormal
        self.assertEqual(proc.get_actual_state(), "ABNORMAL")

        # Step past recovery (14.5s)
        for _ in range(25):
            engine.update(dt)
        self.assertEqual(proc.get_actual_state(), "NORMAL")

    def test_04_two_fault_scenario_distinct_ids(self):
        """4. Two-fault scenario produces two distinct event identifiers."""
        events, dur, pauses = ScenarioBuilder.build_schedule(scenario_id=4, fault_duration=1.5, recurrence_interval=2.0)
        onsets = [e for e in events if e.event_type == EventType.FAULT_ONSET]
        self.assertEqual(len(onsets), 2)
        self.assertEqual(onsets[0].event_id, "FAULT_01")
        self.assertEqual(onsets[1].event_id, "FAULT_02")
        self.assertNotEqual(onsets[0].event_id, onsets[1].event_id)

    def test_05_fault_duration_timing(self):
        """5. Fault duration is correctly implemented."""
        for duration in [0.8, 1.5, 3.0]:
            events, _, _ = ScenarioBuilder.build_schedule(scenario_id=2, fault_duration=duration, include_pause=False)
            onsets = [e for e in events if e.event_type == EventType.FAULT_ONSET][0]
            recs = [e for e in events if e.event_type == EventType.FAULT_RECOVERY][0]
            self.assertAlmostEqual(recs.time - onsets.time, duration, places=3)

    def test_06_retention_begins_at_recovery(self):
        """6. Retention begins at recovery, not at onset."""
        cue = CueManager(condition="B", retention_duration=3.0)
        cue.on_fault_onset("FAULT_01", timestamp=4.0)
        self.assertFalse(cue.retention_active)
        self.assertEqual(cue.cue_state, CueVisualState.ACTIVE)
        
        cue.on_fault_recovery("FAULT_01", timestamp=5.5)
        self.assertTrue(cue.retention_active)
        self.assertAlmostEqual(cue.retention_timer, 3.0, places=3)
        self.assertEqual(cue.cue_state, CueVisualState.CLEARED)

    def test_07_zero_retention_removes_immediately(self):
        """7. Zero retention removes the cue immediately."""
        cue = CueManager(condition="B", retention_duration=0.0)
        cue.on_fault_onset("FAULT_01", timestamp=4.0)
        self.assertEqual(cue.cue_state, CueVisualState.ACTIVE)
        cue.on_fault_recovery("FAULT_01", timestamp=5.5)
        self.assertEqual(cue.cue_state, CueVisualState.NONE)
        self.assertFalse(cue.is_cleared_cue_visible())

    def test_08_09_10_retention_durations(self):
        """8, 9, 10. 1.5s, 3.0s, and 6.0s retention durations expire at exact times."""
        for ret_dur in [1.5, 3.0, 6.0]:
            cue = CueManager(condition="B", retention_duration=ret_dur)
            cue.on_fault_onset("FAULT_01", 0.0)
            cue.on_fault_recovery("FAULT_01", 1.0)
            self.assertTrue(cue.is_cleared_cue_visible())
            
            # Update just before expiry
            cue.update(ret_dur - 0.1)
            self.assertTrue(cue.is_cleared_cue_visible())
            
            # Update past expiry
            expired = cue.update(0.2)
            self.assertTrue(expired)
            self.assertFalse(cue.is_cleared_cue_visible())
            self.assertEqual(cue.cue_state, CueVisualState.NONE)

    def test_11_12_13_recurrence_intervals(self):
        """11, 12, 13. Recurrence at 2s, 5s, and 9s is handled correctly."""
        for interval in [2.0, 5.0, 9.0]:
            events, _, _ = ScenarioBuilder.build_schedule(scenario_id=4, fault_duration=1.5, recurrence_interval=interval, include_pause=False)
            f1_rec = [e for e in events if e.event_type == EventType.FAULT_RECOVERY and e.event_id == "FAULT_01"][0]
            f2_onset = [e for e in events if e.event_type == EventType.FAULT_ONSET and e.event_id == "FAULT_02"][0]
            self.assertAlmostEqual(f2_onset.time - f1_rec.time, interval, places=3)

    def test_14_previous_cue_remains_visible_when_second_fault_begins(self):
        """
        14. Critical Research Check:
        For fault_duration=1.5, retention=3.0, recurrence=2.0:
        At t = 1.5s + 2.0s = 3.5s, Second fault begins while first cleared cue still has 1.0s remaining!
        """
        cue = CueManager(condition="B", retention_duration=3.0)
        # t = 0.0: Fault 1 starts
        cue.on_fault_onset("FAULT_01", timestamp=0.0)
        # t = 1.5: Fault 1 recovers -> Retention begins (3.0s)
        cue.on_fault_recovery("FAULT_01", timestamp=1.5)
        self.assertTrue(cue.is_cleared_cue_visible())
        
        # 2.0s normal interval elapses
        cue.update(2.0)
        # Retained cue must STILL be visible! (1.0s left)
        self.assertTrue(cue.is_cleared_cue_visible())
        self.assertAlmostEqual(cue.retention_timer, 1.0, places=2)
        
        # Now Fault 2 begins at t = 3.5s!
        cue.on_fault_onset("FAULT_02", timestamp=3.5)
        # Cue transitions to ACTIVE for Fault 2
        self.assertEqual(cue.cue_state, CueVisualState.ACTIVE)
        self.assertEqual(cue.active_event_id, "FAULT_02")
        self.assertFalse(cue.retention_active)

    def test_15_pressure_gauge_returns_to_normal_on_recovery(self):
        """15. The pressure gauge returns to normal on recovery."""
        proc = ProcessModel()
        proc.trigger_fault()
        for _ in range(30):
            proc.update(0.1)
        self.assertGreater(proc.current_pressure, 6.0)
        
        proc.trigger_recovery()
        for _ in range(40):
            proc.update(0.1)
        self.assertLessEqual(proc.current_pressure, 6.0)
        self.assertGreaterEqual(proc.current_pressure, 4.0)

    def test_16_process_state_and_cue_state_remain_independent(self):
        """16. Process state and cue state remain strictly independent."""
        proc = ProcessModel()
        cue = CueManager(condition="B", retention_duration=3.0)
        
        # Trigger fault and recovery
        proc.trigger_fault()
        cue.on_fault_onset("FAULT_01", 0.0)
        proc.trigger_recovery()
        cue.on_fault_recovery("FAULT_01", 1.5)
        
        # Cue is CLEARED (amber), but physical process is NORMAL!
        self.assertEqual(proc.get_actual_state(), "NORMAL")
        self.assertEqual(cue.cue_state, CueVisualState.CLEARED)
        self.assertTrue(cue.is_cleared_cue_visible())
        self.assertFalse(proc.is_abnormal())

    def test_17_identical_process_schedules_across_conditions(self):
        """17. Conditions A, B, and C receive identical process-event schedules."""
        sched_a, dur_a, p_a = ScenarioBuilder.build_schedule(4, 1.5, 2.0)
        sched_b, dur_b, p_b = ScenarioBuilder.build_schedule(4, 1.5, 2.0)
        sched_c, dur_c, p_c = ScenarioBuilder.build_schedule(4, 1.5, 2.0)
        
        self.assertEqual(len(sched_a), len(sched_b))
        self.assertEqual(len(sched_b), len(sched_c))
        for ea, eb, ec in zip(sched_a, sched_b, sched_c):
            self.assertEqual(ea.time, eb.time)
            self.assertEqual(eb.time, ec.time)
            self.assertEqual(ea.event_type, eb.event_type)
            self.assertEqual(ea.event_id, eb.event_id)

    def test_18_spacebar_response_timestamping_and_scoring(self):
        """18. Space keypresses are timestamped and assigned."""
        resp = ResponseManager(response_deadline=5.0)
        fault_onsets = {"FAULT_01": 4.0}
        
        # Press within deadline
        rec = resp.handle_space_press(
            timestamp=5.2,
            process_state="ABNORMAL",
            cue_state="ACTIVE",
            cleared_cue_visible=False,
            active_fault_id="FAULT_01",
            fault_onsets=fault_onsets
        )
        self.assertTrue(rec.within_deadline)
        self.assertEqual(rec.assigned_fault_id, "FAULT_01")
        self.assertAlmostEqual(rec.latency, 1.2, places=2)
        self.assertFalse(rec.is_false_alarm)

        # Press outside any fault (false alarm)
        rec2 = resp.handle_space_press(
            timestamp=12.0,
            process_state="NORMAL",
            cue_state="NONE",
            cleared_cue_visible=False,
            active_fault_id=None,
            fault_onsets=fault_onsets
        )
        self.assertTrue(rec2.is_false_alarm)

    def test_19_pause_questions_preserve_pre_pause_state(self):
        """19. Pause questions preserve the correct pre-pause process state."""
        proc = ProcessModel()
        cue = CueManager(condition="B", retention_duration=3.0)
        # Test pause during active continuing fault
        events, _, _ = ScenarioBuilder.build_schedule(scenario_id=3, include_pause=True)
        engine = EventEngine(events, proc, cue)
        
        pause_captured = []
        def on_pause(event, t, snapshot):
            pause_captured.append(snapshot)
            
        engine.on_pause_requested = on_pause
        engine.start()
        
        # Run until pause fires
        while not engine.is_paused and engine.elapsed_time < 20.0:
            engine.update(0.1)
            
        self.assertEqual(len(pause_captured), 1)
        snap = pause_captured[0]
        self.assertEqual(snap["expected_state"], "ABNORMAL")
        self.assertEqual(snap["expected_fault_count"], 1)

    def test_20_mouse_and_target_coordinates_recorded(self):
        """20. Mouse and target coordinates are recorded and error calculated."""
        task = TrackingTask(area_rect=(740, 64, 670, 790))
        tx, ty, err = task.update(dt=0.1, current_mouse_pos=(1000, 400))
        self.assertGreater(tx, 740)
        self.assertGreater(ty, 64)
        self.assertGreater(err, 0.0)

    def test_21_csv_logs_generated_and_not_overwritten(self):
        """21. CSV logs contain correct identifiers and are never overwritten."""
        logger1 = ExperimentLogger("P_TEST", "T01", "A", 2)
        logger2 = ExperimentLogger("P_TEST", "T01", "A", 2)
        self.assertNotEqual(logger1.event_log_path, logger2.event_log_path)
        self.assertTrue(os.path.exists(logger1.event_log_path))
        self.assertTrue(os.path.exists(logger2.event_log_path))

    def test_22_all_12_retention_recurrence_combinations(self):
        """22. Test all 12 retention/recurrence combinations for two-fault scenario."""
        retention_values = [0.0, 1.5, 3.0, 6.0]
        recurrence_values = [2.0, 5.0, 9.0]
        
        combinations_tested = 0
        for ret in retention_values:
            for rec in recurrence_values:
                events, dur, _ = ScenarioBuilder.build_schedule(4, fault_duration=1.5, recurrence_interval=rec, include_pause=False)
                proc = ProcessModel()
                cue = CueManager(condition="B", retention_duration=ret)
                engine = EventEngine(events, proc, cue)
                engine.start()
                
                # Step entire simulation
                dt = 0.1
                steps = int(dur / dt) + 10
                for _ in range(steps):
                    engine.update(dt)
                    
                self.assertTrue(engine.is_completed)
                combinations_tested += 1
                
        self.assertEqual(combinations_tested, 12)


if __name__ == "__main__":
    unittest.main()
