"""
Status Components and Diagnostic Overlays.
Renders trial header, execution status, and optional researcher diagnostic overlay.
"""

import pygame
from config import (
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_HEADER,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM,
    COLOR_NORMAL,
    COLOR_FAULT,
    COLOR_CLEARED,
    COLOR_SELECTED
)
from interface.theme import HMITheme

class StatusComponents:
    @staticmethod
    def draw_top_bar(surface: pygame.Surface,
                     screen_w: int,
                     participant_id: str,
                     trial_id: str,
                     condition: str,
                     scenario_id: int,
                     elapsed_time: float,
                     is_practice: bool = False,
                     is_researcher_mode: bool = False):
        """
        Draws top experimental workstation banner with clear visual hierarchy,
        restrained branding, metadata pill tags, and precision elapsed timer.
        """
        bar_h = 46
        # Top banner background
        pygame.draw.rect(surface, (14, 19, 26), (0, 0, screen_w, bar_h))
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (0, bar_h), (screen_w, bar_h), 1)

        theme = HMITheme.get()
        
        # 1. Project Title & Lab Subtitle
        # Technical amber brand accent mark
        pygame.draw.rect(surface, COLOR_SELECTED, (16, 14, 4, 18))
        
        t_surf = theme.font_heading.render("FAULT AWARENESS SIMULATION", True, COLOR_TEXT_WHITE)
        surface.blit(t_surf, (26, 13))
        
        sub_str = "// HUMAN FACTORS EXPERIMENTAL ENVIRONMENT"
        s_surf = theme.font_caption.render(sub_str, True, COLOR_TEXT_DIM)
        surface.blit(s_surf, (26 + t_surf.get_width() + 12, 16))

        # 2. Trial Status Badge (Practice vs Formal vs Researcher Mode)
        curr_badge_x = 26 + t_surf.get_width() + 12 + s_surf.get_width() + 20
        if is_practice:
            badge_rect = pygame.Rect(curr_badge_x, 10, 150, 24)
            pygame.draw.rect(surface, (45, 38, 22), badge_rect)
            pygame.draw.rect(surface, COLOR_CLEARED, badge_rect, 1)
            b_txt = theme.font_mono_micro.render("PRACTICE SESSION", True, COLOR_CLEARED)
            surface.blit(b_txt, (badge_rect.centerx - b_txt.get_width() // 2, badge_rect.centery - b_txt.get_height() // 2))
        elif is_researcher_mode:
            badge_rect = pygame.Rect(curr_badge_x, 10, 160, 24)
            pygame.draw.rect(surface, (38, 28, 48), badge_rect)
            pygame.draw.rect(surface, (165, 110, 220), badge_rect, 1)
            b_txt = theme.font_mono_micro.render("RESEARCHER MODE", True, (210, 175, 255))
            surface.blit(b_txt, (badge_rect.centerx - b_txt.get_width() // 2, badge_rect.centery - b_txt.get_height() // 2))
        else:
            badge_rect = pygame.Rect(curr_badge_x, 10, 120, 24)
            pygame.draw.rect(surface, (20, 36, 28), badge_rect)
            pygame.draw.rect(surface, COLOR_NORMAL, badge_rect, 1)
            b_txt = theme.font_mono_micro.render("FORMAL TRIAL", True, COLOR_NORMAL)
            surface.blit(b_txt, (badge_rect.centerx - b_txt.get_width() // 2, badge_rect.centery - b_txt.get_height() // 2))

        # 3. Right-aligned Metadata Chips & Clock
        mins = int(elapsed_time // 60)
        secs = elapsed_time % 60
        time_str = f"T+{mins:02d}:{secs:05.2f}s"
        
        # Metadata labels
        p_str = f"PARTICIPANT: {participant_id}"
        t_str = f"TRIAL: {trial_id}"
        c_str = f"COND: {condition}"
        sc_str = f"SCENARIO: 0{scenario_id}"
        
        chips = [p_str, t_str, c_str, sc_str]
        right_x = screen_w - 20
        
        # Render clock first on the far right
        tm_surf = theme.font_mono_medium.render(time_str, True, COLOR_SELECTED)
        right_x -= tm_surf.get_width()
        surface.blit(tm_surf, (right_x, 11))
        
        # Small vertical separator line
        right_x -= 16
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (right_x, 12), (right_x, 34), 1)
        right_x -= 16
        
        # Render chips in reverse order
        for chip in reversed(chips):
            c_surf = theme.font_mono_small.render(chip, True, COLOR_TEXT_MUTED)
            right_x -= c_surf.get_width()
            surface.blit(c_surf, (right_x, 14))
            right_x -= 18

    @staticmethod
    def draw_researcher_overlay(surface: pygame.Surface,
                                rect: tuple,
                                actual_process_state: str,
                                cue_state: str,
                                active_event_id: str,
                                retention_timer: float,
                                time_to_next: float,
                                tracking_rate: float):
        """
        Draws researcher diagnostic overlay in researcher validation mode.
        Strictly hidden during normal participant trials.
        """
        x, y, w, h = rect
        theme = HMITheme.get()
        
        # Semi-transparent dark chassis
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        s.fill((14, 20, 28, 240))
        surface.blit(s, (x, y))
        pygame.draw.rect(surface, (54, 72, 95), (x, y, w, h), 1)

        # Header bar
        pygame.draw.rect(surface, (22, 32, 45), (x, y, w, 28))
        pygame.draw.line(surface, (54, 72, 95), (x, y + 28), (x + w, y + 28), 1)
        
        h_surf = theme.font_caption.render("RESEARCHER DIAGNOSTIC HUD  [TOGGLE: 'D']", True, COLOR_SELECTED)
        surface.blit(h_surf, (x + 12, y + 7))

        diag_items = [
            ("True Process State:", actual_process_state, COLOR_FAULT if actual_process_state == "ABNORMAL" else COLOR_NORMAL),
            ("Visual Cue State:", cue_state, COLOR_FAULT if cue_state == "ACTIVE" else (COLOR_CLEARED if cue_state == "CLEARED" else COLOR_TEXT_MUTED)),
            ("Active Event ID:", active_event_id or "NONE", COLOR_TEXT_WHITE),
            ("Cue Retention Timer:", f"{retention_timer:04.2f} s", COLOR_CLEARED if retention_timer > 0 else COLOR_TEXT_DIM),
            ("Next Scheduled Event:", f"{time_to_next:04.2f} s", COLOR_TEXT_WHITE),
            ("Loop Frequency:", f"{tracking_rate:04.1f} Hz", COLOR_NORMAL)
        ]

        curr_y = y + 36
        for label, val, color in diag_items:
            l_surf = theme.font_caption.render(label, True, COLOR_TEXT_MUTED)
            v_surf = theme.font_mono_small.render(val, True, color)
            surface.blit(l_surf, (x + 14, curr_y))
            surface.blit(v_surf, (x + 165, curr_y - 1))
            curr_y += 22
