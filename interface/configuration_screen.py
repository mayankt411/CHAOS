"""
Researcher Experiment Setup & Configuration Screen.
Enables full experimental parameter selection:
- Participant & Trial identifiers
- Conditions A, B, C
- Scenarios 1 to 4
- Configurable Fault Duration (e.g. 1.5s)
- Cue Retention Durations (0s, 1.5s, 3s, 6s)
- Recurrence Intervals (2s, 5s, 9s)
- Tracking Difficulty and Response Deadlines
- Researcher Validation Mode toggle
Includes explicit explanations of each timing parameter and dynamic enabling/disabling.
"""

import pygame
from config import (
    COLOR_BG_DARK,
    COLOR_PANEL_BG,
    COLOR_PANEL_SECONDARY,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_BORDER_LIGHT,
    COLOR_PANEL_HEADER,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM,
    COLOR_NORMAL,
    COLOR_CLEARED,
    COLOR_FAULT,
    COLOR_SELECTED,
    COLOR_SELECTED_BG,
    COLOR_DISABLED_BG,
    COLOR_DISABLED_BORDER,
    COLOR_DISABLED_TEXT,
    AVAILABLE_RETENTION_DURATIONS,
    AVAILABLE_RECURRENCE_INTERVALS,
    ExperimentConfig
)
from interface.theme import HMITheme

class ConfigurationScreen:
    def __init__(self, screen_w: int, screen_h: int):
        self.w = screen_w
        self.h = screen_h
        
        # Working configuration instance
        self.config = ExperimentConfig()
        
        # Interactive UI buttons/inputs
        self.click_rects = {}
        self.active_text_input = None  # 'participant_id' or 'trial_id'

    def draw(self, surface: pygame.Surface):
        theme = HMITheme.get()
        surface.fill(COLOR_BG_DARK)
        self.click_rects.clear()

        # Top Header Banner
        top_h = 52
        pygame.draw.rect(surface, (14, 19, 26), (0, 0, self.w, top_h))
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (0, top_h), (self.w, top_h), 1)
        
        # Technical amber brand accent mark
        pygame.draw.rect(surface, COLOR_SELECTED, (24, 16, 4, 20))
        t_surf = theme.font_title.render("FAULT AWARENESS SIMULATION", True, COLOR_TEXT_WHITE)
        s_surf = theme.font_subtitle.render("// RESEARCH WORKSTATION & EXPERIMENTAL PROTOCOL SETUP", True, COLOR_TEXT_MUTED)
        surface.blit(t_surf, (36, 15))
        surface.blit(s_surf, (36 + t_surf.get_width() + 16, 19))

        # Precision 2-Column Grid Layout (Engineered balance: 680px left, 680px right, 24px margins)
        col_w = 680
        col1_x = 24
        col2_x = 736
        start_y = 66
        
        # Dynamic State Conditions:
        # Scenario 4 involves recurrence: interval is enabled only for Scenario 4
        recurrence_enabled = (self.config.scenario_id == 4)
        # Condition A immediately removes cues: retention duration is functionally enabled for B and C
        retention_enabled = (self.config.display_condition in ["B", "C"])

        # =========================================================================
        # COLUMN 1: TRIAL SPECIFICATION & EXPERIMENTAL CONDITIONS
        # =========================================================================
        
        # --- Section 1: Trial Identifiers (Height: 120px) ---
        sec1_h = 120
        HMITheme.draw_panel(surface, (col1_x, start_y, col_w, sec1_h), "1. TRIAL IDENTIFIERS", "PARTICIPANT & SESSION CODES")
        
        id_y = start_y + 44
        lbl_p = theme.font_caption.render("PARTICIPANT ID:", True, COLOR_TEXT_MUTED)
        lbl_t = theme.font_caption.render("TRIAL ID:", True, COLOR_TEXT_MUTED)
        surface.blit(lbl_p, (col1_x + 20, id_y))
        surface.blit(lbl_t, (col1_x + 350, id_y))

        p_box = pygame.Rect(col1_x + 20, id_y + 18, 300, 38)
        t_box = pygame.Rect(col1_x + 350, id_y + 18, 300, 38)
        
        p_border = COLOR_SELECTED if self.active_text_input == "participant_id" else COLOR_PANEL_BORDER
        t_border = COLOR_SELECTED if self.active_text_input == "trial_id" else COLOR_PANEL_BORDER
        
        pygame.draw.rect(surface, (18, 25, 34), p_box)
        pygame.draw.rect(surface, p_border, p_box, 1)
        pygame.draw.rect(surface, (18, 25, 34), t_box)
        pygame.draw.rect(surface, t_border, t_box, 1)

        p_txt = theme.font_mono_medium.render(self.config.participant_id, True, COLOR_TEXT_WHITE)
        t_txt = theme.font_mono_medium.render(self.config.trial_id, True, COLOR_TEXT_WHITE)
        surface.blit(p_txt, (p_box.x + 12, p_box.y + 7))
        surface.blit(t_txt, (t_box.x + 12, t_box.y + 7))

        self.click_rects["INPUT_PARTICIPANT"] = p_box
        self.click_rects["INPUT_TRIAL"] = t_box

        # --- Section 2: Display Condition (Experimental Independent Variable) ---
        sec2_y = start_y + sec1_h + 14
        sec2_h = 246
        HMITheme.draw_panel(surface, (col1_x, sec2_y, col_w, sec2_h), "2. DISPLAY CONDITION", "PRIMARY EXPERIMENTAL INDEPENDENT VARIABLE")
        
        cond_btns = [
            ("A", "CONDITION A: IMMEDIATE CUE REMOVAL", "Alarm indicator visible strictly while process is abnormal; immediate removal on recovery."),
            ("B", "CONDITION B: RETAINED ALARM INDICATOR", "Single indicator transitions from Active Red to Cleared Amber, retained post-recovery."),
            ("C", "CONDITION C: SEPARATE STATUS & RECENT HISTORY", "Independent Current Process indicator (Normal/Abnormal) + dedicated Recent History indicator.")
        ]
        
        c_item_y = sec2_y + 42
        for cid, title, desc in cond_btns:
            brect = pygame.Rect(col1_x + 18, c_item_y, col_w - 36, 60)
            is_sel = (self.config.display_condition == cid)
            
            bg_col = COLOR_SELECTED_BG if is_sel else (22, 30, 40)
            border_col = COLOR_SELECTED if is_sel else COLOR_PANEL_BORDER
            
            pygame.draw.rect(surface, bg_col, brect)
            pygame.draw.rect(surface, border_col, brect, 1)
            
            # Left accent indicator
            pygame.draw.rect(surface, COLOR_SELECTED if is_sel else (38, 50, 64), (brect.left, brect.top, 5, brect.height))
            
            t_col = COLOR_TEXT_WHITE if is_sel else COLOR_TEXT_MUTED
            t_s = theme.font_label_bold.render(title, True, t_col)
            d_s = theme.font_caption.render(desc, True, COLOR_TEXT_MUTED if is_sel else COLOR_TEXT_DIM)
            surface.blit(t_s, (brect.x + 18, brect.y + 10))
            surface.blit(d_s, (brect.x + 18, brect.y + 32))
            
            self.click_rects[f"COND_{cid}"] = brect
            c_item_y += 66

        # --- Section 3: Experimental Scenario ---
        sec3_y = sec2_y + sec2_h + 14
        sec3_h = 420
        HMITheme.draw_panel(surface, (col1_x, sec3_y, col_w, sec3_h), "3. EXPERIMENTAL SCENARIOS", "DETERMINISTIC SCRIPTED TIMING SEQUENCES")

        scen_btns = [
            (1, "SCENARIO 1: NO FAULT (BASELINE)", "Process remains within normal operating limits throughout trial. Measures baseline tracking and false reports."),
            (2, "SCENARIO 2: SINGLE BRIEF FAULT & RECOVERY", "One 1.5s fault followed by recovery and observation of cue retention awareness."),
            (3, "SCENARIO 3: CONTINUING FAULT EPISODE", "Fault begins and remains continuously abnormal across trial duration until scheduled recovery."),
            (4, "SCENARIO 4: TWO BRIEF FAULTS (RECURRENCE)", "Two distinct faults (FAULT_01 & FAULT_02) separated by controlled normal operating interval.")
        ]

        scen_y = sec3_y + 44
        for sid, title, desc in scen_btns:
            srect = pygame.Rect(col1_x + 18, scen_y, col_w - 36, 80)
            is_sel = (self.config.scenario_id == sid)
            
            bg_col = COLOR_SELECTED_BG if is_sel else (22, 30, 40)
            border_col = COLOR_SELECTED if is_sel else COLOR_PANEL_BORDER
            
            pygame.draw.rect(surface, bg_col, srect)
            pygame.draw.rect(surface, border_col, srect, 1)
            
            # Left accent indicator
            pygame.draw.rect(surface, COLOR_SELECTED if is_sel else (38, 50, 64), (srect.left, srect.top, 5, srect.height))
            
            t_s = theme.font_label_bold.render(title, True, COLOR_TEXT_WHITE if is_sel else COLOR_TEXT_MUTED)
            d_s = theme.font_caption.render(desc, True, COLOR_TEXT_MUTED if is_sel else COLOR_TEXT_DIM)
            surface.blit(t_s, (srect.x + 18, srect.y + 14))
            surface.blit(d_s, (srect.x + 18, srect.y + 40))
            
            self.click_rects[f"SCEN_{sid}"] = srect
            scen_y += 90

        # =========================================================================
        # COLUMN 2: TIMING PARAMETERS, PROTOCOL SETTINGS & TRIAL LAUNCH
        # =========================================================================
        
        # --- Section 4: Timing Parameters (Height: 250px) ---
        sec4_h = 250
        HMITheme.draw_panel(surface, (col2_x, start_y, col_w, sec4_h), "4. RIGOROUS TIMING PARAMETERS", "CONFIGURABLE EXPERIMENTAL SCHEDULES")

        # 4.1 Cue Retention Duration (0.0s, 1.5s, 3.0s, 6.0s)
        ty = start_y + 42
        r_head = theme.font_caption.render("CUE RETENTION DURATION AFTER RECOVERY (s):", True, COLOR_TEXT_WHITE if retention_enabled else COLOR_DISABLED_TEXT)
        r_sub = theme.font_caption_small.render("Timer initiates strictly upon fault recovery. 0.0s = immediate cue removal.", True, COLOR_TEXT_DIM)
        surface.blit(r_head, (col2_x + 20, ty))
        surface.blit(r_sub, (col2_x + 20, ty + 16))

        btn_w = 145
        for idx, rval in enumerate(AVAILABLE_RETENTION_DURATIONS):
            rx = col2_x + 20 + idx * (btn_w + 14)
            rbox = pygame.Rect(rx, ty + 36, btn_w, 36)
            is_sel = (self.config.retention_duration == rval)
            
            if retention_enabled:
                bg_col = COLOR_SELECTED_BG if is_sel else (22, 30, 40)
                border_col = COLOR_SELECTED if is_sel else COLOR_PANEL_BORDER
                txt_col = COLOR_TEXT_WHITE if is_sel else COLOR_TEXT_MUTED
            else:
                bg_col = COLOR_DISABLED_BG
                border_col = COLOR_DISABLED_BORDER
                txt_col = COLOR_DISABLED_TEXT
                
            pygame.draw.rect(surface, bg_col, rbox)
            pygame.draw.rect(surface, border_col, rbox, 1)
            
            txt = theme.font_mono_small.render(f"{rval:.1f} s", True, txt_col)
            surface.blit(txt, (rbox.centerx - txt.get_width() // 2, rbox.centery - txt.get_height() // 2))
            if retention_enabled:
                self.click_rects[f"RET_{rval}"] = rbox

        # 4.2 Normal Interval Before Recurrence (2.0s, 5.0s, 9.0s)
        ty += 96
        rec_head = theme.font_caption.render("NORMAL INTERVAL BEFORE RECURRENCE (s):", True, COLOR_TEXT_WHITE if recurrence_enabled else COLOR_DISABLED_TEXT)
        rec_sub = theme.font_caption_small.render("Duration between Fault 1 recovery and Fault 2 onset (Applicable to Scenario 4).", True, COLOR_TEXT_DIM)
        surface.blit(rec_head, (col2_x + 20, ty))
        surface.blit(rec_sub, (col2_x + 20, ty + 16))

        btn_w2 = 198
        for idx, ival in enumerate(AVAILABLE_RECURRENCE_INTERVALS):
            ix = col2_x + 20 + idx * (btn_w2 + 18)
            ibox = pygame.Rect(ix, ty + 36, btn_w2, 36)
            is_sel = (self.config.recurrence_interval == ival)
            
            if recurrence_enabled:
                bg_col = COLOR_SELECTED_BG if is_sel else (22, 30, 40)
                border_col = COLOR_SELECTED if is_sel else COLOR_PANEL_BORDER
                txt_col = COLOR_TEXT_WHITE if is_sel else COLOR_TEXT_MUTED
            else:
                bg_col = COLOR_DISABLED_BG
                border_col = COLOR_DISABLED_BORDER
                txt_col = COLOR_DISABLED_TEXT
                
            pygame.draw.rect(surface, bg_col, ibox)
            pygame.draw.rect(surface, border_col, ibox, 1)
            
            txt = theme.font_mono_small.render(f"{ival:.1f} s", True, txt_col)
            surface.blit(txt, (ibox.centerx - txt.get_width() // 2, ibox.centery - txt.get_height() // 2))
            if recurrence_enabled:
                self.click_rects[f"REC_{ival}"] = ibox

        # --- Section 5: Experimental Controls & Protocol Settings (Height: 250px) ---
        sec5_y = start_y + sec4_h + 14
        sec5_h = 250
        HMITheme.draw_panel(surface, (col2_x, sec5_y, col_w, sec5_h), "5. DUAL-TASK & EXPERIMENT PROTOCOL", "CALIBRATED EXPERIMENTAL CONTROLS")

        # Standard Experimental Control Parameters (Readout grid)
        ctrl_y = sec5_y + 44
        param_grid = [
            ("Fault Duration:", f"{self.config.fault_duration:.1f} s", "Nominal brief fault duration"),
            ("Response Deadline:", f"{self.config.response_deadline:.1f} s", "Detection response window"),
            ("Tracking Speed:", f"{self.config.tracking_difficulty}", "Harmonic target velocity"),
            ("Logging Frequency:", "30 Hz", "Monotonic CSV sampling rate")
        ]
        
        for idx, (label, val, note) in enumerate(param_grid):
            px = col2_x + 20 + (idx % 2) * 320
            py = ctrl_y + (idx // 2) * 54
            p_rect = pygame.Rect(px, py, 300, 44)
            pygame.draw.rect(surface, (20, 28, 38), p_rect)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, p_rect, 1)
            
            l_surf = theme.font_caption_small.render(label, True, COLOR_TEXT_DIM)
            v_surf = theme.font_mono_small.render(val, True, COLOR_TEXT_WHITE)
            n_surf = theme.font_caption_small.render(note, True, COLOR_TEXT_MUTED)
            surface.blit(l_surf, (px + 12, py + 6))
            surface.blit(v_surf, (px + 120, py + 5))
            surface.blit(n_surf, (px + 12, py + 24))

        # Mode Selection: Participant Formal vs Researcher Validation Mode
        mode_y = ctrl_y + 120
        mode_box = pygame.Rect(col2_x + 20, mode_y, col_w - 40, 56)
        is_res = self.config.is_researcher_mode
        pygame.draw.rect(surface, (38, 28, 48) if is_res else (20, 28, 38), mode_box)
        pygame.draw.rect(surface, (165, 110, 220) if is_res else COLOR_PANEL_BORDER, mode_box, 1)
        pygame.draw.rect(surface, (165, 110, 220) if is_res else (38, 50, 64), (mode_box.left, mode_box.top, 5, mode_box.height))
        
        m_title = "RESEARCHER VALIDATION MODE (WITH LIVE DIAGNOSTIC HUD)" if is_res else "STANDARD PARTICIPANT EXPERIMENTAL MODE"
        m_desc = "Displays true process state, cue state, and telemetry overlay" if is_res else "Clean participant environment without diagnostic distraction"
        m_txt = theme.font_label_bold.render(f"[{'X' if is_res else ' '}]  {m_title}", True, COLOR_TEXT_WHITE)
        m_sub = theme.font_caption.render(m_desc, True, (210, 175, 255) if is_res else COLOR_TEXT_DIM)
        surface.blit(m_txt, (mode_box.x + 18, mode_box.y + 10))
        surface.blit(m_sub, (mode_box.x + 18, mode_box.y + 30))
        self.click_rects["TOGGLE_RESEARCHER_MODE"] = mode_box

        # --- Section 6: Trial Launch Station (Height: 256px) ---
        sec6_y = sec5_y + sec5_h + 14
        sec6_h = 256
        HMITheme.draw_panel(surface, (col2_x, sec6_y, col_w, sec6_h), "6. TRIAL LAUNCH CONTROLS", "SESSION COMMENCEMENT")

        launch_y = sec6_y + 52
        btn_start = pygame.Rect(col2_x + 20, launch_y, 310, 64)
        btn_prac = pygame.Rect(col2_x + 350, launch_y, 310, 64)
        
        # Start Formal Trial (Prominent Industrial Green)
        pygame.draw.rect(surface, (20, 48, 35), btn_start)
        pygame.draw.rect(surface, COLOR_NORMAL, btn_start, 1)
        pygame.draw.rect(surface, COLOR_NORMAL, (btn_start.left, btn_start.top, 5, btn_start.height))
        start_t1 = theme.font_heading.render("START FORMAL TRIAL", True, COLOR_TEXT_WHITE)
        start_t2 = theme.font_caption_small.render("Logs all telemetry, events & responses to CSV", True, (160, 225, 190))
        surface.blit(start_t1, (btn_start.x + 20, btn_start.y + 14))
        surface.blit(start_t2, (btn_start.x + 20, btn_start.y + 36))
        self.click_rects["ACTION_START_TRIAL"] = btn_start

        # Run Practice Session (Neutral Slate)
        pygame.draw.rect(surface, (28, 38, 50), btn_prac)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER_LIGHT, btn_prac, 1)
        pygame.draw.rect(surface, COLOR_CLEARED, (btn_prac.left, btn_prac.top, 5, btn_prac.height))
        prac_t1 = theme.font_heading.render("RUN PRACTICE SESSION", True, COLOR_TEXT_WHITE)
        prac_t2 = theme.font_caption_small.render("Familiarisation trial (No research data logged)", True, COLOR_TEXT_MUTED)
        surface.blit(prac_t1, (btn_prac.x + 20, btn_prac.y + 14))
        surface.blit(prac_t2, (btn_prac.x + 20, btn_prac.y + 36))
        self.click_rects["ACTION_PRACTICE"] = btn_prac

        # Audit & Integrity Compliance Note
        note_box = pygame.Rect(col2_x + 20, launch_y + 82, col_w - 40, 52)
        pygame.draw.rect(surface, (18, 25, 34), note_box)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, note_box, 1)
        
        audit_note = "RESEARCH INTEGRITY GUARANTEE: All event timestamps, 30 Hz cursor tracking error, and participant"
        audit_sub = "Spacebar latencies are recorded with high-resolution monotonic time and exported to Excel-ready CSVs."
        an_surf = theme.font_mono_micro.render(audit_note, True, COLOR_TEXT_MUTED)
        as_surf = theme.font_mono_micro.render(audit_sub, True, COLOR_TEXT_DIM)
        surface.blit(an_surf, (note_box.x + 14, note_box.y + 11))
        surface.blit(as_surf, (note_box.x + 14, note_box.y + 28))

    def handle_click(self, pos: tuple) -> str:
        for action, rect in self.click_rects.items():
            if rect.collidepoint(pos):
                if action == "INPUT_PARTICIPANT":
                    self.active_text_input = "participant_id"
                elif action == "INPUT_TRIAL":
                    self.active_text_input = "trial_id"
                elif action.startswith("COND_"):
                    self.config.display_condition = action.split("_")[1]
                elif action.startswith("SCEN_"):
                    self.config.scenario_id = int(action.split("_")[1])
                elif action.startswith("RET_"):
                    self.config.retention_duration = float(action.split("_")[1])
                elif action.startswith("REC_"):
                    self.config.recurrence_interval = float(action.split("_")[1])
                elif action == "TOGGLE_RESEARCHER_MODE":
                    self.config.is_researcher_mode = not self.config.is_researcher_mode
                return action
        self.active_text_input = None
        return ""

    def handle_key(self, event: pygame.event.Event):
        """Handles typing into Participant ID or Trial ID text fields."""
        if not self.active_text_input:
            return
            
        if event.key == pygame.K_BACKSPACE:
            if self.active_text_input == "participant_id":
                self.config.participant_id = self.config.participant_id[:-1]
            elif self.active_text_input == "trial_id":
                self.config.trial_id = self.config.trial_id[:-1]
        elif event.key in [pygame.K_RETURN, pygame.K_ESCAPE]:
            self.active_text_input = None
        else:
            char = event.unicode
            if char and (char.isalnum() or char in "_-"):
                if self.active_text_input == "participant_id" and len(self.config.participant_id) < 16:
                    self.config.participant_id += char.upper()
                elif self.active_text_input == "trial_id" and len(self.config.trial_id) < 16:
                    self.config.trial_id += char.upper()
