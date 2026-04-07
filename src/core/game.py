#!/usr/bin/env python3
"""
Main Game class that controls the game loop - OPTIMIZED NO LAG VERSION
"""

import pygame
import sys
import math
from pathlib import Path

# Import settings
from src.settings import *

# Import managers
from src.managers.input_manager import InputManager
from src.managers.collision_manager import CollisionManager
from src.managers.render_manager import RenderManager
from src.managers.audio_manager import AudioManager

# Import entities
from src.entities.dot import Dot
from src.entities.projectile import Projectile

class Game:
    def __init__(self, screen=None):
        # Use existing screen if provided (prevents re-initialization lag)
        if screen is not None:
            self.screen = screen
            self.actual_width = screen.get_width()
            self.actual_height = screen.get_height()
        else:
            # Only create new screen if none provided
            info = pygame.display.Info()
            self.actual_width = info.current_w
            self.actual_height = info.current_h
            self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        
        pygame.display.set_caption("Two-Player Dot Movement")
        
        # Calculate scaling to fit play area on screen
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        
        # Calculate offset to center the play area
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2

        # Initialize scores
        self.red_score = 0
        self.green_score = 0
        
        # Try to load fonts - if fail, use default
        try:
            self.score_font = pygame.font.SysFont("consolas", int(36 * self.scale))
            self.title_font = pygame.font.SysFont("consolas", int(72 * self.scale))
            self.debug_font = pygame.font.SysFont("consolas", int(24 * self.scale))
        except:
            self.score_font = pygame.font.Font(None, int(36 * self.scale))
            self.title_font = pygame.font.Font(None, int(72 * self.scale))
            self.debug_font = pygame.font.Font(None, int(24 * self.scale))
        
        # Game state
        self.game_paused = False
        self.winner = None
        self.pause_timer = 0

        # Starting positions - spread apart
        red_start_x = PLAY_AREA_WIDTH // 4
        green_start_x = (PLAY_AREA_WIDTH * 3) // 4
        center_y = PLAY_AREA_HEIGHT // 2

        # Initialize game objects
        self.red_dot = Dot(red_start_x, center_y, RED_DOT_COLOR, "red")
        self.green_dot = Dot(green_start_x, center_y, GREEN_DOT_COLOR, "green")
        self.projectiles = []
        
        # Cooldown for shooting (in frames)
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        
        # Initialize managers
        self.input_manager = InputManager(self)
        self.collision_manager = CollisionManager(self)
        self.render_manager = RenderManager(self)
        self.audio_manager = AudioManager(self)
        
        # Debug mode
        self.debug_mode = False
        
        # Clock for controlling frame rate
        self.clock = pygame.time.Clock()
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates with proper scaling"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def shoot_projectile(self, dot, color):
        """Create a projectile from the specified dot"""
        proj_x = dot.pos_x
        proj_y = dot.pos_y
        
        # Set velocity based on direction
        vel_x = dot.dir_x * PROJECTILE_SPEED
        vel_y = dot.dir_y * PROJECTILE_SPEED
        
        # Create projectile and add to list
        projectile = Projectile(proj_x, proj_y, vel_x, vel_y, color)
        self.projectiles.append(projectile)
        
        # Play shoot sound
        self.audio_manager.play_sound('shoot')
    
    def reset_game(self):
        """Reset the game state after a win"""
        # Reset scores
        self.red_score = 0
        self.green_score = 0
        
        # Reset positions
        self.red_dot.reset(PLAY_AREA_WIDTH // 4, PLAY_AREA_HEIGHT // 2)
        self.green_dot.reset((PLAY_AREA_WIDTH * 3) // 4, PLAY_AREA_HEIGHT // 2)
        
        # Clear projectiles
        self.projectiles = []
        
        # Reset cooldowns
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        
        # Reset game state
        self.game_paused = False
        self.winner = None
    
    def cleanup(self):
        """Lightweight cleanup - don't destroy everything"""
        # Just stop sounds, don't quit pygame entirely
        try:
            if hasattr(self.audio_manager, 'stop_music'):
                self.audio_manager.stop_music()
        except:
            pass
        
        # Clear projectiles to free memory
        self.projectiles.clear()
    
    def run(self):
        """Main game loop - OPTIMIZED VERSION"""
        running = True
        
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            # Handle input - this will return False if ESC is pressed
            if not self.input_manager.handle_input():
                running = False
            
            # Update game state if not paused
            if not self.game_paused:
                # Update projectiles
                projectiles_to_keep = []
                for projectile in self.projectiles:
                    projectile.update(PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, BORDER_WIDTH)
                    if projectile.lifetime > 0:
                        projectiles_to_keep.append(projectile)
                self.projectiles = projectiles_to_keep
                
                # Check collisions
                self.collision_manager.check_collisions()
            else:
                # Handle win pause timer
                self.pause_timer -= 1
                if self.pause_timer <= 0:
                    self.reset_game()
            
            # Render the game
            self.render_manager.draw()
            
            # Cap the frame rate
            self.clock.tick(60)
        
        # Lightweight cleanup and return to menu
        self.cleanup()
        # Don't call pygame.quit() here - let the menu handle pygame lifecycle