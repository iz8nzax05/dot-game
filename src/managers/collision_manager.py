#!/usr/bin/env python3
"""
Collision Manager - Handles collision detection between game objects
"""

import math
from src.settings import DOT_RADIUS, PROJECTILE_RADIUS, WIN_SCORE, PAUSE_TIMER, RED_PROJECTILE_COLOR, GREEN_PROJECTILE_COLOR

class CollisionManager:
    def __init__(self, game):
        self.game = game
    
    def check_collisions(self):
        """Check for collisions between dots and projectiles"""
        # Create a new list for projectiles that don't collide
        projectiles_to_keep = []
        
        # Flag for score updates
        red_score_increased = False
        green_score_increased = False
        
        # Hit radius for collision detection
        hit_radius = DOT_RADIUS + PROJECTILE_RADIUS
        
        for proj in self.game.projectiles:
            # Calculate distance to dots
            dist_to_red = math.sqrt(
                (proj.pos_x - self.game.red_dot.pos_x)**2 + 
                (proj.pos_y - self.game.red_dot.pos_y)**2
            )
            dist_to_green = math.sqrt(
                (proj.pos_x - self.game.green_dot.pos_x)**2 + 
                (proj.pos_y - self.game.green_dot.pos_y)**2
            )
            
            # Check for collisions
            collision = False
            
            # Red projectile hit green dot
            if proj.color == RED_PROJECTILE_COLOR and dist_to_green < hit_radius:
                self.game.red_score += 1
                red_score_increased = True
                collision = True
                self.game.audio_manager.play_sound('hit', cooldown_ms=100)
            
            # Green projectile hit red dot
            elif proj.color == GREEN_PROJECTILE_COLOR and dist_to_red < hit_radius:
                self.game.green_score += 1
                green_score_increased = True
                collision = True
                self.game.audio_manager.play_sound('hit', cooldown_ms=100)
            
            # Keep projectile if no collision
            if not collision:
                projectiles_to_keep.append(proj)
        
        # Replace old list with new list
        self.game.projectiles = projectiles_to_keep
        
        # Check for win conditions
        red_win = red_score_increased and self.game.red_score >= WIN_SCORE
        green_win = green_score_increased and self.game.green_score >= WIN_SCORE
        
        # Handle tie condition (both reached win score on same frame)
        if red_win and green_win:
            self.game.game_paused = True
            self.game.winner = "Tie"
            self.game.pause_timer = PAUSE_TIMER
            self.game.audio_manager.play_sound('win')
        elif red_win:
            self.game.game_paused = True
            self.game.winner = "Red"
            self.game.pause_timer = PAUSE_TIMER
            self.game.audio_manager.play_sound('win')
        elif green_win:
            self.game.game_paused = True
            self.game.winner = "Green"
            self.game.pause_timer = PAUSE_TIMER
            self.game.audio_manager.play_sound('win')
