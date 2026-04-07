#!/usr/bin/env python3
"""
Input Manager - Handles all player input
"""

import pygame
import math
from src.settings import SHOOT_COOLDOWN_MAX, RED_PROJECTILE_COLOR, GREEN_PROJECTILE_COLOR

class InputManager:
    def __init__(self, game):
        self.game = game
        # Key press tracking for toggle keys
        self.f3_was_pressed = False
    
    def handle_input(self):
        """Handle all input events and return False if game should exit"""
        keys = pygame.key.get_pressed()
        
        # If game is paused, only handle ESC key
        if self.game.game_paused:
            if keys[pygame.K_ESCAPE]:
                return False
            return True
        
        # Handle dot movement
        self._handle_movement(keys)
        
        # Handle dot direction rotation
        self._handle_rotation(keys)
        
        # Handle shooting
        self._handle_shooting(keys)
        
        # Handle debug toggle
        self._handle_debug_toggle(keys)
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        return True
    
    def _handle_movement(self, keys):
        """Handle movement input for both dots"""
        # Initialize acceleration
        red_accel_x = 0
        red_accel_y = 0
        green_accel_x = 0
        green_accel_y = 0
        
        # RED DOT: WASD Movement
        if keys[pygame.K_w]:
            red_accel_y = -0.5
        if keys[pygame.K_s]:
            red_accel_y = 0.5
        if keys[pygame.K_a]:
            red_accel_x = -0.5
        if keys[pygame.K_d]:
            red_accel_x = 0.5
        
        # GREEN DOT: Arrow keys Movement
        if keys[pygame.K_UP]:
            green_accel_y = -0.5
        if keys[pygame.K_DOWN]:
            green_accel_y = 0.5
        if keys[pygame.K_LEFT]:
            green_accel_x = -0.5
        if keys[pygame.K_RIGHT]:
            green_accel_x = 0.5
        
        # Apply acceleration to dots
        self.game.red_dot.apply_acceleration(red_accel_x, red_accel_y)
        self.game.green_dot.apply_acceleration(green_accel_x, green_accel_y)
        
        # Update positions
        self.game.red_dot.update_position(self.game.audio_manager)
        self.game.green_dot.update_position(self.game.audio_manager)
    
    def _handle_rotation(self, keys):
        """Handle direction rotation for both dots"""
        # Update directions based on movement
        self.game.red_dot.update_direction()
        self.game.green_dot.update_direction()
        
        # Check if dots are moving
        red_speed = math.sqrt(self.game.red_dot.vel_x**2 + self.game.red_dot.vel_y**2)
        green_speed = math.sqrt(self.game.green_dot.vel_x**2 + self.game.green_dot.vel_y**2)
        
        # Rotation for red dot when not moving
        if red_speed <= 0.5:
            if keys[pygame.K_q]:
                self.game.red_dot.rotate_direction(-0.1)
            if keys[pygame.K_e]:
                self.game.red_dot.rotate_direction(0.1)
        
        # Rotation for green dot when not moving
        if green_speed <= 0.5:
            if keys[pygame.K_PERIOD]:
                self.game.green_dot.rotate_direction(-0.1)
            if keys[pygame.K_SLASH]:
                self.game.green_dot.rotate_direction(0.1)
    
    def _handle_shooting(self, keys):
        """Handle shooting input for both dots"""
        # Handle shooting for red dot with G key - USE RED_PROJECTILE_COLOR
        if keys[pygame.K_g] and self.game.red_shoot_cooldown <= 0:
            self.game.shoot_projectile(self.game.red_dot, RED_PROJECTILE_COLOR)
            self.game.red_shoot_cooldown = SHOOT_COOLDOWN_MAX
        
        # Handle shooting for green dot with 0 key (numpad) - USE GREEN_PROJECTILE_COLOR
        if keys[pygame.K_KP0] and self.game.green_shoot_cooldown <= 0:
            self.game.shoot_projectile(self.game.green_dot, GREEN_PROJECTILE_COLOR)
            self.game.green_shoot_cooldown = SHOOT_COOLDOWN_MAX
        
        # Reduce cooldowns
        if self.game.red_shoot_cooldown > 0:
            self.game.red_shoot_cooldown -= 1
        if self.game.green_shoot_cooldown > 0:
            self.game.green_shoot_cooldown -= 1
    
    def _handle_debug_toggle(self, keys):
        """Handle debug mode toggle"""
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.game.debug_mode = not self.game.debug_mode
        self.f3_was_pressed = f3_is_pressed
