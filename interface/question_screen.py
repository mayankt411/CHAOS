"""
Comprehension Question Screen Component.
Completely hides the process monitoring interface during pause points.
Presents the two mandatory experimental questions:
1. "Was the process normal or abnormal immediately before the pause?"
2. "How many separate fault episodes occurred: zero, one or two?"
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
    COLOR_SELECTED,
    COLOR_NORMAL,
    COLOR_FAULT,
    COLOR_CLEARED
)
from interface.theme import HMITheme

class QuestionScreen:
    def __init__(self, screen_w: int, screen_h: int):
        self.w = screen_w
        self.h = screen_h
        
        # Current active question stage: 1 for Q1, 2 for Q2, 3 for Done
        self.current_stage = 1
        self.q1_answer = None
        self.q2_answer = None
        
        # Button rectangles for mouse interaction
        self.buttons = {}

    def reset(self):
        self.current_stage = 1
        self.q1_answer = None
        self.q2_answer = None
        self.buttons.clear()

    def draw(self, surface: pygame.Surface):
        theme = HMITheme.get()
        
        # 1. Obscure entire display with uniform industrial dark backdrop
        surface.fill(COLOR_BG_DARK)
        
        # Center dialog chassis (balanced thesis-level proportions)
        diag_w, diag_h = 820, 500
        dx = (self.w - diag_w) // 2
        dy = (self.h - diag_h) // 2
        
        # Chassis & header
        HMITheme.draw_panel(surface, (dx, dy, diag_w, diag_h),
                            "EXPERIMENTAL COMPREHENSION CHECK",
                            "PROCESS MONITORING TEMPORARILY SUSPENDED",
                            header_h=38)

        self.buttons.clear()

        # Step Progress Indicator Bar (Header Sub-bar)
        prog_y = dy + 38
        pygame.draw.rect(surface, (20, 27, 36), (dx, prog_y, diag_w, 36))
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (dx, prog_y + 36), (dx + diag_w, prog_y + 36), 1)
        
        # Step chips
        step1_active = (self.current_stage == 1)
        step2_active = (self.current_stage == 2)
        
        s1_col = COLOR_SELECTED if step1_active else COLOR_TEXT_MUTED
        s2_col = COLOR_SELECTED if step2_active else COLOR_TEXT_DIM
        
        step1_txt = "STAGE 1 OF 2: PROCESS STATE VERIFICATION"
        step2_txt = "STAGE 2 OF 2: FAULT EPISODE ENUMERATION"
        
        # Stage 1 tab
        pygame.draw.rect(surface, (32, 44, 58) if step1_active else (22, 30, 40), (dx + 16, prog_y + 6, 380, 24))
        pygame.draw.rect(surface, COLOR_SELECTED if step1_active else COLOR_PANEL_BORDER, (dx + 16, prog_y + 6, 380, 24), 1)
        s1_surf = theme.font_mono_micro.render(step1_txt, True, s1_col)
        surface.blit(s1_surf, (dx + 26, prog_y + 11))
        
        # Stage 2 tab
        pygame.draw.rect(surface, (32, 44, 58) if step2_active else (22, 30, 40), (dx + 420, prog_y + 6, 380, 24))
        pygame.draw.rect(surface, COLOR_SELECTED if step2_active else COLOR_PANEL_BORDER, (dx + 420, prog_y + 6, 380, 24), 1)
        s2_surf = theme.font_mono_micro.render(step2_txt, True, s2_col)
        surface.blit(s2_surf, (dx + 430, prog_y + 11))

        # Instructions Banner
        instr_y = prog_y + 54
        i_box = pygame.Rect(dx + 30, instr_y, diag_w - 60, 40)
        pygame.draw.rect(surface, (20, 28, 38), i_box)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, i_box, 1)
        
        instr = "INSTRUCTION: Report the process condition immediately prior to display suspension."
        i_surf = theme.font_caption.render(instr, True, COLOR_TEXT_MUTED)
        surface.blit(i_surf, (i_box.x + 16, i_box.y + 12))

        # Main Question Card Box
        q_box_y = instr_y + 56
        q_box = pygame.Rect(dx + 30, q_box_y, diag_w - 60, 220)
        pygame.draw.rect(surface, COLOR_PANEL_SECONDARY, q_box)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, q_box, 1)

        if self.current_stage == 1:
            # ---------------- QUESTION 1 ----------------
            q1_title = "QUESTION 01:"
            q1_text = "Was the process normal or abnormal immediately before the pause?"
            
            t_surf = theme.font_mono_small.render(q1_title, True, COLOR_SELECTED)
            q_surf = theme.font_heading.render(q1_text, True, COLOR_TEXT_WHITE)
            surface.blit(t_surf, (q_box.x + 24, q_box.y + 20))
            surface.blit(q_surf, (q_box.x + 24, q_box.y + 44))

            # Neutral Professional Answer Buttons (Strict scientific neutrality — no correct answer cueing)
            btn_w, btn_h = 340, 68
            btn_y = q_box.y + 110
            
            # Option 1: NORMAL
            btn_normal = pygame.Rect(q_box.x + 24, btn_y, btn_w, btn_h)
            pygame.draw.rect(surface, (26, 36, 48), btn_normal)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER_LIGHT, btn_normal, 1)
            
            # Key pill
            pygame.draw.rect(surface, (18, 25, 33), (btn_normal.x + 16, btn_normal.centery - 14, 34, 28))
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, (btn_normal.x + 16, btn_normal.centery - 14, 34, 28), 1)
            k1_surf = theme.font_mono_medium.render("1", True, COLOR_SELECTED)
            surface.blit(k1_surf, (btn_normal.x + 26, btn_normal.centery - 11))
            
            btn_txt1 = theme.font_heading.render("NORMAL", True, COLOR_TEXT_WHITE)
            btn_sub1 = theme.font_caption_small.render("Process was operating within nominal range", True, COLOR_TEXT_MUTED)
            surface.blit(btn_txt1, (btn_normal.x + 64, btn_normal.centery - 18))
            surface.blit(btn_sub1, (btn_normal.x + 64, btn_normal.centery + 3))
            self.buttons["NORMAL"] = btn_normal

            # Option 2: ABNORMAL
            btn_abnormal = pygame.Rect(q_box.right - btn_w - 24, btn_y, btn_w, btn_h)
            pygame.draw.rect(surface, (26, 36, 48), btn_abnormal)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER_LIGHT, btn_abnormal, 1)
            
            # Key pill
            pygame.draw.rect(surface, (18, 25, 33), (btn_abnormal.x + 16, btn_abnormal.centery - 14, 34, 28))
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, (btn_abnormal.x + 16, btn_abnormal.centery - 14, 34, 28), 1)
            k2_surf = theme.font_mono_medium.render("2", True, COLOR_SELECTED)
            surface.blit(k2_surf, (btn_abnormal.x + 26, btn_abnormal.centery - 11))
            
            btn_txt2 = theme.font_heading.render("ABNORMAL", True, COLOR_TEXT_WHITE)
            btn_sub2 = theme.font_caption_small.render("Process was exceeding normal operating bounds", True, COLOR_TEXT_MUTED)
            surface.blit(btn_txt2, (btn_abnormal.x + 64, btn_abnormal.centery - 18))
            surface.blit(btn_sub2, (btn_abnormal.x + 64, btn_abnormal.centery + 3))
            self.buttons["ABNORMAL"] = btn_abnormal

        elif self.current_stage == 2:
            # ---------------- QUESTION 2 ----------------
            q2_title = "QUESTION 02:"
            q2_text = "How many separate fault episodes occurred: zero, one or two?"
            
            t_surf = theme.font_mono_small.render(q2_title, True, COLOR_SELECTED)
            q_surf = theme.font_heading.render(q2_text, True, COLOR_TEXT_WHITE)
            surface.blit(t_surf, (q_box.x + 24, q_box.y + 20))
            surface.blit(q_surf, (q_box.x + 24, q_box.y + 44))

            # Options: ZERO, ONE, TWO (Balanced 3-column layout)
            btn_w, btn_h = 226, 68
            btn_y = q_box.y + 110
            
            options = [
                ("0", "ZERO", "No faults occurred", q_box.x + 24),
                ("1", "ONE", "Single fault episode", q_box.x + 24 + btn_w + 18),
                ("2", "TWO", "Two distinct episodes", q_box.x + 24 + (btn_w + 18) * 2)
            ]
            
            for key, label, sub, bx in options:
                btn_rect = pygame.Rect(bx, btn_y, btn_w, btn_h)
                pygame.draw.rect(surface, (26, 36, 48), btn_rect)
                pygame.draw.rect(surface, COLOR_PANEL_BORDER_LIGHT, btn_rect, 1)
                
                # Key pill
                pygame.draw.rect(surface, (18, 25, 33), (btn_rect.x + 14, btn_rect.centery - 14, 30, 28))
                pygame.draw.rect(surface, COLOR_PANEL_BORDER, (btn_rect.x + 14, btn_rect.centery - 14, 30, 28), 1)
                k_surf = theme.font_mono_medium.render(key, True, COLOR_SELECTED)
                surface.blit(k_surf, (btn_rect.x + 22, btn_rect.centery - 11))
                
                txt = theme.font_heading.render(label, True, COLOR_TEXT_WHITE)
                stxt = theme.font_caption_small.render(sub, True, COLOR_TEXT_MUTED)
                surface.blit(txt, (btn_rect.x + 54, btn_rect.centery - 18))
                surface.blit(stxt, (btn_rect.x + 54, btn_rect.centery + 3))
                self.buttons[key] = btn_rect

        # Footer Navigation Guidance
        foot_y = dy + diag_h - 44
        g_text = "Press corresponding numeric key on keyboard [ 0 / 1 / 2 ], or click option with mouse."
        g_surf = theme.font_mono_micro.render(g_text, True, COLOR_TEXT_MUTED)
        surface.blit(g_surf, (dx + diag_w // 2 - g_surf.get_width() // 2, foot_y))

    def handle_click(self, pos: tuple) -> str:
        """Returns option key if clicked, or empty string."""
        for opt_key, rect in self.buttons.items():
            if rect.collidepoint(pos):
                return opt_key
        return ""
