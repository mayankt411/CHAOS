"""
Circular Process Pressure Gauge Component.
Engineered industrial HMI dial with calibrated scale ticks, clear safe/fault zones,
high-precision needle, and prominent digital tabular readout.
"""

import math
import pygame
from config import (
    COLOR_GAUGE_DIAL,
    COLOR_GAUGE_NEEDLE,
    COLOR_GAUGE_ZONE_NORMAL,
    COLOR_GAUGE_ZONE_WARNING,
    COLOR_GAUGE_ZONE_FAULT,
    COLOR_TEXT_WHITE,
    COLOR_TEXT_MUTED,
    COLOR_TEXT_DIM,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_SECONDARY,
    COLOR_NORMAL,
    COLOR_FAULT,
    DEFAULT_GAUGE_MIN,
    DEFAULT_GAUGE_MAX,
    DEFAULT_NORMAL_MIN,
    DEFAULT_NORMAL_MAX
)
from interface.theme import HMITheme

class PressureGauge:
    def __init__(self,
                 center_x: int,
                 center_y: int,
                 radius: int = 145,
                 min_val: float = DEFAULT_GAUGE_MIN,
                 max_val: float = DEFAULT_GAUGE_MAX,
                 normal_min: float = DEFAULT_NORMAL_MIN,
                 normal_max: float = DEFAULT_NORMAL_MAX):
        self.cx = center_x
        self.cy = center_y
        self.radius = radius
        self.min_val = min_val
        self.max_val = max_val
        self.normal_min = normal_min
        self.normal_max = normal_max
        
        # Arc sweep: 135 deg to 405 deg (270 degree span)
        self.start_angle_deg = 135.0
        self.end_angle_deg = 405.0
        self.total_angle_deg = self.end_angle_deg - self.start_angle_deg

    def _val_to_angle_rad(self, val: float) -> float:
        clamped = max(self.min_val, min(self.max_val, val))
        fraction = (clamped - self.min_val) / (self.max_val - self.min_val)
        angle_deg = self.start_angle_deg + fraction * self.total_angle_deg
        return math.radians(angle_deg)

    def draw(self, surface: pygame.Surface, current_pressure: float, is_abnormal: bool):
        theme = HMITheme.get()
        
        # 1. Outer Chassis & Dial Face Ring
        # Background bezel
        pygame.draw.circle(surface, (23, 31, 40), (self.cx, self.cy), self.radius + 6)
        pygame.draw.circle(surface, COLOR_PANEL_BORDER, (self.cx, self.cy), self.radius + 6, 1)
        
        # Dial inner face
        pygame.draw.circle(surface, COLOR_GAUGE_DIAL, (self.cx, self.cy), self.radius)
        pygame.draw.circle(surface, (36, 47, 59), (self.cx, self.cy), self.radius, 1)

        # 2. Continuous Radial Operating Range Track
        # Subtle track background
        track_r = self.radius - 14
        track_thickness = 5
        
        steps = 100
        for i in range(steps):
            frac1 = i / steps
            frac2 = (i + 1) / steps
            val1 = self.min_val + frac1 * (self.max_val - self.min_val)
            val2 = self.min_val + frac2 * (self.max_val - self.min_val)
            
            rad1 = self._val_to_angle_rad(val1)
            rad2 = self._val_to_angle_rad(val2)
            
            # Semantic zone coloration
            if self.normal_min <= val1 <= self.normal_max:
                color = COLOR_GAUGE_ZONE_NORMAL
            elif val1 > self.normal_max:
                color = COLOR_GAUGE_ZONE_FAULT
            else:
                color = (70, 85, 102) # Sub-normal baseline track
                
            p1 = (self.cx + track_r * math.cos(rad1), self.cy + track_r * math.sin(rad1))
            p2 = (self.cx + track_r * math.cos(rad2), self.cy + track_r * math.sin(rad2))
            pygame.draw.line(surface, color, p1, p2, track_thickness)

        # 3. Calibrated Scale Ticks & Tabular Number Labels (0 to 10 bar)
        num_major_ticks = 11
        for i in range(num_major_ticks):
            val = self.min_val + i * (self.max_val - self.min_val) / (num_major_ticks - 1)
            angle = self._val_to_angle_rad(val)
            
            # Major tick line
            outer_r = self.radius - 19
            inner_r = self.radius - 30
            ox = self.cx + outer_r * math.cos(angle)
            oy = self.cy + outer_r * math.sin(angle)
            ix = self.cx + inner_r * math.cos(angle)
            iy = self.cy + inner_r * math.sin(angle)
            
            tick_col = COLOR_TEXT_WHITE if (self.normal_min <= val <= self.normal_max) else COLOR_TEXT_MUTED
            pygame.draw.line(surface, tick_col, (ix, iy), (ox, oy), 2)
            
            # Numerals (Monospaced, centered precisely)
            lbl_r = self.radius - 44
            lbl_x = self.cx + lbl_r * math.cos(angle)
            lbl_y = self.cy + lbl_r * math.sin(angle)
            t_surf = theme.font_mono_small.render(f"{val:.0f}", True, tick_col)
            surface.blit(t_surf, (lbl_x - t_surf.get_width() / 2, lbl_y - t_surf.get_height() / 2))
            
            # Minor tick (midpoint 0.5 bar)
            if i < num_major_ticks - 1:
                mid_angle = self._val_to_angle_rad(val + 0.5)
                m_out = self.radius - 19
                m_in = self.radius - 26
                m_ox = self.cx + m_out * math.cos(mid_angle)
                m_oy = self.cy + m_out * math.sin(mid_angle)
                m_ix = self.cx + m_in * math.cos(mid_angle)
                m_iy = self.cy + m_in * math.sin(mid_angle)
                pygame.draw.line(surface, COLOR_TEXT_DIM, (m_ix, m_iy), (m_ox, m_oy), 1)

        # 4. Instrument Needle (Engineered Tapered Pointer with Counterbalance Hub)
        needle_angle = self._val_to_angle_rad(current_pressure)
        needle_len = self.radius - 32
        tip_x = self.cx + needle_len * math.cos(needle_angle)
        tip_y = self.cy + needle_len * math.sin(needle_angle)
        
        # Tail counterbalance
        tail_len = 16.0
        tail_x = self.cx - tail_len * math.cos(needle_angle)
        tail_y = self.cy - tail_len * math.sin(needle_angle)
        
        side_l = needle_angle + math.pi / 2
        side_r = needle_angle - math.pi / 2
        base_w = 4.0
        b_left = (self.cx + base_w * math.cos(side_l), self.cy + base_w * math.sin(side_l))
        b_right = (self.cx + base_w * math.cos(side_r), self.cy + base_w * math.sin(side_r))
        
        # Needle color changes to warning red when abnormal
        needle_col = (255, 90, 85) if is_abnormal else COLOR_GAUGE_NEEDLE
        pygame.draw.polygon(surface, needle_col, [b_left, (tip_x, tip_y), b_right, (tail_x, tail_y)])
        
        # Central Hub
        pygame.draw.circle(surface, (28, 38, 49), (self.cx, self.cy), 11)
        pygame.draw.circle(surface, (54, 70, 88), (self.cx, self.cy), 11, 2)
        pygame.draw.circle(surface, needle_col, (self.cx, self.cy), 4)

        # 5. Integrated Digital Readout Pod (Lower Center of Dial)
        pod_w, pod_h = 130, 48
        pod_x = self.cx - pod_w // 2
        pod_y = self.cy + 36
        
        # Pod chassis
        pygame.draw.rect(surface, (14, 19, 26), (pod_x, pod_y, pod_w, pod_h))
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, (pod_x, pod_y, pod_w, pod_h), 1)
        
        val_str = f"{current_pressure:04.2f}"
        val_color = COLOR_FAULT if is_abnormal else COLOR_TEXT_WHITE
        readout_surf = theme.font_mono_large.render(val_str, True, val_color)
        surface.blit(readout_surf, (self.cx - readout_surf.get_width() // 2 - 12, pod_y + 4))
        
        unit_surf = theme.font_mono_micro.render("bar", True, COLOR_TEXT_MUTED)
        surface.blit(unit_surf, (self.cx + pod_w // 2 - unit_surf.get_width() - 8, pod_y + 16))

        # 6. Normal Specification Legend Tag
        legend_y = self.cy + self.radius + 14
        range_str = f"NOMINAL: {self.normal_min:.1f} – {self.normal_max:.1f} bar"
        r_surf = theme.font_mono_micro.render(range_str, True, COLOR_NORMAL if not is_abnormal else COLOR_TEXT_MUTED)
        surface.blit(r_surf, (self.cx - r_surf.get_width() // 2, legend_y))
