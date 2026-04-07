#!/usr/bin/env python3
"""
Two-Player Dot Movement Game - A simple game with two controllable dots that can shoot
"""

import pygame
import sys
import math
import random

# Initialize Pygame
pygame.init()

# Screen Settings
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
BACKGROUND_COLOR = (0, 0, 0)  # Black background
BORDER_COLOR = (50, 50, 50)   # Gray border
BORDER_WIDTH = 6              # Visible border width

# Play Area Settings - this will be visible on screen
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40  # Slightly smaller than screen to allow for border
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings
DOT_RADIUS = 8  # Smaller dots for better scale in the larger room
RED_DOT_COLOR = (255, 0, 0)  # Bright red
GREEN_DOT_COLOR = (0, 255, 0)  # Bright green
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Projectile Settings
RED_PROJECTILE_COLOR = (255, 100, 100)  # Light red
GREEN_PROJECTILE_COLOR = (100, 255, 100)  # Light green
PROJECTILE_RADIUS = 4  # Smaller projectiles
PROJECTILE_SPEED = 15
PROJECTILE_LIFETIME = 120  # Longer lifetime for larger area

class DotGame:
    def __init__(self):
        # Set up the display
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Two-Player Dot Movement")
        
        # Calculate scaling to fit play area on screen
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)  # Use the smaller scale to ensure everything fits
        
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

        # Red dot properties
        self.red_pos_x = red_start_x
        self.red_pos_y = center_y
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1  # Default direction (right)
        self.red_dir_y = 0
        
        # Green dot properties
        self.green_pos_x = green_start_x
        self.green_pos_y = center_y
        self.green_vel_x = 0
        self.green_vel_y = 0
        self.green_dir_x = -1  # Default direction (left) 
        self.green_dir_y = 0
        
        # Projectiles list - each projectile is [x, y, vel_x, vel_y, lifetime, color]
        self.projectiles = []
        
        # Cooldown for shooting (in frames)
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        self.SHOOT_COOLDOWN_MAX = 10  # Allow shooting every 10 frames (1/6 second)
        
        # Debug mode
        self.debug_mode = False
        
        # Key press tracking for toggle keys
        self.f3_was_pressed = False
        
        # Clock for controlling frame rate
        self.clock = pygame.time.Clock()
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates with proper scaling"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        # If game is paused, only handle ESC key
        if self.game_paused:
            if keys[pygame.K_ESCAPE]:
                return False
            return True
        
        # Initialize acceleration
        red_accel_x = 0
        red_accel_y = 0
        green_accel_x = 0
        green_accel_y = 0
        
        # RED DOT: WASD Movement with smooth acceleration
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
        
        # Apply acceleration to velocity
        self.red_vel_x += red_accel_x
        self.red_vel_y += red_accel_y
        self.green_vel_x += green_accel_x
        self.green_vel_y += green_accel_y
        
        # Apply friction when no keys are pressed
        if red_accel_x == 0 and red_accel_y == 0:
            self.red_vel_x *= 0.9
            self.red_vel_y *= 0.9
        if green_accel_x == 0 and green_accel_y == 0:
            self.green_vel_x *= 0.9
            self.green_vel_y *= 0.9
        
        # Limit maximum speed for red dot
        red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
        if red_speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor
        
        # Limit maximum speed for green dot
        green_speed = math.sqrt(self.green_vel_x**2 + self.green_vel_y**2)
        if green_speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / green_speed
            self.green_vel_x *= scale_factor
            self.green_vel_y *= scale_factor
        
        # Apply velocity to position
        self.red_pos_x += self.red_vel_x
        self.red_pos_y += self.red_vel_y
        self.green_pos_x += self.green_vel_x
        self.green_pos_y += self.green_vel_y
        
        # Play area boundary handling with bouncing effect
        if self.red_pos_x < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_x = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7  # Bounce with some energy loss
        elif self.red_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7
            
        if self.red_pos_y < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_y = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7
        elif self.red_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7
            
        if self.green_pos_x < DOT_RADIUS + BORDER_WIDTH:
            self.green_pos_x = DOT_RADIUS + BORDER_WIDTH
            self.green_vel_x = -self.green_vel_x * 0.7
        elif self.green_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
            self.green_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
            self.green_vel_x = -self.green_vel_x * 0.7
            
        if self.green_pos_y < DOT_RADIUS + BORDER_WIDTH:
            self.green_pos_y = DOT_RADIUS + BORDER_WIDTH
            self.green_vel_y = -self.green_vel_y * 0.7
        elif self.green_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
            self.green_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
            self.green_vel_y = -self.green_vel_y * 0.7
        
        # Update red dot direction
        red_is_moving = red_speed > 0.5
        if red_is_moving:
            # Set direction based on movement
            length = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
            if length > 0:
                self.red_dir_x = self.red_vel_x / length
                self.red_dir_y = self.red_vel_y / length
        else:
            # Rotate direction with Q and E keys when not moving
            if keys[pygame.K_q]:
                self.rotate_red_direction(-0.1)
            if keys[pygame.K_e]:
                self.rotate_red_direction(0.1)
            
        # Update green dot direction
        green_is_moving = green_speed > 0.5
        if green_is_moving:
            # Set direction based on movement
            length = math.sqrt(self.green_vel_x**2 + self.green_vel_y**2)
            if length > 0:
                self.green_dir_x = self.green_vel_x / length
                self.green_dir_y = self.green_vel_y / length
        else:
            # Rotate direction with period and slash keys when not moving
            if keys[pygame.K_PERIOD]:
                self.rotate_green_direction(-0.1)
            if keys[pygame.K_SLASH]:
                self.rotate_green_direction(0.1)
        
        # Handle shooting for red dot with G key
        if keys[pygame.K_g] and self.red_shoot_cooldown <= 0:
            self.shoot_red_projectile()
            self.red_shoot_cooldown = self.SHOOT_COOLDOWN_MAX
        
        # Handle shooting for green dot with 0 key (numpad)
        if keys[pygame.K_KP0] and self.green_shoot_cooldown <= 0:
            self.shoot_green_projectile()
            self.green_shoot_cooldown = self.SHOOT_COOLDOWN_MAX
        
        # Reduce cooldowns
        if self.red_shoot_cooldown > 0:
            self.red_shoot_cooldown -= 1
        if self.green_shoot_cooldown > 0:
            self.green_shoot_cooldown -= 1
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        # Toggle debug mode with F3 (with proper toggling)
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.debug_mode = not self.debug_mode
        self.f3_was_pressed = f3_is_pressed
        
        return True
    
    def rotate_red_direction(self, angle):
        """Rotate the red dot's direction vector by angle (in radians)"""
        # Use the 2D rotation matrix
        old_x = self.red_dir_x
        old_y = self.red_dir_y
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        
        self.red_dir_x = old_x * cos_angle - old_y * sin_angle
        self.red_dir_y = old_x * sin_angle + old_y * cos_angle
        
        # Re-normalize to ensure unit length
        length = math.sqrt(self.red_dir_x**2 + self.red_dir_y**2)
        if length > 0:
            self.red_dir_x /= length
            self.red_dir_y /= length
    
    def rotate_green_direction(self, angle):
        """Rotate the green dot's direction vector by angle (in radians)"""
        # Use the 2D rotation matrix
        old_x = self.green_dir_x
        old_y = self.green_dir_y
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        
        self.green_dir_x = old_x * cos_angle - old_y * sin_angle
        self.green_dir_y = old_x * sin_angle + old_y * cos_angle
        
        # Re-normalize to ensure unit length
        length = math.sqrt(self.green_dir_x**2 + self.green_dir_y**2)
        if length > 0:
            self.green_dir_x /= length
            self.green_dir_y /= length
    
    def shoot_red_projectile(self):
        """Create a red projectile in the direction the red dot is facing"""
        proj_x = self.red_pos_x
        proj_y = self.red_pos_y
        
        # Set velocity based on direction
        vel_x = self.red_dir_x * PROJECTILE_SPEED
        vel_y = self.red_dir_y * PROJECTILE_SPEED
        
        # Add projectile to list: [x, y, vel_x, vel_y, lifetime, color]
        self.projectiles.append([proj_x, proj_y, vel_x, vel_y, PROJECTILE_LIFETIME, RED_PROJECTILE_COLOR])
    
    def shoot_green_projectile(self):
        """Create a green projectile in the direction the green dot is facing"""
        proj_x = self.green_pos_x
        proj_y = self.green_pos_y
        
        # Set velocity based on direction
        vel_x = self.green_dir_x * PROJECTILE_SPEED
        vel_y = self.green_dir_y * PROJECTILE_SPEED
        
        # Add projectile to list: [x, y, vel_x, vel_y, lifetime, color]
        self.projectiles.append([proj_x, proj_y, vel_x, vel_y, PROJECTILE_LIFETIME, GREEN_PROJECTILE_COLOR])
    
    def update_projectiles(self):
        # New list to store projectiles that should be kept
        projectiles_to_keep = []
        
        for proj in self.projectiles:
            # Unpack projectile data
            proj_x, proj_y, vel_x, vel_y, lifetime, color = proj
            
            # Update position
            proj_x += vel_x
            proj_y += vel_y
            
            # Reduce lifetime
            lifetime -= 1
            
            # Bounce projectiles off walls
            bounced = False
            if proj_x < BORDER_WIDTH or proj_x > PLAY_AREA_WIDTH - BORDER_WIDTH:
                vel_x = -vel_x
                bounced = True
            if proj_y < BORDER_WIDTH or proj_y > PLAY_AREA_HEIGHT - BORDER_WIDTH:
                vel_y = -vel_y
                bounced = True
                
            # Apply boundary restrictions
            proj_x = max(BORDER_WIDTH, min(proj_x, PLAY_AREA_WIDTH - BORDER_WIDTH))
            proj_y = max(BORDER_WIDTH, min(proj_y, PLAY_AREA_HEIGHT - BORDER_WIDTH))
            
            # Check if projectile should be kept (still alive)
            if lifetime > 0:
                # Update projectile data
                projectiles_to_keep.append([proj_x, proj_y, vel_x, vel_y, lifetime, color])
        
        # Replace old list with new list
        self.projectiles = projectiles_to_keep
    
    def check_collisions(self):
        # Create a new list for projectiles that don't collide
        projectiles_to_keep = []
        
        # Flag for score updates
        red_score_increased = False
        green_score_increased = False
        
        # Hit radius for collision detection
        hit_radius = DOT_RADIUS + PROJECTILE_RADIUS
        
        for proj in self.projectiles:
            # Unpack projectile data
            proj_x, proj_y, vel_x, vel_y, lifetime, color = proj
            
            # Calculate distance to dots
            dist_to_red = math.sqrt((proj_x - self.red_pos_x)**2 + (proj_y - self.red_pos_y)**2)
            dist_to_green = math.sqrt((proj_x - self.green_pos_x)**2 + (proj_y - self.green_pos_y)**2)
            
            # Check for collisions
            collision = False
            
            # Red projectile hit green dot
            if color == RED_PROJECTILE_COLOR and dist_to_green < hit_radius:
                self.red_score += 1
                red_score_increased = True
                collision = True
            
            # Green projectile hit red dot
            elif color == GREEN_PROJECTILE_COLOR and dist_to_red < hit_radius:
                self.green_score += 1
                green_score_increased = True
                collision = True
            
            # Keep projectile if no collision
            if not collision:
                projectiles_to_keep.append(proj)
        
        # Replace old list with new list
        self.projectiles = projectiles_to_keep
        
        # Check for win conditions
        if red_score_increased and self.red_score >= 10:
            self.game_paused = True
            self.winner = "Red"
            self.pause_timer = 5 * 60  # 5 seconds at 60fps
        
        if green_score_increased and self.green_score >= 10:
            self.game_paused = True
            self.winner = "Green"
            self.pause_timer = 5 * 60  # 5 seconds at 60fps
    
    def reset_game(self):
        # Reset scores
        self.red_score = 0
        self.green_score = 0
        
        # Reset positions
        self.red_pos_x = PLAY_AREA_WIDTH // 4
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        self.green_pos_x = (PLAY_AREA_WIDTH * 3) // 4
        self.green_pos_y = PLAY_AREA_HEIGHT // 2
        self.green_vel_x = 0
        self.green_vel_y = 0
        self.green_dir_x = -1
        self.green_dir_y = 0
        
        # Clear projectiles
        self.projectiles = []
        
        # Reset cooldowns
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        
        # Reset game state
        self.game_paused = False
        self.winner = None
    
    def draw_play_area(self):
        """Draw the play area with border"""
        # Calculate the play area rectangle (including scaling)
        play_area_rect = pygame.Rect(
            self.offset_x,
            self.offset_y,
            PLAY_AREA_WIDTH * self.scale,
            PLAY_AREA_HEIGHT * self.scale
        )
        
        # Draw the play area background (slightly darker than the main background)
        pygame.draw.rect(self.screen, (10, 10, 10), play_area_rect)
        
        # Draw the border
        border_width = max(1, int(BORDER_WIDTH * self.scale))
        pygame.draw.rect(self.screen, BORDER_COLOR, play_area_rect, border_width)
        
        # Draw grid pattern
        grid_spacing = 100  # Grid line every 100 pixels
        grid_color = (15, 15, 15)  # Very dark gray
        
        # Draw vertical grid lines
        for x in range(0, PLAY_AREA_WIDTH + 1, grid_spacing):
            # Convert to screen coordinates
            start_x, start_y = self.world_to_screen(x, 0)
            end_x, end_y = self.world_to_screen(x, PLAY_AREA_HEIGHT)
            
            pygame.draw.line(
                self.screen,
                grid_color,
                (start_x, start_y),
                (end_x, end_y)
            )
        
        # Draw horizontal grid lines
        for y in range(0, PLAY_AREA_HEIGHT + 1, grid_spacing):
            # Convert to screen coordinates
            start_x, start_y = self.world_to_screen(0, y)
            end_x, end_y = self.world_to_screen(PLAY_AREA_WIDTH, y)
            
            pygame.draw.line(
                self.screen,
                grid_color,
                (start_x, start_y),
                (end_x, end_y)
            )
    
    def draw_dot(self, x, y, color):
        """Draw a dot at the specified position with the given color"""
        # Convert world coordinates to screen coordinates
        screen_x, screen_y = self.world_to_screen(x, y)
        
        # Scale the radius
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw dot with glow effect
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(
            self.screen, 
            glow_color, 
            (screen_x, screen_y), 
            scaled_radius + 3  # Glow
        )
        # Draw main dot
        pygame.draw.circle(
            self.screen, 
            color, 
            (screen_x, screen_y), 
            scaled_radius
        )
        # Draw white glimmer/highlight
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(
            self.screen,
            (255, 255, 255),
            (highlight_x, highlight_y),
            max(1, scaled_radius // 3)
        )
    
    def draw_direction_indicator(self, x, y, dir_x, dir_y, color):
        """Draw a direction indicator at the specified position"""
        # Convert world coordinates to screen coordinates
        screen_x, screen_y = self.world_to_screen(x, y)
        
        # Calculate the arrow endpoint
        arrow_length = int((DOT_RADIUS + 8) * self.scale)
        end_x = int(screen_x + dir_x * arrow_length)
        end_y = int(screen_y + dir_y * arrow_length)
        
        # Draw the line
        line_width = max(1, int(2 * self.scale))
        pygame.draw.line(
            self.screen,
            color,
            (screen_x, screen_y),
            (end_x, end_y),
            line_width
        )
        
        # Draw the arrowhead
        arrow_size = max(3, int(4 * self.scale))
        angle = math.atan2(dir_y, dir_x)
        
        # Calculate arrowhead points
        point1_x = int(end_x - arrow_size * math.cos(angle - math.pi/6))
        point1_y = int(end_y - arrow_size * math.sin(angle - math.pi/6))
        point2_x = int(end_x - arrow_size * math.cos(angle + math.pi/6))
        point2_y = int(end_y - arrow_size * math.sin(angle + math.pi/6))
        
        # Draw arrowhead
        pygame.draw.polygon(
            self.screen,
            color,
            [(end_x, end_y), (point1_x, point1_y), (point2_x, point2_y)]
        )
    
    def draw(self):
        # Clear screen
        self.screen.fill(BACKGROUND_COLOR)
        
        # Draw play area with border
        self.draw_play_area()
        
        # Draw all projectiles
        for proj in self.projectiles:
            # Convert world coordinates to screen coordinates
            screen_x, screen_y = self.world_to_screen(proj[0], proj[1])
            
            # Scale the radius
            scaled_radius = max(1, int(PROJECTILE_RADIUS * self.scale))
                
            pygame.draw.circle(
                self.screen,
                proj[5],  # color
                (screen_x, screen_y),  # position
                scaled_radius
            )
        
        # Draw red dot and its direction indicator
        self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR)
        self.draw_direction_indicator(
            self.red_pos_x, self.red_pos_y, 
            self.red_dir_x, self.red_dir_y, 
            (255, 255, 0)  # Yellow
        )
        
        # Draw green dot and its direction indicator
        self.draw_dot(self.green_pos_x, self.green_pos_y, GREEN_DOT_COLOR)
        self.draw_direction_indicator(
            self.green_pos_x, self.green_pos_y, 
            self.green_dir_x, self.green_dir_y, 
            (255, 255, 0)  # Yellow
        )
        
        # Draw scores
        red_score_text = f"Red: {self.red_score}"
        green_score_text = f"Green: {self.green_score}"
        
        red_score_surf = self.score_font.render(red_score_text, True, RED_DOT_COLOR)
        green_score_surf = self.score_font.render(green_score_text, True, GREEN_DOT_COLOR)
        
        # Position scores in top corners
        self.screen.blit(red_score_surf, (20, 20))
        self.screen.blit(green_score_surf, (self.actual_width - green_score_surf.get_width() - 20, 20))
        
        # Draw game controls text
        controls_text = "Red: WASD + G (Q/E to rotate) | Green: Arrows + 0 (./. to rotate) | F3: Debug | ESC: Exit"
        controls_surf = self.debug_font.render(controls_text, True, (200, 200, 200))
        self.screen.blit(controls_surf, (self.actual_width // 2 - controls_surf.get_width() // 2, 20))
        
        # Draw win message if game is paused due to win
        if self.game_paused and self.winner:
            win_text = f"{self.winner} Wins!"
            win_surf = self.title_font.render(win_text, True, (255, 255, 255))
            
            # Center the text
            win_x = (self.actual_width - win_surf.get_width()) // 2
            win_y = (self.actual_height - win_surf.get_height()) // 2
            
            # Draw a semi-transparent background
            bg_rect = pygame.Rect(
                win_x - 20, 
                win_y - 20, 
                win_surf.get_width() + 40, 
                win_surf.get_height() + 40
            )
            bg_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surf.fill((0, 0, 0, 180))  # Black with 70% opacity
            self.screen.blit(bg_surf, bg_rect.topleft)
            
            # Draw the text
            self.screen.blit(win_surf, (win_x, win_y))
        
        # Draw debug info
        if self.debug_mode:
            # Calculate distances and relative positions
            distance = math.sqrt((self.red_pos_x - self.green_pos_x)**2 + (self.red_pos_y - self.green_pos_y)**2)
            
            debug_info = [
                f"Screen Size: {self.actual_width}x{self.actual_height}",
                f"Scale Factor: {self.scale:.3f}",
                f"Play Area: {PLAY_AREA_WIDTH}x{PLAY_AREA_HEIGHT}",
                f"Red Pos: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
                f"Red Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
                f"Green Pos: ({self.green_pos_x:.1f}, {self.green_pos_y:.1f})",
                f"Green Velocity: ({self.green_vel_x:.1f}, {self.green_vel_y:.1f})",
                f"Distance between dots: {distance:.1f}",
                f"Projectiles: {len(self.projectiles)}"
            ]
            
            for i, text in enumerate(debug_info):
                debug_surf =self.debug_font.render(text, True, (255, 255, 255))
                self.screen.blit(debug_surf, (20, 70 + i * 30))  # Positioned below score
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            # Handle input and movement
            running = self.handle_input()
            
            # Update game state if not paused
            if not self.game_paused:
                self.update_projectiles()
                self.check_collisions()
            else:
                # Handle win pause timer
                self.pause_timer -= 1
                if self.pause_timer <= 0:
                    self.reset_game()
            
            # Draw everything
            self.draw()
            
            # Cap the frame rate
            self.clock.tick(60)
        
        # Quit the game
        pygame.quit()

def main():
    try:
        game = DotGame()
        game.run()
    except Exception as e:
        # Print any error that occurs
        print(f"Error: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()
def run_demo():
    main()  # or whatever starts your demo

if __name__ == "__main__":
    run_demo()
