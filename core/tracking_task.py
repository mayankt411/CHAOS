"""
High-Resolution Continuous Cursor-Tracking Task.
Implements smooth continuous 2D Lissajous/multiharmonic target movement,
detects participant mouse coordinates, and computes instantaneous Euclidean error.
"""

import math
from typing import Tuple

class TrackingTask:
    def __init__(self,
                 area_rect: Tuple[int, int, int, int],  # (x, y, width, height)
                 speed_multiplier: float = 2.0,
                 seed: int = 42):
        self.area_x, self.area_y, self.area_w, self.area_h = area_rect
        self.speed = speed_multiplier
        self.seed = seed
        
        # Center coordinates
        self.center_x = self.area_x + self.area_w / 2.0
        self.center_y = self.area_y + self.area_h / 2.0
        
        # Safe travel boundaries (keep target inside tracking panel)
        self.padding = 35.0
        self.max_radius_x = (self.area_w / 2.0) - self.padding
        self.max_radius_y = (self.area_h / 2.0) - self.padding
        
        # Target current position
        self.target_x = self.center_x
        self.target_y = self.center_y
        
        # Mouse current position
        self.mouse_x = self.center_x
        self.mouse_y = self.center_y
        
        self.current_error = 0.0
        self.target_radius = 12.0
        self.elapsed = 0.0

    def update(self, dt: float, current_mouse_pos: Tuple[int, int]) -> Tuple[float, float, float]:
        """
        Updates target trajectory using deterministic multi-frequency harmonics.
        Updates mouse position and returns (target_x, target_y, error).
        """
        self.elapsed += dt * self.speed
        
        # Deterministic multi-harmonic formula ensuring smooth continuous pursuit
        t = self.elapsed
        norm_x = 0.65 * math.sin(0.9 * t) + 0.35 * math.sin(1.7 * t + 0.5)
        norm_y = 0.65 * math.cos(0.7 * t) + 0.35 * math.sin(1.3 * t + 1.2)
        
        self.target_x = self.center_x + norm_x * self.max_radius_x
        self.target_y = self.center_y + norm_y * self.max_radius_y
        
        # Participant mouse position
        mx, my = current_mouse_pos
        self.mouse_x = float(mx)
        self.mouse_y = float(my)
        
        # Calculate instantaneous tracking error e(t) = sqrt((mx - tx)^2 + (my - ty)^2)
        dx = self.mouse_x - self.target_x
        dy = self.mouse_y - self.target_y
        self.current_error = math.sqrt(dx * dx + dy * dy)
        
        return self.target_x, self.target_y, self.current_error

    def is_inside_area(self, pos: Tuple[int, int]) -> bool:
        px, py = pos
        return (self.area_x <= px <= self.area_x + self.area_w and
                self.area_y <= py <= self.area_y + self.area_h)

    def reset(self):
        self.elapsed = 0.0
        self.target_x = self.center_x
        self.target_y = self.center_y
        self.mouse_x = self.center_x
        self.mouse_y = self.center_y
        self.current_error = 0.0
