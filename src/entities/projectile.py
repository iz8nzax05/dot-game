#!/usr/bin/env python3
"""
Projectile class for player shots
"""

import math
from src.settings import PROJECTILE_LIFETIME

class Projectile:
    def __init__(self, pos_x, pos_y, vel_x, vel_y, color):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.lifetime = PROJECTILE_LIFETIME
        self.color = color
    
    def update(self, play_area_width, play_area_height, border_width):
        """Update projectile position and lifetime"""
        # Update position
        self.pos_x += self.vel_x
        self.pos_y += self.vel_y
        
        # Reduce lifetime
        self.lifetime -= 1
        
        # Bounce projectiles off walls
        bounced = False
        if self.pos_x < border_width or self.pos_x > play_area_width - border_width:
            self.vel_x = -self.vel_x
            bounced = True
        if self.pos_y < border_width or self.pos_y > play_area_height - border_width:
            self.vel_y = -self.vel_y
            bounced = True
            
        # Apply boundary restrictions
        self.pos_x = max(border_width, min(self.pos_x, play_area_width - border_width))
        self.pos_y = max(border_width, min(self.pos_y, play_area_height - border_width))
