#!/usr/bin/env python3
"""
Training Ground Demo - 12 Room System
Built on base_original.py foundation - comprehensive training facility with full room loop
"""

import pygame
import sys
import math
import time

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

# Holographic Room Number Settings
HOLOGRAM_COLOR = (0, 255, 255)  # Cyan holographic effect
HOLOGRAM_ALPHA = 150  # Semi-transparent
HOLOGRAM_PULSE_SPEED = 0.05

# Door Settings
DOOR_COLOR = (0, 255, 0)  # Green door
BLUE_DOOR_COLOR = (0, 100, 255)  # Blue special door
DOOR_WIDTH = DOT_RADIUS  # Half a dot thick
DOOR_HEIGHT = DOT_RADIUS * 8  # 4 dots tall

class TrainingGroundGame:
    """Training Ground Demo - 12 Room System"""
    
    def __init__(self):
        # Set up the display
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Training Ground Demo - 12 Room System")
        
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
            self.hologram_font = pygame.font.SysFont("consolas", int(120 * self.scale), bold=True)
            self.door_text_font = pygame.font.SysFont("consolas", int(24 * self.scale), bold=True)
        except:
            self.score_font = pygame.font.Font(None, int(36 * self.scale))
            self.title_font = pygame.font.Font(None, int(72 * self.scale))
            self.debug_font = pygame.font.Font(None, int(24 * self.scale))
            self.small_font = pygame.font.Font(None, int(18 * self.scale))
            self.hologram_font = pygame.font.Font(None, int(120 * self.scale))
            self.door_text_font = pygame.font.Font(None, int(24 * self.scale))

        # Current room
        self.current_room = 1
        
        # Generate complete 12-room door system
        self.doors = self.generate_door_system()

        # Player starting position - Room 1 default
        self.red_pos_x = 100
        self.red_pos_y = 520
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        # Holographic effect timing
        self.hologram_pulse_timer = 0
        
        # Debug mode
        self.debug_mode = False
        self.f3_was_pressed = False
        
        # Speed toggle for debug testing
        self.speed_boost_active = False
        self.speed_multiplier = 5.0
        
        # Clock
        self.clock = pygame.time.Clock()
    
    def generate_door_system(self):
        """Generate comprehensive door system for all 12 rooms"""
        doors = {}
        
        for room_num in range(1, 13):
            doors[room_num] = {}
            
            if room_num == 1:
                # Room 1: Only door to Room 2 (bottom-right)
                doors[room_num]['next'] = {
                    'x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH,
                    'y': PLAY_AREA_HEIGHT - BORDER_WIDTH - DOOR_HEIGHT,
                    'width': DOOR_WIDTH,
                    'height': DOOR_HEIGHT,
                    'destination': 2,
                    'spawn_x': BORDER_WIDTH + DOOR_WIDTH + DOT_RADIUS + 10,
                    'spawn_y': PLAY_AREA_HEIGHT - BORDER_WIDTH - (DOOR_HEIGHT // 2),
                    'color': DOOR_COLOR,
                    'label': None
                }
                
            elif room_num == 12:
                # Room 12: Door to Room 11 (bottom-left) + Blue door to Room 1 (bottom-right)
                doors[room_num]['prev'] = {
                    'x': BORDER_WIDTH,
                    'y': PLAY_AREA_HEIGHT - BORDER_WIDTH - DOOR_HEIGHT,
                    'width': DOOR_WIDTH,
                    'height': DOOR_HEIGHT,
                    'destination': 11,
                    'spawn_x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH - DOT_RADIUS - 10,
                    'spawn_y': PLAY_AREA_HEIGHT - BORDER_WIDTH - (DOOR_HEIGHT // 2),
                    'color': DOOR_COLOR,
                    'label': None
                }
                doors[room_num]['blue'] = {
                    'x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH,
                    'y': PLAY_AREA_HEIGHT - BORDER_WIDTH - DOOR_HEIGHT,
                    'width': DOOR_WIDTH,
                    'height': DOOR_HEIGHT,
                    'destination': 1,
                    'spawn_x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH - DOT_RADIUS - 10,  # Near the door in Room 1
                    'spawn_y': PLAY_AREA_HEIGHT - BORDER_WIDTH - (DOOR_HEIGHT // 2),
                    'color': BLUE_DOOR_COLOR,
                    'label': "Level 1"
                }
                
            else:
                # Rooms 2-11: Door to previous room (bottom-left) + Door to next room (bottom-right)
                doors[room_num]['prev'] = {
                    'x': BORDER_WIDTH,
                    'y': PLAY_AREA_HEIGHT - BORDER_WIDTH - DOOR_HEIGHT,
                    'width': DOOR_WIDTH,
                    'height': DOOR_HEIGHT,
                    'destination': room_num - 1,
                    'spawn_x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH - DOT_RADIUS - 10,
                    'spawn_y': PLAY_AREA_HEIGHT - BORDER_WIDTH - (DOOR_HEIGHT // 2),
                    'color': DOOR_COLOR,
                    'label': None
                }
                doors[room_num]['next'] = {
                    'x': PLAY_AREA_WIDTH - BORDER_WIDTH - DOOR_WIDTH,
                    'y': PLAY_AREA_HEIGHT - BORDER_WIDTH - DOOR_HEIGHT,
                    'width': DOOR_WIDTH,
                    'height': DOOR_HEIGHT,
                    'destination': room_num + 1,
                    'spawn_x': BORDER_WIDTH + DOOR_WIDTH + DOT_RADIUS + 10,
                    'spawn_y': PLAY_AREA_HEIGHT - BORDER_WIDTH - (DOOR_HEIGHT // 2),
                    'color': DOOR_COLOR,
                    'label': None
                }
        
        return doors
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def handle_input(self):
        """Handle input for red dot movement"""
        keys = pygame.key.get_pressed()
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        # Toggle debug mode with F3
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.debug_mode = not self.debug_mode
        self.f3_was_pressed = f3_is_pressed
        
        # Red dot movement - WASD controls
        red_accel_x = 0
        red_accel_y = 0
        
        if keys[pygame.K_w]:
            red_accel_y = -0.5
        if keys[pygame.K_s]:
            red_accel_y = 0.5
        if keys[pygame.K_a]:
            red_accel_x = -0.5
        if keys[pygame.K_d]:
            red_accel_x = 0.5
        
        # Apply acceleration and movement (with speed boost if active)
        movement_multiplier = self.speed_multiplier if self.speed_boost_active else 1.0
        self.red_vel_x += red_accel_x * movement_multiplier
        self.red_vel_y += red_accel_y * movement_multiplier
        
        # Apply friction
        if red_accel_x == 0 and red_accel_y == 0:
            self.red_vel_x *= 0.9
            self.red_vel_y *= 0.9
        
        # Limit maximum speed (with speed boost consideration)
        max_speed = DOT_MAX_SPEED * movement_multiplier
        red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
        if red_speed > max_speed:
            scale_factor = max_speed / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor
        
        # Apply velocity to position
        self.red_pos_x += self.red_vel_x
        self.red_pos_y += self.red_vel_y
        
        # Boundary checking with bouncing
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
        
        # Check for door collisions
        door_collision = self.check_door_collision()
        if door_collision:
            self.transition_to_room(door_collision['destination'], 
                                   door_collision['spawn_x'], 
                                   door_collision['spawn_y'])
        
        return True
    
    def check_door_collision(self):
        """Check if player is colliding with any door in current room"""
        if self.current_room not in self.doors:
            return None
        
        player_rect = pygame.Rect(self.red_pos_x - DOT_RADIUS, self.red_pos_y - DOT_RADIUS, 
                                 DOT_RADIUS * 2, DOT_RADIUS * 2)
        
        for door_id, door in self.doors[self.current_room].items():
            door_rect = pygame.Rect(door['x'], door['y'], door['width'], door['height'])
            if player_rect.colliderect(door_rect):
                return door
        return None
    
    def transition_to_room(self, room_number, spawn_x, spawn_y):
        """Handles room transition and player spawn position"""
        print(f"Transitioning to room {room_number} at ({spawn_x}, {spawn_y})")
        self.current_room = room_number
        self.red_pos_x = spawn_x
        self.red_pos_y = spawn_y
        self.red_vel_x = 0
        self.red_vel_y = 0
    
    def handle_mouse_input(self, event):
        """Handle mouse clicks for debug speed toggle"""
        if not self.debug_mode:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # Left click
            mouse_x, mouse_y = event.pos
            
            # Check if click is on speed toggle area
            speed_toggle_area = self.get_speed_toggle_rect()
            if speed_toggle_area and speed_toggle_area.collidepoint(mouse_x, mouse_y):
                self.speed_boost_active = not self.speed_boost_active
                print(f"Speed boost {'activated' if self.speed_boost_active else 'deactivated'}: {self.speed_multiplier if self.speed_boost_active else 1.0}x")
    
    def update_hologram_effect(self):
        """Update holographic pulsing effect"""
        self.hologram_pulse_timer += HOLOGRAM_PULSE_SPEED
        if self.hologram_pulse_timer > 2 * math.pi:
            self.hologram_pulse_timer = 0
    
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
    
    def draw_holographic_room_number(self):
        """Draw holographic room number in center (pass-through)"""
        center_x = PLAY_AREA_WIDTH // 2
        center_y = PLAY_AREA_HEIGHT // 2
        screen_x, screen_y = self.world_to_screen(center_x, center_y)
        
        # Calculate pulsing alpha for holographic effect
        pulse_alpha = HOLOGRAM_ALPHA + int(50 * math.sin(self.hologram_pulse_timer * 3))
        pulse_alpha = max(100, min(200, pulse_alpha))
        
        # Create holographic surface with transparency
        room_text = str(self.current_room)
        text_surf = self.hologram_font.render(room_text, True, HOLOGRAM_COLOR)
        text_rect = text_surf.get_rect(center=(screen_x, screen_y))
        
        # Create transparent surface for holographic effect
        hologram_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        hologram_surf.blit(text_surf, (0, 0))
        hologram_surf.set_alpha(pulse_alpha)
        
        # Draw glow effect
        glow_size = int(10 * (1 + 0.3 * math.sin(self.hologram_pulse_timer * 2)))
        glow_surf = pygame.Surface((text_rect.width + glow_size*2, text_rect.height + glow_size*2), pygame.SRCALPHA)
        glow_color = (*HOLOGRAM_COLOR, 30)
        
        # Multiple glow layers for better effect
        for i in range(3):
            glow_text = self.hologram_font.render(room_text, True, glow_color)
            glow_rect = glow_text.get_rect(center=(glow_surf.get_width()//2, glow_surf.get_height()//2))
            glow_surf.blit(glow_text, glow_rect)
        
        # Draw glow first, then main hologram
        self.screen.blit(glow_surf, (text_rect.x - glow_size, text_rect.y - glow_size))
        self.screen.blit(hologram_surf, text_rect)
        
        # Add subtle scanline effect for extra holographic feel
        scanline_y = screen_y + int(30 * math.sin(self.hologram_pulse_timer * 8))
        if text_rect.top <= scanline_y <= text_rect.bottom:
            scanline_surf = pygame.Surface((text_rect.width, 2), pygame.SRCALPHA)
            scanline_color = (*HOLOGRAM_COLOR, 60)
            scanline_surf.fill(scanline_color)
            self.screen.blit(scanline_surf, (text_rect.left, scanline_y))
    
    def draw_door_label(self, door, door_rect):
        """Draw holographic text label above a door"""
        if not door.get('label'):
            return
        
        # Position text above the door
        text_x = door['x'] + door['width'] // 2
        text_y = door['y'] - 30  # 30 pixels above door
        screen_x, screen_y = self.world_to_screen(text_x, text_y)
        
        # Calculate pulsing alpha for holographic effect (same as room numbers)
        pulse_alpha = HOLOGRAM_ALPHA + int(50 * math.sin(self.hologram_pulse_timer * 3))
        pulse_alpha = max(100, min(200, pulse_alpha))
        
        # Create holographic text
        text_surf = self.door_text_font.render(door['label'], True, HOLOGRAM_COLOR)
        text_rect = text_surf.get_rect(center=(screen_x, screen_y))
        
        # Create transparent surface for holographic effect
        hologram_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        hologram_surf.blit(text_surf, (0, 0))
        hologram_surf.set_alpha(pulse_alpha)
        
        # Draw small glow effect
        glow_size = 3
        glow_surf = pygame.Surface((text_rect.width + glow_size*2, text_rect.height + glow_size*2), pygame.SRCALPHA)
        glow_color = (*HOLOGRAM_COLOR, 20)
        
        glow_text = self.door_text_font.render(door['label'], True, glow_color)
        glow_rect = glow_text.get_rect(center=(glow_surf.get_width()//2, glow_surf.get_height()//2))
        glow_surf.blit(glow_text, glow_rect)
        
        # Draw glow first, then main text
        self.screen.blit(glow_surf, (text_rect.x - glow_size, text_rect.y - glow_size))
        self.screen.blit(hologram_surf, text_rect)
    
    def draw_doors(self):
        """Draw all doors in the current room"""
        if self.current_room not in self.doors:
            return
        
        for door_id, door in self.doors[self.current_room].items():
            screen_x, screen_y = self.world_to_screen(door['x'], door['y'])
            screen_width = int(door['width'] * self.scale)
            screen_height = int(door['height'] * self.scale)
            
            door_rect = pygame.Rect(screen_x, screen_y, screen_width, screen_height)
            
            # Draw door with glow effect (color depends on door type)
            door_color = door['color']
            glow_color = (door_color[0]//2, door_color[1]//2, door_color[2]//2)
            border_color = (min(255, door_color[0] + 50), min(255, door_color[1] + 50), min(255, door_color[2] + 50))
            
            glow_rect = door_rect.inflate(4, 4)
            pygame.draw.rect(self.screen, glow_color, glow_rect)
            pygame.draw.rect(self.screen, door_color, door_rect)
            pygame.draw.rect(self.screen, border_color, door_rect, 2)
            
            # Draw label if door has one (for blue door)
            self.draw_door_label(door, door_rect)
    
    def draw_dot(self, x, y, color):
        """Draw red dot with glow effect"""
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw glow
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        
        # Draw main dot
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        
        # Draw highlight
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
        
        # Draw arrowhead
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
            "=== TRAINING GROUND 12-ROOM SYSTEM ===",
            f"FPS: {self.clock.get_fps():.1f}",
            f"Current Room: {self.current_room} / 12",
            f"Player Position: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
            f"Player Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
            f"Hologram Pulse: {self.hologram_pulse_timer:.2f}",
            f"Speed: {'5x BOOST' if self.speed_boost_active else 'Normal'} (Click to toggle)",
            "",
            "=== DOOR SYSTEM ===",
            f"Doors in Room {self.current_room}: {len(self.doors.get(self.current_room, {}))}"
        ]
        
        # Add door position info for current room
        if self.current_room in self.doors:
            for door_id, door in self.doors[self.current_room].items():
                color_name = "Blue" if door['color'] == BLUE_DOOR_COLOR else "Green"
                debug_info.append(f"{color_name} Door: ({door['x']}, {door['y']}) -> Room {door['destination']}")
        
        debug_info.extend([
            "",
            "=== ROOM FEATURES ===",
            "- 12 interconnected training rooms",
            "- Holographic room numbers (pass-through)",
            "- Green doors for normal transitions",
            "- Blue 'Level 1 Door' in Room 12",
            "- Complete facility loop",
            "",
            "=== CONTROLS ===",
            "WASD: Move Red Dot",
            "Walk into doors to change rooms",
            "F3: Toggle Debug",
            "ESC: Exit"
        ])
        
        start_x = self.actual_width - 450
        start_y = 20
        
        for i, text in enumerate(debug_info):
            if text.startswith("==="):
                color = (255, 255, 0)  # Yellow headers
            elif text == "":
                continue
            elif text.startswith("Speed:") and self.speed_boost_active:
                color = (255, 0, 0)  # Red when speed boost is active
            else:
                color = (255, 255, 255)  # White text
            
            debug_surf = self.small_font.render(text, True, color)
            self.screen.blit(debug_surf, (start_x, start_y + i * 20))
    
    def get_room_description(self):
        """Get description for current room"""
        descriptions = {
            1: "Basic Movement Training",
            2: "Empty Training Space",
            3: "Reserved for Target Practice",
            4: "Reserved for AI Combat",
            5: "Reserved for Parkour Challenge",
            6: "Advanced Training Area",
            7: "Skill Development Zone",
            8: "Combat Simulation Room",
            9: "Agility Training Course",
            10: "Master Class Chamber",
            11: "Elite Training Facility",
            12: "Final Challenge Arena"
        }
        return descriptions.get(self.current_room, "Training Room")
    
    def draw_ui(self):
        """Draw user interface"""
        # Dynamic title based on current room
        title_text = f"Training Ground - Room {self.current_room}: {self.get_room_description()}"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        
        # Dynamic instructions based on current room
        if self.current_room == 1:
            instructions = [
                "Welcome to the Training Ground Facility! Use WASD to move.",
                "Walk through holographic room numbers - they won't stop you!",
                "Find the green door to explore 12 interconnected training rooms!"
            ]
        elif self.current_room == 12:
            instructions = [
                "Final Challenge Arena! You've reached the end of the facility.",
                "Use the green door to go back, or find the special blue door...",
                "The blue 'Level 1 Door' will take you back to the beginning!"
            ]
        else:
            instructions = [
                f"Room {self.current_room} of 12 - Continue your training journey!",
                "Green doors connect to adjacent rooms in sequence.",
                "Walk through holographic elements and explore freely."
            ]
        
        for i, instruction in enumerate(instructions):
            instruction_surf = self.debug_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(instruction_surf, (self.actual_width // 2 - instruction_surf.get_width() // 2, 60 + i * 30))
    
    def draw(self):
        """Main draw method"""
        self.screen.fill(BACKGROUND_COLOR)
        
        self.draw_play_area()
        self.draw_doors()
        self.draw_holographic_room_number()
        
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
                else:
                    # Handle mouse clicks for debug speed toggle
                    self.handle_mouse_input(event)
            
            running = self.handle_input()
            self.update_hologram_effect()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

    def get_speed_toggle_rect(self):
        """Returns the rectangle for the speed toggle area in debug panel"""
        # Place it where the "Speed:" debug line is drawn
        start_x = self.actual_width - 450
        # "Speed:" is the 6th line in debug_info (index 6), each line is 20px tall
        start_y = 20 + 6 * 20
        width = 250
        height = 20
        return pygame.Rect(start_x, start_y, width, height)

def main():
    """Main function"""
    try:
        print("🎮 Training Ground Demo - 12 Room Facility System! ✨")
        print("")
        print("FOCUS: Comprehensive 12-room training facility with full loop connectivity")
        print("")
        print("FEATURES:")
        print("- 12 interconnected training rooms (Rooms 1-12)")
        print("- Sequential door system with smart spawn positioning")
        print("- Holographic room numbers in each room center")
        print("- Special blue 'Level 1 Door' in Room 12 for facility loop")
        print("- Crash-resistant door collision system")
        print("- Room-specific descriptions and guidance")
        print("")
        print("DOOR SYSTEM LAYOUT:")
        print("- Room 1: Green door (bottom-right) → Room 2")
        print("- Rooms 2-11: Green doors (bottom-left ← previous, bottom-right → next)")
        print("- Room 12: Green door (bottom-left) → Room 11, Blue door → Room 1")
        print("")
        print("ROOM PROGRESSION:")
        print("Room 1: Basic Movement → Room 2: Empty Space → Room 3: Target Practice")
        print("Room 4: AI Combat → Room 5: Parkour → Rooms 6-11: Advanced Training")
        print("Room 12: Final Arena (with blue door loop back to Room 1)")
        print("")
        print("HOLOGRAPHIC FEATURES:")
        print("- Pass-through room numbers with cyan pulsing effects")
        print("- Subtle scanline animations for sci-fi atmosphere")
        print("- Blue door labeled with floating 'Level 1 Door' text")
        print("")
        print("CONTROLS:")
        print("WASD: Move red dot | Walk into doors to transition | F3: Debug | ESC: Exit")
        print("")
        print("DEVELOPMENT READY:")
        print("- Foundation for specialized room content (targets, AI, parkour)")
        print("- Easy room expansion and feature addition")
        print("- Integration-ready for main Dot Game level selection")
        print("")
        print("Starting 12-room training facility...")
        
        game = TrainingGroundGame()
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
