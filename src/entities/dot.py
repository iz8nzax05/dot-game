#!/usr/bin/env python3
"""
Dot class representing the player
"""

import math
from src.settings import DOT_RADIUS, DOT_MAX_SPEED, BORDER_WIDTH, PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT

class Dot:
    def __init__(self, pos_x, pos_y, color, player_type):
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.vel_x = 0
        self.vel_y = 0
        self.dir_x = 1 if player_type == "red" else -1  # Default direction
        self.dir_y = 0
        self.color = color
        self.player_type = player_type  # "red" or "green"
        self.bounce_cooldown = 0  # Cooldown to prevent multiple bounce sounds
    
    def apply_acceleration(self, accel_x, accel_y):
        """Apply acceleration to the dot's velocity"""
        self.vel_x += accel_x
        self.vel_y += accel_y
        
        # Apply friction when no acceleration
        if accel_x == 0 and accel_y == 0:
            self.vel_x *= 0.9
            self.vel_y *= 0.9
        
        # Limit maximum speed
        speed = math.sqrt(self.vel_x**2 + self.vel_y**2)
        if speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / speed
            self.vel_x *= scale_factor
            self.vel_y *= scale_factor
    
    def update_position(self, audio_manager=None):
        """Update the dot's position based on velocity"""
        # Store original velocity for bounce detection
        old_vel_x = self.vel_x
        old_vel_y = self.vel_y
        
        self.pos_x += self.vel_x
        self.pos_y += self.vel_y
        
        # Track if a bounce occurs
        bounce_occurred = False
        
        # Boundary handling with bouncing effect
        if self.pos_x < DOT_RADIUS + BORDER_WIDTH:
            self.pos_x = DOT_RADIUS + BORDER_WIDTH
            self.vel_x = -self.vel_x * 0.7  # Bounce with some energy loss
            if old_vel_x < -0.5:  # Only count as bounce if moving with significant speed
                bounce_occurred = True
        elif self.pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
            self.pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
            self.vel_x = -self.vel_x * 0.7
            if old_vel_x > 0.5:  # Only count as bounce if moving with significant speed
                bounce_occurred = True
            
        if self.pos_y < DOT_RADIUS + BORDER_WIDTH:
            self.pos_y = DOT_RADIUS + BORDER_WIDTH
            self.vel_y = -self.vel_y * 0.7
            if old_vel_y < -0.5:  # Only count as bounce if moving with significant speed
                bounce_occurred = True
        elif self.pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
            self.pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
            self.vel_y = -self.vel_y * 0.7
            if old_vel_y > 0.5:  # Only count as bounce if moving with significant speed
                bounce_occurred = True
        
        # Play bounce sound if a bounce occurred and cooldown is over
        if bounce_occurred and self.bounce_cooldown <= 0 and audio_manager is not None:
            speed = abs(old_vel_x) + abs(old_vel_y)
            if speed > 3.0:  # Only play sound if moving at significant speed
                audio_manager.play_sound('bounce', cooldown_ms=200)
                self.bounce_cooldown = 15  # Set cooldown to prevent sound spam
        
        # Decrement bounce cooldown
        if self.bounce_cooldown > 0:
            self.bounce_cooldown -= 1
    
    def update_direction(self):
        """Update direction based on velocity"""
        speed = math.sqrt(self.vel_x**2 + self.vel_y**2)
        if speed > 0.5:  # Only update direction if moving
            # Set direction based on movement
            length = math.sqrt(self.vel_x**2 + self.vel_y**2)
            if length > 0:
                self.dir_x = self.vel_x / length
                self.dir_y = self.vel_y / length
    
    def rotate_direction(self, angle):
        """Rotate the dot's direction vector by angle (in radians)"""
        # Use the 2D rotation matrix
        old_x = self.dir_x
        old_y = self.dir_y
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        
        self.dir_x = old_x * cos_angle - old_y * sin_angle
        self.dir_y = old_x * sin_angle + old_y * cos_angle
        
        # Re-normalize to ensure unit length
        length = math.sqrt(self.dir_x**2 + self.dir_y**2)
        if length > 0:
            self.dir_x /= length
            self.dir_y /= length
    
    def reset(self, pos_x, pos_y):
        """Reset the dot to its starting position"""
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.vel_x = 0
        self.vel_y = 0
        self.dir_x = 1 if self.player_type == "red" else -1
        self.dir_y = 0
        self.bounce_cooldown = 0
