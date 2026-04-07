#!/usr/bin/env python3
"""
Handles rendering of game objects
"""

import pygame
import math
from src.settings import (
    BACKGROUND_COLOR, BORDER_COLOR, BORDER_WIDTH, 
    PLAY_AREA_WIDTH, PLAY_AREA_HEIGHT, DOT_RADIUS, PROJECTILE_RADIUS
)

class RenderManager:
    def __init__(self, game):
        self.game = game
    
    def draw_play_area(self):
        """Draw the play area with border"""
        # Calculate the play area rectangle (including scaling)
        play_area_rect = pygame.Rect(
            self.game.offset_x,
            self.game.offset_y,
            PLAY_AREA_WIDTH * self.game.scale,
            PLAY_AREA_HEIGHT * self.game.scale
        )
        
        # Draw the play area background (slightly darker than the main background)
        pygame.draw.rect(self.game.screen, (10, 10, 10), play_area_rect)
        
        # Draw the border
        border_width = max(1, int(BORDER_WIDTH * self.game.scale))
        pygame.draw.rect(self.game.screen, BORDER_COLOR, play_area_rect, border_width)
        
        # Draw grid pattern
        grid_spacing = 100  # Grid line every 100 pixels
        grid_color = (15, 15, 15)  # Very dark gray
        
        # Draw vertical grid lines
        for x in range(0, PLAY_AREA_WIDTH + 1, grid_spacing):
            # Convert to screen coordinates
            start_x, start_y = self.game.world_to_screen(x, 0)
            end_x, end_y = self.game.world_to_screen(x, PLAY_AREA_HEIGHT)
            
            pygame.draw.line(
                self.game.screen,
                grid_color,
                (start_x, start_y),
                (end_x, end_y)
            )
        
        # Draw horizontal grid lines
        for y in range(0, PLAY_AREA_HEIGHT + 1, grid_spacing):
            # Convert to screen coordinates
            start_x, start_y = self.game.world_to_screen(0, y)
            end_x, end_y = self.game.world_to_screen(PLAY_AREA_WIDTH, y)
            
            pygame.draw.line(
                self.game.screen,
                grid_color,
                (start_x, start_y),
                (end_x, end_y)
            )
    
    def draw_dot(self, dot):
        """Draw a dot at the specified position with the given color"""
        # Convert world coordinates to screen coordinates
        screen_x, screen_y = self.game.world_to_screen(dot.pos_x, dot.pos_y)
        
        # Scale the radius
        scaled_radius = max(2, int(DOT_RADIUS * self.game.scale))
        
        # Draw dot with glow effect
        glow_color = (dot.color[0]//2, dot.color[1]//2, dot.color[2]//2)
        pygame.draw.circle(
            self.game.screen, 
            glow_color, 
            (screen_x, screen_y), 
            scaled_radius + 3  # Glow
        )
        # Draw main dot
        pygame.draw.circle(
            self.game.screen, 
            dot.color, 
            (screen_x, screen_y), 
            scaled_radius
        )
        # Draw white glimmer/highlight
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(
            self.game.screen,
            (255, 255, 255),
            (highlight_x, highlight_y),
            max(1, scaled_radius // 3)
        )
    
    def draw_direction_indicator(self, dot):
        """Draw a direction indicator for the dot"""
        # Convert world coordinates to screen coordinates
        screen_x, screen_y = self.game.world_to_screen(dot.pos_x, dot.pos_y)
        
        # Calculate the arrow endpoint
        arrow_length = int((DOT_RADIUS + 8) * self.game.scale)
        end_x = int(screen_x + dot.dir_x * arrow_length)
        end_y = int(screen_y + dot.dir_y * arrow_length)
        
        # Draw the line
        line_width = max(1, int(2 * self.game.scale))
        pygame.draw.line(
            self.game.screen,
            (255, 255, 0),  # Yellow
            (screen_x, screen_y),
            (end_x, end_y),
            line_width
        )
        
        # Draw the arrowhead
        arrow_size = max(3, int(4 * self.game.scale))
        angle = math.atan2(dot.dir_y, dot.dir_x)
        
        # Calculate arrowhead points
        point1_x = int(end_x - arrow_size * math.cos(angle - math.pi/6))
        point1_y = int(end_y - arrow_size * math.sin(angle - math.pi/6))
        point2_x = int(end_x - arrow_size * math.cos(angle + math.pi/6))
        point2_y = int(end_y - arrow_size * math.sin(angle + math.pi/6))
        
        # Draw arrowhead
        pygame.draw.polygon(
            self.game.screen,
            (255, 255, 0),  # Yellow
            [(end_x, end_y), (point1_x, point1_y), (point2_x, point2_y)]
        )
    
    def draw_projectiles(self):
        """Draw all projectiles"""
        for proj in self.game.projectiles:
            # Convert world coordinates to screen coordinates
            screen_x, screen_y = self.game.world_to_screen(proj.pos_x, proj.pos_y)
            
            # Scale the radius
            scaled_radius = max(1, int(PROJECTILE_RADIUS * self.game.scale))
                
            pygame.draw.circle(
                self.game.screen,
                proj.color,
                (screen_x, screen_y),
                scaled_radius
            )
    
    def draw_scores(self):
        """Draw the player scores"""
        red_score_text = f"Red: {self.game.red_score}"
        green_score_text = f"Green: {self.game.green_score}"
        
        red_score_surf = self.game.score_font.render(red_score_text, True, self.game.red_dot.color)
        green_score_surf = self.game.score_font.render(green_score_text, True, self.game.green_dot.color)
        
        # Position scores in top corners
        self.game.screen.blit(red_score_surf, (20, 20))
        self.game.screen.blit(
            green_score_surf, 
            (self.game.actual_width - green_score_surf.get_width() - 20, 20)
        )
    
    def draw_controls(self):
        """Draw the game controls text"""
        controls_text = "Red: WASD + G (Q/E to rotate) | Green: Arrows + 0 (./. to rotate) | F3: Debug | ESC: Exit"
        controls_surf = self.game.debug_font.render(controls_text, True, (200, 200, 200))
        
        self.game.screen.blit(
            controls_surf, 
            (self.game.actual_width // 2 - controls_surf.get_width() // 2, 20)
        )
    
    def draw_win_message(self):
        """Draw win message if game is paused due to win"""
        if self.game.game_paused and self.game.winner:
            # Special message for tie
            if self.game.winner == "Tie":
                win_text = "What? It's a Tie!"
            else:
                win_text = f"{self.game.winner} Wins!"
            
            win_surf = self.game.title_font.render(win_text, True, (255, 255, 255))
            
            # Center the text
            win_x = (self.game.actual_width - win_surf.get_width()) // 2
            win_y = (self.game.actual_height - win_surf.get_height()) // 2
            
            # Draw a semi-transparent background
            bg_rect = pygame.Rect(
                win_x - 20, 
                win_y - 20, 
                win_surf.get_width() + 40, 
                win_surf.get_height() + 40
            )
            bg_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surf.fill((0, 0, 0, 180))  # Black with 70% opacity
            self.game.screen.blit(bg_surf, bg_rect.topleft)
            
            # Draw the text
            self.game.screen.blit(win_surf, (win_x, win_y))
    
    def draw_debug_info(self):
        """Draw debug information if debug mode is enabled"""
        if self.game.debug_mode:
            # Calculate distances and relative positions
            distance = math.sqrt(
                (self.game.red_dot.pos_x - self.game.green_dot.pos_x)**2 + 
                (self.game.red_dot.pos_y - self.game.green_dot.pos_y)**2
            )
            
            debug_info = [
                f"Screen Size: {self.game.actual_width}x{self.game.actual_height}",
                f"Scale Factor: {self.game.scale:.3f}",
                f"Play Area: {PLAY_AREA_WIDTH}x{PLAY_AREA_HEIGHT}",
                f"Red Pos: ({self.game.red_dot.pos_x:.1f}, {self.game.red_dot.pos_y:.1f})",
                f"Red Velocity: ({self.game.red_dot.vel_x:.1f}, {self.game.red_dot.vel_y:.1f})",
                f"Green Pos: ({self.game.green_dot.pos_x:.1f}, {self.game.green_dot.pos_y:.1f})",
                f"Green Velocity: ({self.game.green_dot.vel_x:.1f}, {self.game.green_dot.vel_y:.1f})",
                f"Distance between dots: {distance:.1f}",
                f"Projectiles: {len(self.game.projectiles)}"
            ]
            
            for i, text in enumerate(debug_info):
                debug_surf = self.game.debug_font.render(text, True, (255, 255, 255))
                self.game.screen.blit(debug_surf, (20, 70 + i * 30))  # Positioned below score
    
    def draw(self):
        """Draw all game elements"""
        # Clear screen
        self.game.screen.fill(BACKGROUND_COLOR)
        
        # Draw play area with border
        self.draw_play_area()
        
        # Draw all projectiles
        self.draw_projectiles()
        
        # Draw both dots and their direction indicators
        self.game.red_dot = getattr(self.game, 'red_dot', None)
        self.game.green_dot = getattr(self.game, 'green_dot', None)
        if self.game.red_dot:
            self.draw_dot(self.game.red_dot)
            self.draw_direction_indicator(self.game.red_dot)
        if self.game.green_dot:
            self.draw_dot(self.game.green_dot)
            self.draw_direction_indicator(self.game.green_dot)
        
        # Draw scores
        self.draw_scores()
        
        # Draw game controls text
        self.draw_controls()
        
        # Draw win message if applicable
        self.draw_win_message()
        
        # Draw debug info if enabled
        self.draw_debug_info()
        
        # Update display
        pygame.display.flip()
