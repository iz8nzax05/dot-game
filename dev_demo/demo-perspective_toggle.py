#!/usr/bin/env python3
"""
Perspective Toggle Demo - Switch between top-down and side-view perspectives
Built on base_original.py foundation with gravity physics in side-view mode
"""

import pygame
import sys
import math
import random

# Initialize Pygame
pygame.init()

# Screen Settings (from base_original.py - PRESERVED)
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
BACKGROUND_COLOR = (0, 0, 0)  # Black background
BORDER_COLOR = (50, 50, 50)   # Gray border
BORDER_WIDTH = 6              # Visible border width

# Play Area Settings
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings
DOT_RADIUS = 8
RED_DOT_COLOR = (255, 0, 0)
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Gravity Settings for Side View
GRAVITY = 0.5
JUMP_VELOCITY = -15
GROUND_LEVEL = PLAY_AREA_HEIGHT - BORDER_WIDTH - DOT_RADIUS

class PerspectiveToggleDemo:
    """Perspective Toggle Demo - Top-down and Side-view modes"""
    
    def __init__(self):
        # Set up the display
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Perspective Toggle Demo")
        
        # Calculate scaling
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2

        # Load fonts
        try:
            self.score_font = pygame.font.SysFont("consolas", int(36 * self.scale))
            self.title_font = pygame.font.SysFont("consolas", int(72 * self.scale))
            self.debug_font = pygame.font.SysFont("consolas", int(24 * self.scale))
            self.small_font = pygame.font.SysFont("consolas", int(18 * self.scale))
        except:
            self.score_font = pygame.font.Font(None, int(36 * self.scale))
            self.title_font = pygame.font.Font(None, int(72 * self.scale))
            self.debug_font = pygame.font.Font(None, int(24 * self.scale))
            self.small_font = pygame.font.Font(None, int(18 * self.scale))

        # Player starting position - center of play area
        self.red_pos_x = PLAY_AREA_WIDTH // 2
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        # Perspective toggle state
        self.side_view_mode = False
        self.space_was_pressed = False
        
        # Ground detection for jumping
        self.on_ground = False
        
        # Debug mode
        self.debug_mode = True  # Enable by default for this demo
        self.f3_was_pressed = False
        
        # Clock
        self.clock = pygame.time.Clock()
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def handle_input(self):
        """Handle input with perspective toggle"""
        keys = pygame.key.get_pressed()
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        # Toggle perspective with spacebar
        if keys[pygame.K_SPACE] and not self.space_was_pressed:
            self.side_view_mode = not self.side_view_mode
            # Reset vertical velocity when switching to top-down to prevent drifting
            if not self.side_view_mode:
                self.red_vel_y = 0
        self.space_was_pressed = keys[pygame.K_SPACE]
        
        # Toggle debug mode with F3
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.debug_mode = not self.debug_mode
        self.f3_was_pressed = f3_is_pressed
        
        # Initialize acceleration
        red_accel_x = 0
        red_accel_y = 0
        
        if self.side_view_mode:
            # Side-view controls
            if keys[pygame.K_a]:
                red_accel_x = -0.5
            if keys[pygame.K_d]:
                red_accel_x = 0.5
            
            # Jump only if on the ground
            if keys[pygame.K_w] and self.on_ground:
                self.red_vel_y = JUMP_VELOCITY
                self.on_ground = False
                
            # Apply gravity regardless of input
            self.red_vel_y += GRAVITY
        else:
            # Top-down controls (WASD)
            if keys[pygame.K_w]:
                red_accel_y = -0.5
            if keys[pygame.K_s]:
                red_accel_y = 0.5
            if keys[pygame.K_a]:
                red_accel_x = -0.5
            if keys[pygame.K_d]:
                red_accel_x = 0.5
        
        # Apply acceleration and movement
        self.red_vel_x += red_accel_x
        if not self.side_view_mode:  # Only apply Y acceleration in top-down mode
            self.red_vel_y += red_accel_y
        
        # Apply friction when no acceleration
        if red_accel_x == 0:
            self.red_vel_x *= 0.9
        if not self.side_view_mode and red_accel_y == 0:
            self.red_vel_y *= 0.9
        
        # Limit maximum speed for X direction always
        if abs(self.red_vel_x) > DOT_MAX_SPEED:
            self.red_vel_x = math.copysign(DOT_MAX_SPEED, self.red_vel_x)
            
        # Limit maximum speed for Y direction in top-down mode only
        if not self.side_view_mode and abs(self.red_vel_y) > DOT_MAX_SPEED:
            self.red_vel_y = math.copysign(DOT_MAX_SPEED, self.red_vel_y)
        
        # Track previous position for collision detection
        prev_pos_x = self.red_pos_x
        prev_pos_y = self.red_pos_y
        
        # Apply velocity to position
        self.red_pos_x += self.red_vel_x
        self.red_pos_y += self.red_vel_y
        
        # Special side-view ground collision
        if self.side_view_mode:
            if self.red_pos_y >= GROUND_LEVEL:
                # Bounce with energy loss if hitting with speed
                if self.red_vel_y > 3:
                    self.red_vel_y = -self.red_vel_y * 0.5  # Bounce coefficient
                    self.red_pos_y = GROUND_LEVEL  # Prevent sinking
                else:
                    # Just stop if low velocity
                    self.red_vel_y = 0
                    self.red_pos_y = GROUND_LEVEL
                    self.on_ground = True
            else:
                self.on_ground = False
        
        # Standard boundary checking
        if self.red_pos_x < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_x = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7  # Bounce with energy loss
        elif self.red_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7
        
        # Top boundary checking - only in side view or top down
        if self.red_pos_y < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_y = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7 if not self.side_view_mode else 0
        
        # Bottom boundary only needed in top-down mode, as side-view has special ground handling
        if not self.side_view_mode and self.red_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7
        
        # Update direction based on movement
        if not self.side_view_mode:  # Only update direction in top-down mode
            red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
            if red_speed > 0.5:
                length = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
                if length > 0:
                    self.red_dir_x = self.red_vel_x / length
                    self.red_dir_y = self.red_vel_y / length
        else:
            # In side view, direction always points in movement direction
            if abs(self.red_vel_x) > 0.5:
                self.red_dir_x = 1 if self.red_vel_x > 0 else -1
                self.red_dir_y = 0
        
        return True
    
    def draw_play_area(self):
        """Draw play area with border and ground highlight in side view"""
        play_area_rect = pygame.Rect(
            self.offset_x,
            self.offset_y,
            PLAY_AREA_WIDTH * self.scale,
            PLAY_AREA_HEIGHT * self.scale
        )
        
        pygame.draw.rect(self.screen, (10, 10, 10), play_area_rect)
        border_width = max(1, int(BORDER_WIDTH * self.scale))
        pygame.draw.rect(self.screen, BORDER_COLOR, play_area_rect, border_width)
        
        # Draw grid
        grid_spacing = 100
        grid_color = (15, 15, 15)
        
        for x in range(0, PLAY_AREA_WIDTH + 1, grid_spacing):
            start_x, start_y = self.world_to_screen(x, 0)
            end_x, end_y = self.world_to_screen(x, PLAY_AREA_HEIGHT)
            pygame.draw.line(self.screen, grid_color, (start_x, start_y), (end_x, end_y))
        
        for y in range(0, PLAY_AREA_HEIGHT + 1, grid_spacing):
            start_x, start_y = self.world_to_screen(0, y)
            end_x, end_y = self.world_to_screen(PLAY_AREA_WIDTH, y)
            pygame.draw.line(self.screen, grid_color, (start_x, start_y), (end_x, end_y))
        
        # Draw ground highlight in side view mode
        if self.side_view_mode:
            ground_y = self.world_to_screen(0, GROUND_LEVEL)[1]
            ground_width = int(PLAY_AREA_WIDTH * self.scale)
            ground_height = int(3 * self.scale)
            ground_rect = pygame.Rect(self.offset_x, ground_y, ground_width, ground_height)
            ground_color = (30, 120, 30)  # Greenish for ground
            pygame.draw.rect(self.screen, ground_color, ground_rect)
    
    def draw_dot(self, x, y, color):
        """Draw player dot with glow effect"""
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw dot with glow effect
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        
        # Draw white highlight
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (highlight_x, highlight_y), max(1, scaled_radius // 3))
    
    def draw_direction_indicator(self, x, y, dir_x, dir_y, color):
        """Draw direction indicator arrow"""
        screen_x, screen_y = self.world_to_screen(x, y)
        arrow_length = int((DOT_RADIUS + 8) * self.scale)
        end_x = int(screen_x + dir_x * arrow_length)
        end_y = int(screen_y + dir_y * arrow_length)
        
        line_width = max(1, int(2 * self.scale))
        pygame.draw.line(self.screen, color, (screen_x, screen_y), (end_x, end_y), line_width)
        
        arrow_size = max(3, int(4 * self.scale))
        angle = math.atan2(dir_y, dir_x)
        
        point1_x = int(end_x - arrow_size * math.cos(angle - math.pi/6))
        point1_y = int(end_y - arrow_size * math.sin(angle - math.pi/6))
        point2_x = int(end_x - arrow_size * math.cos(angle + math.pi/6))
        point2_y = int(end_y - arrow_size * math.sin(angle + math.pi/6))
        
        pygame.draw.polygon(self.screen, color, [(end_x, end_y), (point1_x, point1_y), (point2_x, point2_y)])
    
    def draw_debug_info(self):
        """Draw debug information if debug mode is enabled"""
        if not self.debug_mode:
            return
        
        debug_info = [
            "=== PERSPECTIVE TOGGLE DEMO ===",
            f"Current Mode: {'Side View' if self.side_view_mode else 'Top Down'}",
            f"Player Position: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
            f"Player Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
            f"On Ground: {self.on_ground}",
            "",
            "=== CONTROLS ===",
            "SPACE: Toggle Perspective",
            f"Top-Down Mode: WASD to move in all directions",
            f"Side View Mode: A/D to move left/right, W to jump",
            "F3: Toggle Debug Info",
            "ESC: Exit"
        ]
        
        # Draw debug info in top-right corner
        start_x = self.actual_width - 400
        start_y = 20
        
        for i, text in enumerate(debug_info):
            if text.startswith("==="):
                color = (255, 255, 0)  # Yellow headers
            elif text == "":
                continue
            else:
                color = (255, 255, 255)  # White text
            
            debug_surf = self.small_font.render(text, True, color)
            self.screen.blit(debug_surf, (start_x, start_y + i * 20))
    
    def draw_ui(self):
        """Draw user interface elements"""
        # Title and mode indicator
        title_text = "PERSPECTIVE TOGGLE DEMO"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        
        # Current mode indicator
        mode_text = f"Current Mode: {'SIDE VIEW' if self.side_view_mode else 'TOP DOWN'}"
        mode_color = (100, 200, 255) if self.side_view_mode else (255, 200, 100)
        mode_surf = self.debug_font.render(mode_text, True, mode_color)
        self.screen.blit(mode_surf, (self.actual_width // 2 - mode_surf.get_width() // 2, 60))
        
        # Controls reminder
        controls_text = "Press SPACE to toggle perspective | WASD to move | ESC to exit"
        controls_surf = self.debug_font.render(controls_text, True, (200, 200, 200))
        self.screen.blit(controls_surf, (self.actual_width // 2 - controls_surf.get_width() // 2, 90))
    
    def draw(self):
        """Main draw method"""
        self.screen.fill(BACKGROUND_COLOR)
        
        self.draw_play_area()
        
        # Draw player
        self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR)
        self.draw_direction_indicator(self.red_pos_x, self.red_pos_y, self.red_dir_x, self.red_dir_y, (255, 255, 0))
        
        self.draw_ui()
        self.draw_debug_info()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            running = self.handle_input()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

def main():
    """Main function"""
    try:
        print("🎮 Perspective Toggle Demo - Switch between top-down and side-view! ✨")
        print("")
        print("FOCUS: Demonstrate perspective toggling with gravity physics")
        print("")
        print("FEATURES:")
        print("- Toggle between top-down and side-view with SPACE")
        print("- Top-down mode: WASD movement in all directions")
        print("- Side-view mode: A/D movement with W to jump")
        print("- Realistic gravity and bounce physics in side-view")
        print("- Visual ground indicator in side-view mode")
        print("- Comprehensive debug information (F3)")
        print("")
        print("CONTROLS:")
        print("SPACE: Toggle perspective | WASD: Move | F3: Debug | ESC: Exit")
        print("")
        print("Starting perspective toggle demo...")
        
        game = PerspectiveToggleDemo()
        game.run()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()
def run_demo():
    main()  # or whatever starts your demo

if __name__ == "__main__":
    run_demo()
