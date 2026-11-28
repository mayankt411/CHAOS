"""
Display Condition Renderers:
Implements the 3 controlled experimental alarm representations:
- Condition A: Immediate Cue Removal
- Condition B: Retained Alarm Indicator (Active Red -> Cleared Amber)
- Condition C: Separate Current Status & Recent History

CRITICAL EXPERIMENTAL CONTROL:
Conditions B and C contain identical semantic fault information and styling.
Condition C has NO extra event counters or warnings.
Only information architecture / layout differs.
"""

import pygame
from config import (
    COLOR_NORMAL,
    COLOR_NORMAL_MUTED,
    COLOR_NORMAL_BORDER,
    COLOR_CLEARED,
    COLOR_CLEARED_MUTED,
    COLOR_CLEARED_BORDER,
    COLOR_FAULT,
    COLOR_FAULT_MUTED,
    COLOR_FAULT_BORDER,
    COLOR_PANEL_BG,
    COLOR_PANEL_SECONDARY,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_BORDER_LIGHT,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM
)
from interface.theme import HMITheme

class DisplayConditionRenderer:
    @staticmethod
    def draw_condition_display(surface: pygame.Surface,
                               rect: tuple,
                               condition: str,
                               cue_data: dict,
                               process_is_abnormal: bool):
        """Dispatches to the selected condition renderer."""
        if condition == "A":
            DisplayConditionRenderer._draw_condition_a(surface, rect, cue_data)
        elif condition == "B":
            DisplayConditionRenderer._draw_condition_b(surface, rect, cue_data)
        elif condition == "C":
            DisplayConditionRenderer._draw_condition_c(surface, rect, cue_data)

    @staticmethod
    def _draw_condition_a(surface: pygame.Surface, rect: tuple, cue_data: dict):
        """
        CONDITION A: IMMEDIATE CUE REMOVAL
        Shows alarm ONLY while the process is abnormal.
        Disappears immediately upon recovery. No retained history.
        """
        x, y, w, h = rect
        theme = HMITheme.get()
        
        # Panel Frame
        HMITheme.draw_panel(surface, rect, "ALARM STATUS", "CONDITION A — IMMEDIATE CUE REMOVAL")
        
        content_y = y + 42
        is_active = cue_data.get("is_active", False)
        box_rect = pygame.Rect(x + 18, content_y, w - 36, h - 56)
        
        if is_active:
            # Active Fault Indicator Box
            pygame.draw.rect(surface, COLOR_FAULT_MUTED, box_rect)
            pygame.draw.rect(surface, COLOR_FAULT_BORDER, box_rect, 1)
            
            # Left accent bar
            pygame.draw.rect(surface, COLOR_FAULT, (box_rect.left, box_rect.top, 5, box_rect.height))
            
            # Semantic Beacon (Red)
            pygame.draw.circle(surface, COLOR_FAULT, (box_rect.left + 26, box_rect.centery), 7)
            pygame.draw.circle(surface, (255, 140, 140), (box_rect.left + 26, box_rect.centery), 3)
            
            txt_surf = theme.font_label_bold.render("ACTIVE FAULT DETECTED", True, COLOR_TEXT_WHITE)
            sub_surf = theme.font_caption.render("Process pressure outside normal operating specifications", True, (235, 175, 175))
            
            surface.blit(txt_surf, (box_rect.left + 46, box_rect.centery - 16))
            surface.blit(sub_surf, (box_rect.left + 46, box_rect.centery + 3))
        else:
            # Normal State Box
            pygame.draw.rect(surface, (20, 27, 35), box_rect)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, box_rect, 1)
            
            # Left accent bar (Dark subtle)
            pygame.draw.rect(surface, (36, 48, 60), (box_rect.left, box_rect.top, 5, box_rect.height))
            
            # Semantic Beacon (Restrained normal)
            pygame.draw.circle(surface, (36, 75, 58), (box_rect.left + 26, box_rect.centery), 6)
            
            txt_surf = theme.font_label.render("PROCESS NORMAL", True, COLOR_TEXT_MUTED)
            sub_surf = theme.font_caption.render("No active process alarms", True, COLOR_TEXT_DIM)
            surface.blit(txt_surf, (box_rect.left + 46, box_rect.centery - 15))
            surface.blit(sub_surf, (box_rect.left + 46, box_rect.centery + 3))

    @staticmethod
    def _draw_condition_b(surface: pygame.Surface, rect: tuple, cue_data: dict):
        """
        CONDITION B: RETAINED ALARM INDICATOR
        Single indicator retains appearance after recovery:
        - Active Red during fault
        - Amber Cleared after recovery until retention timer expires
        """
        x, y, w, h = rect
        theme = HMITheme.get()
        
        HMITheme.draw_panel(surface, rect, "ALARM STATUS", "CONDITION B — RETAINED ALARM INDICATOR")
        
        content_y = y + 42
        is_active = cue_data.get("is_active", False)
        is_cleared = cue_data.get("is_cleared", False)
        box_rect = pygame.Rect(x + 18, content_y, w - 36, h - 56)
        
        if is_active:
            # Active Fault Indicator Box (Red)
            pygame.draw.rect(surface, COLOR_FAULT_MUTED, box_rect)
            pygame.draw.rect(surface, COLOR_FAULT_BORDER, box_rect, 1)
            pygame.draw.rect(surface, COLOR_FAULT, (box_rect.left, box_rect.top, 5, box_rect.height))
            
            pygame.draw.circle(surface, COLOR_FAULT, (box_rect.left + 26, box_rect.centery), 7)
            pygame.draw.circle(surface, (255, 140, 140), (box_rect.left + 26, box_rect.centery), 3)
            
            txt_surf = theme.font_label_bold.render("ACTIVE FAULT DETECTED", True, COLOR_TEXT_WHITE)
            sub_surf = theme.font_caption.render("Process pressure outside normal operating specifications", True, (235, 175, 175))
            
            surface.blit(txt_surf, (box_rect.left + 46, box_rect.centery - 16))
            surface.blit(sub_surf, (box_rect.left + 46, box_rect.centery + 3))

        elif is_cleared:
            # Cleared / Retained Indicator Box (Restrained Amber)
            # Distinct visual treatment: clearly signals process is recovered but event is retained
            pygame.draw.rect(surface, COLOR_CLEARED_MUTED, box_rect)
            pygame.draw.rect(surface, COLOR_CLEARED_BORDER, box_rect, 1)
            pygame.draw.rect(surface, COLOR_CLEARED, (box_rect.left, box_rect.top, 5, box_rect.height))
            
            pygame.draw.circle(surface, COLOR_CLEARED, (box_rect.left + 26, box_rect.centery), 7)
            pygame.draw.circle(surface, (255, 220, 140), (box_rect.left + 26, box_rect.centery), 3)
            
            txt_surf = theme.font_label_bold.render("CLEARED / RECOVERED FAULT", True, COLOR_TEXT_WHITE)
            sub_surf = theme.font_caption.render("Process returned to normal limits — retention active", True, (235, 205, 150))
            
            surface.blit(txt_surf, (box_rect.left + 46, box_rect.centery - 16))
            surface.blit(sub_surf, (box_rect.left + 46, box_rect.centery + 3))
        else:
            # Normal State Box
            pygame.draw.rect(surface, (20, 27, 35), box_rect)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, box_rect, 1)
            pygame.draw.rect(surface, (36, 48, 60), (box_rect.left, box_rect.top, 5, box_rect.height))
            
            pygame.draw.circle(surface, (36, 75, 58), (box_rect.left + 26, box_rect.centery), 6)
            
            txt_surf = theme.font_label.render("PROCESS NORMAL", True, COLOR_TEXT_MUTED)
            sub_surf = theme.font_caption.render("No active or retained process alarms", True, COLOR_TEXT_DIM)
            surface.blit(txt_surf, (box_rect.left + 46, box_rect.centery - 15))
            surface.blit(sub_surf, (box_rect.left + 46, box_rect.centery + 3))

    @staticmethod
    def _draw_condition_c(surface: pygame.Surface, rect: tuple, cue_data: dict):
        """
        CONDITION C: SEPARATE CURRENT STATUS AND RECENT HISTORY
        Separates into:
        1. Dedicated Current State indicator (NORMAL / ABNORMAL)
        2. Dedicated Recent History indicator (CLEARED / RECOVERED)
        Strictly matched to Condition B in semantic information content.
        """
        x, y, w, h = rect
        theme = HMITheme.get()
        
        HMITheme.draw_panel(surface, rect, "ALARM STATUS", "CONDITION C — SEPARATE STATUS & RECENT HISTORY")
        
        content_y = y + 40
        is_active = cue_data.get("is_active", False)
        history_status = cue_data.get("history_status")
        
        row_h = (h - 52) // 2
        box_w = w - 36
        
        # 1. Section: Current Process State (Top Half)
        stat_box = pygame.Rect(x + 18, content_y, box_w, row_h - 4)
        if is_active:
            pygame.draw.rect(surface, COLOR_FAULT_MUTED, stat_box)
            pygame.draw.rect(surface, COLOR_FAULT_BORDER, stat_box, 1)
            pygame.draw.rect(surface, COLOR_FAULT, (stat_box.left, stat_box.top, 5, stat_box.height))
            
            pygame.draw.circle(surface, COLOR_FAULT, (stat_box.left + 22, stat_box.centery), 6)
            s_head = theme.font_caption_small.render("CURRENT PROCESS STATE:", True, (235, 175, 175))
            s_txt = theme.font_label_bold.render("ABNORMAL — ACTIVE FAULT", True, COLOR_TEXT_WHITE)
        else:
            pygame.draw.rect(surface, (20, 27, 35), stat_box)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, stat_box, 1)
            pygame.draw.rect(surface, COLOR_NORMAL_BORDER, (stat_box.left, stat_box.top, 5, stat_box.height))
            
            pygame.draw.circle(surface, COLOR_NORMAL, (stat_box.left + 22, stat_box.centery), 6)
            s_head = theme.font_caption_small.render("CURRENT PROCESS STATE:", True, COLOR_TEXT_DIM)
            s_txt = theme.font_label_bold.render("NORMAL", True, COLOR_NORMAL)
            
        surface.blit(s_head, (stat_box.left + 38, stat_box.centery - 16))
        surface.blit(s_txt, (stat_box.left + 38, stat_box.centery - 1))

        # 2. Section: Recent Event History (Bottom Half)
        hist_box = pygame.Rect(x + 18, content_y + row_h + 2, box_w, row_h - 4)
        if history_status == "CLEARED":
            pygame.draw.rect(surface, COLOR_CLEARED_MUTED, hist_box)
            pygame.draw.rect(surface, COLOR_CLEARED_BORDER, hist_box, 1)
            pygame.draw.rect(surface, COLOR_CLEARED, (hist_box.left, hist_box.top, 5, hist_box.height))
            
            pygame.draw.circle(surface, COLOR_CLEARED, (hist_box.left + 22, hist_box.centery), 6)
            h_head = theme.font_caption_small.render("RECENT EVENT HISTORY:", True, (235, 205, 150))
            h_txt = theme.font_label_bold.render("CLEARED / RECOVERED FAULT", True, COLOR_TEXT_WHITE)
        elif is_active:
            pygame.draw.rect(surface, (26, 34, 44), hist_box)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, hist_box, 1)
            pygame.draw.rect(surface, COLOR_FAULT, (hist_box.left, hist_box.top, 5, hist_box.height))
            
            pygame.draw.circle(surface, COLOR_FAULT, (hist_box.left + 22, hist_box.centery), 6)
            h_head = theme.font_caption_small.render("RECENT EVENT HISTORY:", True, COLOR_TEXT_DIM)
            h_txt = theme.font_label_bold.render("FAULT ONGOING", True, COLOR_TEXT_WHITE)
        else:
            pygame.draw.rect(surface, (18, 24, 32), hist_box)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, hist_box, 1)
            pygame.draw.rect(surface, (36, 48, 60), (hist_box.left, hist_box.top, 5, hist_box.height))
            
            pygame.draw.circle(surface, (50, 62, 76), (hist_box.left + 22, hist_box.centery), 5)
            h_head = theme.font_caption_small.render("RECENT EVENT HISTORY:", True, COLOR_TEXT_DIM)
            h_txt = theme.font_label.render("NONE RECORDED", True, COLOR_TEXT_MUTED)
            
        surface.blit(h_head, (hist_box.left + 38, hist_box.centery - 16))
        surface.blit(h_txt, (hist_box.left + 38, hist_box.centery - 1))
