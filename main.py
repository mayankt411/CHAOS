"""
Fault Awareness and Alarm Persistence Simulator.
Main application entry point.

Run this script to launch the experimental desktop workstation.
"""

import sys
import os
import pygame

# Ensure current directory is on python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from core.experiment_controller import ExperimentController

def main():
    # Initialize Pygame
    pygame.init()
    pygame.display.set_caption("FAULT AWARENESS SIMULATION | Experimental Workstation")
    
    # Set display surface
    flags = pygame.DOUBLEBUF
    surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
    
    clock = pygame.time.Clock()
    controller = ExperimentController(surface)
    
    running = True
    while running:
        # High resolution delta time
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0
        controller.actual_fps = clock.get_fps()

        # Handle system and participant events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                controller.handle_event(event)

        # Update simulation and state logic
        controller.update(dt)

        # Render active screen
        controller.render()
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
