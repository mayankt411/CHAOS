"""
Experiment Controller.
Orchestrates the complete lifecycle:
- Screen states (Setup, Instructions, Active Trial, Pause Comprehension, Summary)
- High-resolution monotonic timing
- Coordination between Process Model, Event Engine, Cue Manager, Tracking Task, and Logger
"""

import time
import pygame
from typing import Optional, Dict, Any
from config import (
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    COLOR_BG_DARK,
    COLOR_PANEL_BG,
    COLOR_PANEL_SECONDARY,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_BORDER_LIGHT,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM,
    COLOR_CLEARED,
    COLOR_NORMAL,
    COLOR_SELECTED,
    TRACKING_SAMPLE_RATE_HZ,
    ExperimentConfig
)
from core.process_model import ProcessModel
from core.cue_manager import CueManager
from core.event_engine import EventEngine
from core.response_manager import ResponseManager
from core.tracking_task import TrackingTask
from scenarios.scenario_definitions import ScenarioBuilder, ScheduledEvent
from logging_system.event_logger import ExperimentLogger
from interface.theme import HMITheme
from interface.gauge import PressureGauge
from interface.display_conditions import DisplayConditionRenderer
from interface.tracking_area import TrackingAreaComponent
from interface.question_screen import QuestionScreen
from interface.configuration_screen import ConfigurationScreen
from interface.status_components import StatusComponents

class ExperimentState:
    SETUP = "SETUP"
    INSTRUCTIONS = "INSTRUCTIONS"
    TRIAL_ACTIVE = "TRIAL_ACTIVE"
    PAUSE_QUESTION = "PAUSE_QUESTION"
    TRIAL_SUMMARY = "TRIAL_SUMMARY"


class ExperimentController:
    def __init__(self, surface: pygame.Surface):
        self.surface = surface
        self.state = ExperimentState.SETUP
        
        # Subsystems & Screens
        self.config_screen = ConfigurationScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.question_screen = QuestionScreen(SCREEN_WIDTH, SCREEN_HEIGHT)
        
        # Working Experiment Configuration
        self.config: ExperimentConfig = self.config_screen.config
        
        # Active Trial Objects
        self.process_model: Optional[ProcessModel] = None
        self.cue_manager: Optional[CueManager] = None
        self.event_engine: Optional[EventEngine] = None
        self.response_manager: Optional[ResponseManager] = None
        self.tracking_task: Optional[TrackingTask] = None
        self.logger: Optional[ExperimentLogger] = None
        
        # Visual UI Components
        self.pressure_gauge: Optional[PressureGauge] = None
        self.tracking_component: Optional[TrackingAreaComponent] = None
        
        # Pause Snapshot Data
        self.current_pause_snapshot: Optional[Dict[str, Any]] = None
        self.current_pause_event: Optional[ScheduledEvent] = None
        
        # Monotonic Tracking Sampler
        self.tracking_sample_interval = 1.0 / TRACKING_SAMPLE_RATE_HZ
        self.last_tracking_sample_time = 0.0
        
        # Summary & Diagnostics
        self.last_trial_summary = {}
        self.show_researcher_overlay = True
        self.actual_fps = 60.0

    def start_trial(self, is_practice: bool = False):
        """Initializes and begins an experimental trial."""
        self.config.is_practice = is_practice
        
        # 1. Initialize process model
        self.process_model = ProcessModel(seed=self.config.random_seed)
        
        # 2. Initialize cue manager for selected condition
        self.cue_manager = CueManager(
            condition=self.config.display_condition,
            retention_duration=self.config.retention_duration
        )
        
        # 3. Build deterministic scenario schedule
        events, total_dur, pauses = ScenarioBuilder.build_schedule(
            scenario_id=self.config.scenario_id,
            fault_duration=self.config.fault_duration,
            recurrence_interval=self.config.recurrence_interval,
            include_pause=self.config.enable_pauses
        )
        
        # 4. Initialize event engine
        self.event_engine = EventEngine(events, self.process_model, self.cue_manager)
        
        # 5. Initialize response manager
        self.response_manager = ResponseManager(response_deadline=self.config.response_deadline)
        
        # 6. Initialize tracking task inside dedicated panel
        # Bounds: x = 736, y = 60, w = 680, h = 816
        tracking_rect = (736, 60, 680, 816)
        self.tracking_task = TrackingTask(area_rect=tracking_rect, speed_multiplier=2.0, seed=self.config.random_seed)
        self.tracking_component = TrackingAreaComponent(tracking_rect)
        
        # 7. Initialize calibrated pressure gauge
        # Left column: x = 370, y = 250, radius = 145
        self.pressure_gauge = PressureGauge(center_x=370, center_y=250, radius=145)
        
        # 8. Initialize high-resolution logger
        self.logger = ExperimentLogger(
            participant_id=self.config.participant_id,
            trial_id=self.config.trial_id,
            display_condition=self.config.display_condition,
            scenario_id=self.config.scenario_id,
            is_practice=is_practice
        )
        
        # Wire Event Engine callbacks to Logger
        self.event_engine.on_event_triggered = self._on_engine_event
        self.event_engine.on_cue_expired = self._on_cue_expired
        self.event_engine.on_pause_requested = self._on_pause_requested
        self.event_engine.on_trial_completed = self._on_trial_completed
        
        # Reset timers and start
        self.last_tracking_sample_time = 0.0
        self.event_engine.start()
        self.state = ExperimentState.TRIAL_ACTIVE

    def _on_engine_event(self, event_name: str, event: ScheduledEvent, actual_time: float, proc_state: str, cue_st: str):
        if self.logger:
            self.logger.log_event(
                event_type=event_name,
                event_id=event.event_id,
                scheduled_time=event.time,
                actual_time=actual_time,
                process_state=proc_state,
                cue_state=cue_st,
                retention_timer=self.cue_manager.retention_timer,
                metadata=str(event.metadata) if event.metadata else ""
            )

    def _on_cue_expired(self, actual_time: float):
        if self.logger:
            self.logger.log_event(
                event_type="CUE_DISAPPEARED",
                event_id=None,
                scheduled_time=actual_time,
                actual_time=actual_time,
                process_state=self.process_model.get_actual_state(),
                cue_state=self.cue_manager.cue_state.value,
                retention_timer=0.0,
                metadata="Retention duration expired."
            )

    def _on_pause_requested(self, event: ScheduledEvent, actual_time: float, snapshot: Dict[str, Any]):
        self.current_pause_snapshot = snapshot
        self.current_pause_event = event
        self.question_screen.reset()
        self.state = ExperimentState.PAUSE_QUESTION

    def _on_trial_completed(self, actual_time: float):
        total_faults = len(self.event_engine.fault_onset_timestamps)
        metrics = self.response_manager.get_summary_metrics(total_faults)
        
        if self.logger:
            self.last_trial_summary = self.logger.export_summary(
                trial_duration=actual_time,
                total_fault_episodes=total_faults,
                summary_metrics=metrics
            )
        self.state = ExperimentState.TRIAL_SUMMARY

    def handle_event(self, event: pygame.event.Event):
        """Dispatches Pygame events based on application screen state."""
        if self.state == ExperimentState.SETUP:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = self.config_screen.handle_click(event.pos)
                if action == "ACTION_START_TRIAL":
                    self.config = self.config_screen.config
                    self.state = ExperimentState.INSTRUCTIONS
                elif action == "ACTION_PRACTICE":
                    self.config = self.config_screen.config
                    self.start_trial(is_practice=True)
            elif event.type == pygame.KEYDOWN:
                self.config_screen.handle_key(event)

        elif self.state == ExperimentState.INSTRUCTIONS:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    self.start_trial(is_practice=False)
                elif event.key == pygame.K_ESCAPE:
                    self.state = ExperimentState.SETUP
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.start_trial(is_practice=False)

        elif self.state == ExperimentState.TRIAL_ACTIVE:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    now_t = self.event_engine.elapsed_time
                    record = self.response_manager.handle_space_press(
                        timestamp=now_t,
                        process_state=self.process_model.get_actual_state(),
                        cue_state=self.cue_manager.cue_state.value,
                        cleared_cue_visible=self.cue_manager.is_cleared_cue_visible(),
                        active_fault_id=self.event_engine.active_fault_id,
                        fault_onsets=self.event_engine.fault_onset_timestamps
                    )
                    if self.logger:
                        self.logger.log_space_response(
                            timestamp=now_t,
                            assigned_fault_id=record.assigned_fault_id,
                            latency=record.latency,
                            within_deadline=record.within_deadline,
                            is_false_alarm=record.is_false_alarm,
                            is_late_response=record.is_late_response,
                            process_state=record.process_state,
                            cue_state=record.cue_state,
                            cleared_cue_visible=record.cleared_cue_visible
                        )
                elif event.key == pygame.K_d and self.config.is_researcher_mode:
                    self.show_researcher_overlay = not self.show_researcher_overlay
                elif event.key == pygame.K_ESCAPE:
                    if self.logger:
                        self.logger.log_event(
                            event_type="TRIAL_ABORTED",
                            event_id=None,
                            scheduled_time=self.event_engine.elapsed_time,
                            actual_time=self.event_engine.elapsed_time,
                            process_state=self.process_model.get_actual_state(),
                            cue_state=self.cue_manager.cue_state.value,
                            retention_timer=0.0,
                            metadata="Participant or researcher pressed ESC."
                        )
                    self.state = ExperimentState.SETUP

        elif self.state == ExperimentState.PAUSE_QUESTION:
            chosen_opt = None
            if event.type == pygame.KEYDOWN:
                if self.question_screen.current_stage == 1:
                    if event.key in [pygame.K_1, pygame.K_KP1]:
                        chosen_opt = "NORMAL"
                    elif event.key in [pygame.K_2, pygame.K_KP2]:
                        chosen_opt = "ABNORMAL"
                elif self.question_screen.current_stage == 2:
                    if event.key in [pygame.K_0, pygame.K_KP0]:
                        chosen_opt = "0"
                    elif event.key in [pygame.K_1, pygame.K_KP1]:
                        chosen_opt = "1"
                    elif event.key in [pygame.K_2, pygame.K_KP2]:
                        chosen_opt = "2"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                chosen_opt = self.question_screen.handle_click(event.pos)

            if chosen_opt:
                now_t = self.event_engine.elapsed_time
                if self.question_screen.current_stage == 1:
                    corr_state = self.current_pause_snapshot["expected_state"]
                    self.response_manager.record_question_response(
                        timestamp=now_t,
                        question_id="Q1_PROCESS_STATE",
                        raw_answer=chosen_opt,
                        correct_answer=corr_state,
                        pre_pause_state=self.current_pause_snapshot["process_state"],
                        cleared_cue_visible=self.current_pause_snapshot["is_cleared_cue_visible"]
                    )
                    if self.logger:
                        self.logger.log_question_response(
                            timestamp=now_t,
                            question_id="Q1_PROCESS_STATE",
                            raw_answer=chosen_opt,
                            correct_answer=corr_state,
                            is_correct=(chosen_opt == corr_state),
                            process_state=self.current_pause_snapshot["process_state"],
                            cue_state=self.current_pause_snapshot["cue_state"],
                            cleared_cue_visible=self.current_pause_snapshot["is_cleared_cue_visible"]
                        )
                    self.question_screen.current_stage = 2

                elif self.question_screen.current_stage == 2:
                    corr_cnt = str(self.current_pause_snapshot["expected_fault_count"])
                    self.response_manager.record_question_response(
                        timestamp=now_t,
                        question_id="Q2_FAULT_COUNT",
                        raw_answer=chosen_opt,
                        correct_answer=corr_cnt,
                        pre_pause_state=self.current_pause_snapshot["process_state"],
                        cleared_cue_visible=self.current_pause_snapshot["is_cleared_cue_visible"]
                    )
                    if self.logger:
                        self.logger.log_question_response(
                            timestamp=now_t,
                            question_id="Q2_FAULT_COUNT",
                            raw_answer=chosen_opt,
                            correct_answer=corr_cnt,
                            is_correct=(chosen_opt == corr_cnt),
                            process_state=self.current_pause_snapshot["process_state"],
                            cue_state=self.current_pause_snapshot["cue_state"],
                            cleared_cue_visible=self.current_pause_snapshot["is_cleared_cue_visible"]
                        )
                    # Resume trial
                    self.event_engine.resume()
                    self.state = ExperimentState.TRIAL_ACTIVE

        elif self.state == ExperimentState.TRIAL_SUMMARY:
            if event.type in [pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN]:
                self.state = ExperimentState.SETUP

    def update(self, dt: float):
        """Core update loop for simulation, tracking, and event ticking."""
        if self.state == ExperimentState.TRIAL_ACTIVE:
            self.event_engine.update(dt)
            curr_pres = self.process_model.update(dt)
            
            mouse_pos = pygame.mouse.get_pos()
            tx, ty, err = self.tracking_task.update(dt, mouse_pos)
            
            now_t = self.event_engine.elapsed_time
            if now_t - self.last_tracking_sample_time >= self.tracking_sample_interval:
                self.last_tracking_sample_time = now_t
                if self.logger:
                    self.logger.log_tracking(
                        timestamp=now_t,
                        mouse_x=mouse_pos[0],
                        mouse_y=mouse_pos[1],
                        target_x=tx,
                        target_y=ty,
                        error=err,
                        process_state=self.process_model.get_actual_state()
                    )

    def render(self):
        """Renders the appropriate interface based on state."""
        theme = HMITheme.get()
        
        if self.state == ExperimentState.SETUP:
            self.config_screen.draw(self.surface)

        elif self.state == ExperimentState.INSTRUCTIONS:
            self._render_instructions(theme)

        elif self.state == ExperimentState.TRIAL_ACTIVE:
            self._render_active_trial(theme)

        elif self.state == ExperimentState.PAUSE_QUESTION:
            self.question_screen.draw(self.surface)

        elif self.state == ExperimentState.TRIAL_SUMMARY:
            self._render_trial_summary(theme)

    def _render_instructions(self, theme: HMITheme):
        self.surface.fill(COLOR_BG_DARK)
        w, h = 880, 560
        dx = (SCREEN_WIDTH - w) // 2
        dy = (SCREEN_HEIGHT - h) // 2
        
        HMITheme.draw_panel(self.surface, (dx, dy, w, h),
                            "PARTICIPANT INSTRUCTIONS",
                            "DUAL-TASK EXPERIMENTAL PROTOCOL",
                            header_h=38)

        # Panel content layout
        content_y = dy + 56
        sections = [
            ("PRIMARY TASK 1: MANUAL PURSUIT TRACKING",
             "• Using your mouse, keep the crosshair reticle aligned with the moving target circle on the right.",
             "• The target moves continuously in a smooth, multi-frequency trajectory. Maintain continuous pursuit."),
            ("PRIMARY TASK 2: PROCESS & ALARM MONITORING",
             "• Monitor the circular process pressure gauge and alarm display on the left side of the screen.",
             "• Press [ SPACEBAR ] immediately upon noticing any new abnormal fault occurrence (single crisp press)."),
            ("PERIODIC COMPREHENSION CHECKS",
             "• The process display will periodically suspend to ask two brief state verification questions.",
             "• Answer accurately regarding the exact process condition immediately prior to the pause.")
        ]

        for head, b1, b2 in sections:
            # Section card
            c_rect = pygame.Rect(dx + 28, content_y, w - 56, 100)
            pygame.draw.rect(self.surface, COLOR_PANEL_SECONDARY, c_rect)
            pygame.draw.rect(self.surface, COLOR_PANEL_BORDER, c_rect, 1)
            pygame.draw.rect(self.surface, COLOR_SELECTED, (c_rect.left, c_rect.top, 4, c_rect.height))
            
            h_surf = theme.font_label_bold.render(head, True, COLOR_SELECTED)
            b1_surf = theme.font_caption.render(b1, True, COLOR_TEXT_WHITE)
            b2_surf = theme.font_caption.render(b2, True, COLOR_TEXT_MUTED)
            
            self.surface.blit(h_surf, (c_rect.left + 18, c_rect.top + 12))
            self.surface.blit(b1_surf, (c_rect.left + 18, c_rect.top + 38))
            self.surface.blit(b2_surf, (c_rect.left + 18, c_rect.top + 64))
            
            content_y += 114

        # Action callout bar
        act_rect = pygame.Rect(dx + 28, dy + h - 68, w - 56, 44)
        pygame.draw.rect(self.surface, (20, 36, 28), act_rect)
        pygame.draw.rect(self.surface, COLOR_NORMAL, act_rect, 1)
        a_surf = theme.font_label_bold.render("PRESS [ SPACEBAR ] OR CLICK TO COMMENCE TRIAL", True, COLOR_NORMAL)
        self.surface.blit(a_surf, (act_rect.centerx - a_surf.get_width() // 2, act_rect.centery - a_surf.get_height() // 2))

    def _render_active_trial(self, theme: HMITheme):
        self.surface.fill(COLOR_BG_DARK)
        
        # 1. Top status bar
        StatusComponents.draw_top_bar(
            self.surface,
            SCREEN_WIDTH,
            self.config.participant_id,
            self.config.trial_id,
            self.config.display_condition,
            self.config.scenario_id,
            self.event_engine.elapsed_time,
            self.config.is_practice,
            self.config.is_researcher_mode
        )

        # 2. Left Column: Process Monitoring Chassis (w = 688, h = 816)
        left_rect = (24, 60, 688, 816)
        HMITheme.draw_panel(self.surface, left_rect,
                            "PROCESS MONITORING & VESSEL PRESSURE",
                            "PRIMARY LOOP PRESSURE TRANSMITTER PT-101",
                            header_h=34)

        # 3. Pressure Gauge Component (Centered in upper region of left column)
        curr_p = self.process_model.current_pressure
        is_abnormal = self.process_model.is_abnormal()
        self.pressure_gauge.draw(self.surface, curr_p, is_abnormal)

        # 4. Experimental Display Condition Alarm Representation (Lower Left)
        # Dimensions: x = 44, y = 470, w = 648, h = 180
        cond_rect = (44, 470, 648, 180)
        cue_data = self.cue_manager.get_cue_display_data()
        DisplayConditionRenderer.draw_condition_display(
            self.surface,
            cond_rect,
            self.config.display_condition,
            cue_data,
            is_abnormal
        )

        # 5. Participant Action Prompt Bar (Bottom Left)
        resp_rect = pygame.Rect(44, 668, 648, 186)
        pygame.draw.rect(self.surface, COLOR_PANEL_SECONDARY, resp_rect)
        pygame.draw.rect(self.surface, COLOR_PANEL_BORDER, resp_rect, 1)
        pygame.draw.rect(self.surface, COLOR_SELECTED, (resp_rect.left, resp_rect.top, 4, resp_rect.height))
        
        p_title = theme.font_label_bold.render("PARTICIPANT RESPONSE MANDATE:", True, COLOR_SELECTED)
        p_desc = theme.font_caption.render("Press [ SPACEBAR ] immediately upon noticing a new abnormal fault.", True, COLOR_TEXT_WHITE)
        p_sub = theme.font_caption.render("Do not hold keydown; press once crisply per detected occurrence.", True, COLOR_TEXT_MUTED)
        p_note = theme.font_caption_small.render("Maintain steady manual pursuit tracking on the right-hand task simultaneously.", True, COLOR_TEXT_DIM)
        
        self.surface.blit(p_title, (resp_rect.x + 20, resp_rect.y + 24))
        self.surface.blit(p_desc, (resp_rect.x + 20, resp_rect.y + 60))
        self.surface.blit(p_sub, (resp_rect.x + 20, resp_rect.y + 90))
        self.surface.blit(p_note, (resp_rect.x + 20, resp_rect.y + 130))

        # 6. Right Column: Tracking Task Component
        # Show tracking error in footer ONLY if researcher mode is active
        tx, ty, err = self.tracking_task.target_x, self.tracking_task.target_y, self.tracking_task.current_error
        mx, my = self.tracking_task.mouse_x, self.tracking_task.mouse_y
        self.tracking_component.draw(self.surface, tx, ty, mx, my, err, show_error_metrics=self.config.is_researcher_mode)

        # 7. Optional Researcher Diagnostic Overlay (Researcher Mode Only)
        if self.config.is_researcher_mode and self.show_researcher_overlay:
            overlay_rect = (SCREEN_WIDTH - 430, 70, 410, 180)
            StatusComponents.draw_researcher_overlay(
                self.surface,
                overlay_rect,
                self.process_model.get_actual_state(),
                self.cue_manager.cue_state.value,
                self.event_engine.active_fault_id,
                self.cue_manager.retention_timer,
                self.event_engine.get_time_to_next_event(),
                self.actual_fps
            )

    def _render_trial_summary(self, theme: HMITheme):
        self.surface.fill(COLOR_BG_DARK)
        w, h = 880, 560
        dx = (SCREEN_WIDTH - w) // 2
        dy = (SCREEN_HEIGHT - h) // 2
        
        HMITheme.draw_panel(self.surface, (dx, dy, w, h),
                            "TRIAL COMPLETED",
                            "DATA LOGGING PRESERVED TO EXCEL-READY CSV",
                            header_h=38)

        # Neutral completion banner
        b_rect = pygame.Rect(dx + 28, dy + 56, w - 56, 44)
        pygame.draw.rect(self.surface, (20, 36, 28), b_rect)
        pygame.draw.rect(self.surface, COLOR_NORMAL, b_rect, 1)
        msg = "Trial completed successfully. All experimental telemetry has been preserved."
        m_surf = theme.font_label_bold.render(msg, True, COLOR_NORMAL)
        self.surface.blit(m_surf, (b_rect.centerx - m_surf.get_width() // 2, b_rect.centery - m_surf.get_height() // 2))

        # Metrics Table Chassis
        t_rect = pygame.Rect(dx + 28, dy + 116, w - 56, 360)
        pygame.draw.rect(self.surface, COLOR_PANEL_SECONDARY, t_rect)
        pygame.draw.rect(self.surface, COLOR_PANEL_BORDER, t_rect, 1)

        metrics_y = t_rect.top + 16
        for k, v in self.last_trial_summary.items():
            l_surf = theme.font_caption.render(f"{k.replace('_', ' ').title()}:", True, COLOR_TEXT_MUTED)
            val_surf = theme.font_mono_small.render(str(v), True, COLOR_SELECTED)
            self.surface.blit(l_surf, (t_rect.left + 24, metrics_y))
            self.surface.blit(val_surf, (t_rect.left + 380, metrics_y))
            metrics_y += 22

        cont = "Press ANY KEY or CLICK ANYWHERE to return to protocol setup."
        c_surf = theme.font_mono_micro.render(cont, True, COLOR_TEXT_DIM)
        self.surface.blit(c_surf, (dx + w // 2 - c_surf.get_width() // 2, dy + h - 26))
