"""
Cursor-Tracking Interface Component.
Draws the dedicated continuous pursuit area, subtle alignment grid, moving target,
and instantaneous tracking feedback with researcher mode discrimination.
"""

import pygame
from config import (
    COLOR_TRACKING_BG,
    COLOR_TRACKING_GRID,
    COLOR_TARGET,
    COLOR_CURSOR_CROSS,
    COLOR_PANEL_BORDER,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM
)
from interface.theme import HMITheme

class TrackingAreaComponent:
    def __init__(self, rect: tuple):
        self.x, self.y, self.w, self.h = rect

    def draw(self,
             surface: pygame.Surface,
             target_x: float,
             target_y: float,
             mouse_x: float,
             mouse_y: float,
             error_px: float,
             show_error_metrics: bool = False):
        """
        Draws manual pursuit tracking task.
        In formal participant trials (show_error_metrics=False), tracking error is kept
        available to logging but hidden from participant view to avoid bias/distraction.
        """
        theme = HMITheme.get()
        
        # Outer Panel Chassis
        HMITheme.draw_panel(surface, (self.x, self.y, self.w, self.h),
                            "MANUAL PURSUIT TRACKING TASK",
                            "MAINTAIN CROSSHAIR ON MOVING TARGET")

        # Inner Active Tracking Arena (maximizes usable pursuit bounds)
        arena_margin = 14
        arena_top_offset = 36
        arena_bottom_offset = 24
        arena_rect = pygame.Rect(
            self.x + arena_margin,
            self.y + arena_top_offset,
            self.w - arena_margin * 2,
            self.h - arena_top_offset - arena_bottom_offset
        )
        
        # Arena background
        pygame.draw.rect(surface, COLOR_TRACKING_BG, arena_rect)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, arena_rect, 1)

        # Subtle Cartesian Grid (50px spacing)
        grid_step = 50
        for gx in range(arena_rect.left + grid_step, arena_rect.right, grid_step):
            pygame.draw.line(surface, COLOR_TRACKING_GRID, (gx, arena_rect.top), (gx, arena_rect.bottom), 1)
        for gy in range(arena_rect.top + grid_step, arena_rect.bottom, grid_step):
            pygame.draw.line(surface, COLOR_TRACKING_GRID, (arena_rect.left, gy), (arena_rect.right, gy), 1)

        # Center Datum Crosshair
        cx = arena_rect.centerx
        cy = arena_rect.centery
        pygame.draw.line(surface, (42, 54, 68), (cx - 18, cy), (cx + 18, cy), 1)
        pygame.draw.line(surface, (42, 54, 68), (cx, cy - 18), (cx, cy + 18), 1)

        # Target Circle: High-visibility crisp cyan target with distinct concentric geometry
        tx, ty = int(target_x), int(target_y)
        # Outer halo
        pygame.draw.circle(surface, (25, 65, 100), (tx, ty), 16)
        # Ring
        pygame.draw.circle(surface, COLOR_TARGET, (tx, ty), 12, 2)
        # Center pip
        pygame.draw.circle(surface, (230, 245, 255), (tx, ty), 3)

        # Participant Mouse Reticle: Distinct white crosshair reticle (never confused with target)
        mx, my = int(mouse_x), int(mouse_y)
        if arena_rect.collidepoint(mx, my):
            # Reticle Crosshair with central gap
            gap = 4
            arm_len = 10
            # Left & Right arms
            pygame.draw.line(surface, COLOR_CURSOR_CROSS, (mx - arm_len, my), (mx - gap, my), 1)
            pygame.draw.line(surface, COLOR_CURSOR_CROSS, (mx + gap, my), (mx + arm_len, my), 1)
            # Top & Bottom arms
            pygame.draw.line(surface, COLOR_CURSOR_CROSS, (mx, my - arm_len), (mx, my - gap), 1)
            pygame.draw.line(surface, COLOR_CURSOR_CROSS, (mx, my + gap), (mx, my + arm_len), 1)
            # Subtle reticle circle
            pygame.draw.circle(surface, (180, 205, 225), (mx, my), 8, 1)

        # Footer Status Bar
        status_y = self.y + self.h - 22
        if show_error_metrics:
            # Displayed in Researcher Validation Mode
            err_str = f"DIAGNOSTIC ERROR: {error_px:05.1f} px   TGT: ({tx:04d}, {ty:04d})  MOUSE: ({mx:04d}, {my:04d})"
            err_surf = theme.font_mono_micro.render(err_str, True, COLOR_TEXT_MUTED)
            surface.blit(err_surf, (self.x + 18, status_y))
        else:
            # Participant Mode: Subtle task instruction reminder
            task_info = "DUAL-TASK TRACKING ACTIVE // MAINTAIN STEADY PURSUIT"
            t_surf = theme.font_mono_micro.render(task_info, True, COLOR_TEXT_DIM)
            surface.blit(t_surf, (self.x + 18, status_y))
