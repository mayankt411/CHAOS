"""
HMI Theme & Typography Management for Pygame.
Provides standardized fonts, geometric styles, and panel rendering utilities
adhering to thesis-level industrial instrumentation aesthetics.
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
    COLOR_SELECTED
)

class HMITheme:
    _instance = None

    def __init__(self):
        pygame.font.init()
        # High quality sans and monospaced font fallbacks
        sans_fonts = ["Segoe UI", "Arial", "Liberation Sans", "DejaVu Sans", "Helvetica"]
        mono_fonts = ["Consolas", "Liberation Mono", "Courier New", "Lucida Console"]
        
        self.font_sans_match = pygame.font.match_font(",".join(sans_fonts))
        self.font_mono_match = pygame.font.match_font(",".join(mono_fonts))

        # Typography Scale (Strict hierarchy)
        self.font_title = pygame.font.Font(self.font_sans_match, 20)
        self.font_subtitle = pygame.font.Font(self.font_sans_match, 13)
        self.font_heading = pygame.font.Font(self.font_sans_match, 15)
        self.font_label = pygame.font.Font(self.font_sans_match, 13)
        self.font_label_bold = pygame.font.Font(self.font_sans_match, 13)
        self.font_label_bold.set_bold(True)
        self.font_caption = pygame.font.Font(self.font_sans_match, 12)
        self.font_caption_small = pygame.font.Font(self.font_sans_match, 10)
        
        # Tabular/Monospaced for readings, times, IDs, telemetry
        self.font_mono_xlarge = pygame.font.Font(self.font_mono_match, 42)
        self.font_mono_large = pygame.font.Font(self.font_mono_match, 32)
        self.font_mono_medium = pygame.font.Font(self.font_mono_match, 19)
        self.font_mono_small = pygame.font.Font(self.font_mono_match, 13)
        self.font_mono_micro = pygame.font.Font(self.font_mono_match, 11)

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = HMITheme()
        return cls._instance

    @staticmethod
    def draw_panel(surface: pygame.Surface, rect: tuple, title: str = "", subtitle: str = "", header_h: int = 32):
        """
        Draws a restrained industrial instrument chassis panel with header bar,
        crisp dual-tone borders, and precise alignment.
        """
        x, y, w, h = rect
        # Panel body background
        pygame.draw.rect(surface, COLOR_PANEL_BG, (x, y, w, h))
        # Subtle outer perimeter border
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, (x, y, w, h), 1)
        
        # Optional Header Bar
        if title:
            # Header background
            pygame.draw.rect(surface, COLOR_PANEL_HEADER, (x, y, w, header_h))
            # Header bottom border line
            pygame.draw.line(surface, COLOR_PANEL_BORDER, (x, y + header_h), (x + w, y + header_h), 1)
            
            theme = HMITheme.get()
            # Technical accent tick mark (3x14 vertical bar in header)
            pygame.draw.rect(surface, COLOR_SELECTED, (x + 12, y + (header_h - 14) // 2, 3, 14))
            
            t_surf = theme.font_heading.render(title, True, COLOR_TEXT_WHITE)
            surface.blit(t_surf, (x + 22, y + (header_h - t_surf.get_height()) // 2))
            
            if subtitle:
                sep_surf = theme.font_caption.render("//", True, COLOR_TEXT_DIM)
                surface.blit(sep_surf, (x + 26 + t_surf.get_width(), y + (header_h - sep_surf.get_height()) // 2))
                
                s_surf = theme.font_caption.render(subtitle, True, COLOR_TEXT_MUTED)
                surface.blit(s_surf, (x + 44 + t_surf.get_width(), y + (header_h - s_surf.get_height()) // 2))
