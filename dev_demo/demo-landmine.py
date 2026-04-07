#!/usr/bin/env python3
"""
Landmine Demo - Simple Foundation
Built on base_original.py foundation - red dot player with static landmine
"""

import pygame
import sys
import math

# Initialize Pygame
pygame.init()

# Screen Settings (from base_original.py - PRESERVED)
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
BACKGROUND_COLOR = (0, 0, 0)  # Black background
BORDER_COLOR = (50, 50, 50)   # Gray border
BORDER_WIDTH = 6              # Visible border width

# Play Area Settings - this will be visible on screen (from base_original.py - PRESERVED)
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40  # Slightly smaller than screen to allow for border
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings (from base_original.py - PRESERVED)
DOT_RADIUS = 8  # Smaller dots for better scale in the larger room
RED_DOT_COLOR = (255, 0, 0)  # Bright red
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Landmine Settings
LANDMINE_SIZE = 20
LANDMINE_COLOR = (255, 255, 0)  # Bright yellow for high visibility
LANDMINE_OUTLINE_COLOR = (255, 165, 0)  # Orange outline
LANDMINE_OUTLINE_WIDTH = 3
DEATH_DISTANCE = 30.0  # Death trigger distance

# Health Bar Settings
HEALTH_BAR_WIDTH = 40
HEALTH_BAR_HEIGHT = 6
HEALTH_BAR_OFFSET_Y = 20  # Distance above player
HEALTH_COLOR_FULL = (0, 255, 0)  # Green when alive
HEALTH_COLOR_EMPTY = (255, 0, 0)  # Red when dead
HEALTH_BAR_OUTLINE = (255, 255, 255)  # White outline

class Landmine:
    """Simple landmine object - static for now"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = LANDMINE_SIZE
        self.active = True
        
    def draw(self, screen, world_to_screen_func, scale):
        """Draw the landmine"""
        if not self.active:
            return
            
        screen_x, screen_y = world_to_screen_func(self.x, self.y)
        scaled_size = max(4, int(self.size * scale))
        
        # Draw landmine as a square with outline for high visibility
        landmine_rect = pygame.Rect(
            screen_x - scaled_size // 2,
            screen_y - scaled_size // 2,
            scaled_size,
            scaled_size
        )
        
        # Draw filled square
        pygame.draw.rect(screen, LANDMINE_COLOR, landmine_rect)
        
        # Draw outline
        outline_width = max(1, int(LANDMINE_OUTLINE_WIDTH * scale))
        pygame.draw.rect(screen, LANDMINE_OUTLINE_COLOR, landmine_rect, outline_width)
        
        # Draw center dot for extra visibility
        center_size = max(2, scaled_size // 4)
        pygame.draw.circle(screen, (255, 0, 0), (screen_x, screen_y), center_size)

class LandmineDemoGame:
    """Simple Landmine Demo - Foundation for testing"""
    
    def __init__(self):
        # Set up the display (from base_original.py)
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Landmine Demo - Simple Foundation")
        
        # Calculate scaling (from base_original.py)
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2

        # Load fonts (from base_original.py)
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

        # Single player starting position - left side of play area
        self.red_pos_x = PLAY_AREA_WIDTH // 4
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        # Player health system
        self.player_health = 1  # Binary health system (1 = alive, 0 = dead)
        self.is_dead = False
        self.death_message_displayed = False
        
        # Create single landmine in center of screen
        center_x = PLAY_AREA_WIDTH // 2
        center_y = PLAY_AREA_HEIGHT // 2
        self.landmine = Landmine(center_x, center_y)
        
        # Debug mode
        self.debug_mode = False
        self.f3_was_pressed = False
        
        # Clock for controlling frame rate (from base_original.py)
        self.clock = pygame.time.Clock()
    
    def reset_game(self):
        """Reset all game state to initial conditions"""
        # Reset player position
        self.red_pos_x = PLAY_AREA_WIDTH // 4
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        # Reset health and death state
        self.player_health = 1
        self.is_dead = False
        self.death_message_displayed = False
    
    def check_landmine_collision(self):
        """Check if player is within death distance of landmine"""
        if self.is_dead:
            return

        # Calculate distance to landmine
        distance = math.sqrt((self.red_pos_x - self.landmine.x)**2 + (self.red_pos_y - self.landmine.y)**2)

        # Check if within death distance
        if distance <= DEATH_DISTANCE:
            self.player_health = 0
            self.is_dead = True
            self.death_message_displayed = True

    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates with proper scaling"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def handle_input(self):
        """Handle input for demo"""
        keys = pygame.key.get_pressed()
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        # Handle death screen input
        if self.is_dead:
            if keys[pygame.K_SPACE]:
                self.reset_game()
            return True
        
        # Toggle debug mode with F3
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.debug_mode = not self.debug_mode
        self.f3_was_pressed = f3_is_pressed
        
        # Movement (only if alive)
        red_accel_x = 0
        red_accel_y = 0
        
        # WASD Movement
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
        self.red_vel_y += red_accel_y
        
        # Apply friction
        if red_accel_x == 0 and red_accel_y == 0:
            self.red_vel_x *= 0.9
            self.red_vel_y *= 0.9
        
        # Limit maximum speed
        red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
        if red_speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor
        
        # Apply velocity to position
        self.red_pos_x += self.red_vel_x
        self.red_pos_y += self.red_vel_y
        
        # Boundary checking (from base_original.py)
        if self.red_pos_x < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_x = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7
        elif self.red_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_x = -self.red_vel_x * 0.7
            
        if self.red_pos_y < DOT_RADIUS + BORDER_WIDTH:
            self.red_pos_y = DOT_RADIUS + BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7
        elif self.red_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
            self.red_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
            self.red_vel_y = -self.red_vel_y * 0.7
        
        # Update direction based on movement
        if red_speed > 0.5:
            length = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
            if length > 0:
                self.red_dir_x = self.red_vel_x / length
                self.red_dir_y = self.red_vel_y / length
        
        # Check for landmine collision
        self.check_landmine_collision()
        
        return True
    
    def draw_health_bar_hologram(self, x, y):
        """Draw holographic health bar floating above player"""
        # Calculate screen position for health bar above player
        screen_x, screen_y = self.world_to_screen(x, y)
        
        # Position health bar above player
        bar_x = screen_x - int(HEALTH_BAR_WIDTH * self.scale) // 2
        bar_y = screen_y - int((DOT_RADIUS + HEALTH_BAR_OFFSET_Y) * self.scale)
        bar_width = int(HEALTH_BAR_WIDTH * self.scale)
        bar_height = int(HEALTH_BAR_HEIGHT * self.scale)
        
        # Create holographic effect with transparency
        health_surface = pygame.Surface((bar_width + 4, bar_height + 4), pygame.SRCALPHA)
        
        # Draw health bar outline
        outline_rect = pygame.Rect(1, 1, bar_width + 2, bar_height + 2)
        pygame.draw.rect(health_surface, HEALTH_BAR_OUTLINE, outline_rect, 1)
        
        # Draw health bar fill
        fill_rect = pygame.Rect(2, 2, bar_width, bar_height)
        health_color = HEALTH_COLOR_FULL if self.player_health > 0 else HEALTH_COLOR_EMPTY
        
        # Fill based on health percentage (in our case, binary)
        if self.player_health > 0:
            pygame.draw.rect(health_surface, health_color, fill_rect)
        else:
            # Show empty/red bar when dead
            pygame.draw.rect(health_surface, HEALTH_COLOR_EMPTY, fill_rect)
        
        # Apply holographic transparency
        health_surface.set_alpha(200)  # Semi-transparent for hologram effect
        
        # Blit to main screen
        self.screen.blit(health_surface, (bar_x - 2, bar_y - 2))
    
    def draw_screen_health_display(self):
        """Draw health display on top of screen"""
        health_text = f"Health: {self.player_health}"
        health_color = HEALTH_COLOR_FULL if self.player_health > 0 else HEALTH_COLOR_EMPTY
        
        health_surf = self.debug_font.render(health_text, True, health_color)
        self.screen.blit(health_surf, (20, 120))  # Top-left area below other UI
    
    def draw_death_screen(self):
        """Draw death message and instructions"""
        if not self.is_dead:
            return
        
        # Draw semi-transparent overlay
        overlay = pygame.Surface((self.actual_width, self.actual_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))  # Black with transparency
        self.screen.blit(overlay, (0, 0))
        
        # Draw DEAD message at top
        dead_text = "DEAD"
        dead_surf = self.title_font.render(dead_text, True, (255, 0, 0))
        dead_x = (self.actual_width - dead_surf.get_width()) // 2
        self.screen.blit(dead_surf, (dead_x, 50))
        
        # Draw reset instructions
        reset_text = "Press SPACE to reset"
        reset_surf = self.score_font.render(reset_text, True, (255, 255, 255))
        reset_x = (self.actual_width - reset_surf.get_width()) // 2
        reset_y = self.actual_height // 2
        self.screen.blit(reset_surf, (reset_x, reset_y))
    
    def draw_play_area(self):
        """Draw play area with border and grid"""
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
    
    def draw_dot(self, x, y, color):
        """Draw player dot"""
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw dot with glow effect
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (highlight_x, highlight_y), max(1, scaled_radius // 3))
    
    def draw_direction_indicator(self, x, y, dir_x, dir_y, color):
        """Draw direction indicator"""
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
        """Draw debug information"""
        if not self.debug_mode:
            return
        
        debug_info = [
            "=== LANDMINE DEMO DEBUG ===",
            f"FPS: {self.clock.get_fps():.1f}",
            f"Player: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
            f"Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
            f"Player Health: {self.player_health}",
            f"Is Dead: {self.is_dead}",
            f"Death Distance Trigger: {DEATH_DISTANCE}",
            "",
            "=== LANDMINE STATUS ===",
            f"Position: ({self.landmine.x}, {self.landmine.y})",
            f"Active: {self.landmine.active}",
            f"Size: {self.landmine.size}",
            "",
            "=== DISTANCE ===",
            f"Distance to landmine: {math.sqrt((self.red_pos_x - self.landmine.x)**2 + (self.red_pos_y - self.landmine.y)**2):.1f}",
            "",
            "=== CONTROLS ===",
            "WASD: Move Player",
            "F3: Toggle Debug",
            "ESC: Exit"
        ]
        
        # Draw debug info in top-right corner
        start_x = self.actual_width - 350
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
        """Draw user interface"""
        # Title
        title_text = "Landmine Demo - Simple Foundation"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        
        # Instructions
        instructions = [
            "WASD: Move Red Dot | F3: Debug Info | ESC: Exit",
            "Simple foundation - landmine does nothing yet"
        ]
        
        for i, instruction in enumerate(instructions):
            instruction_surf = self.debug_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(instruction_surf, (self.actual_width // 2 - instruction_surf.get_width() // 2, 60 + i * 30))
    
    def draw(self):
        """Main draw method"""
        self.screen.fill(BACKGROUND_COLOR)
        
        self.draw_play_area()
        
        # Draw landmine
        self.landmine.draw(self.screen, self.world_to_screen, self.scale)
        
        # Draw player (only if alive)
        if not self.is_dead:
            self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR)
            self.draw_direction_indicator(self.red_pos_x, self.red_pos_y, self.red_dir_x, self.red_dir_y, (255, 255, 0))
            
            # Draw holographic health bar above player
            self.draw_health_bar_hologram(self.red_pos_x, self.red_pos_y)
        
        # Draw screen health display
        self.draw_screen_health_display()
        
        self.draw_ui()
        self.draw_debug_info()
        
        # Draw death screen overlay if dead
        self.draw_death_screen()
        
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
        print("🎮 Landmine Demo - Simple Foundation! ✨")
        print("")
        print("FOCUS: Basic foundation with red dot player and static landmine")
        print("")
        print("FEATURES:")
        print("- Single red dot player with WASD movement")
        print("- One static landmine in center of screen")
        print("- Highly visible yellow landmine for testing")
        print("- Debug information (F3)")
        print("- Built on base_original.py foundation")
        print("")
        print("CONTROLS:")
        print("WASD: Move red dot | F3: Debug | ESC: Exit")
        print("")
        print("CURRENT STATUS:")
        print("- Landmine does nothing yet (static placeholder)")
        print("- Ready for explosion physics implementation")
        print("- Foundation for maze integration")
        print("")
        print("Starting landmine demo...")
        
        game = LandmineDemoGame()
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
