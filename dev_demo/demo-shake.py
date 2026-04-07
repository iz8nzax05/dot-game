#!/usr/bin/env python3
"""
Single-Player Shake Demo - Developer Testing Environment
Built on base_original.py with shake effects and comprehensive visual debug tools
"""

import pygame
import sys
import math
import random
import time
import traceback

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

# Projectile Settings (from base_original.py - PRESERVED)
RED_PROJECTILE_COLOR = (255, 100, 100)  # Light red
PROJECTILE_RADIUS = 4  # Smaller projectiles
PROJECTILE_SPEED = 15
PROJECTILE_LIFETIME = 120  # Longer lifetime for larger area

# Fireball Settings (from demo-shake.py)
FIREBALL_SPEED = 12
FIREBALL_RADIUS = 8
FIREBALL_LIFETIME = 180  # frames
RED_FIREBALL_COLOR = (255, 165, 0)    # Orange

# Screen Shake Settings (from demo-shake.py)
SHAKE_INTENSITY_MAX = 25
SHAKE_DURATION_MAX = 45  # frames
SHAKE_DECAY_RATE = 0.95

# Particle System Settings
PARTICLE_COUNT_MAX = 100
PARTICLE_LIFETIME = 60
EXPLOSION_PARTICLE_COUNT = 15

# Wall Settings for collision
WALL_THICKNESS = 20
WALL_COLOR = (100, 100, 100)

# Enhanced Visual Effects
TRAIL_LENGTH = 15
GLOW_INTENSITY = 3

# DEV TESTING - Reduced cooldowns for rapid testing
SHOOT_COOLDOWN_DEV = 3  # Very short for testing
FIREBALL_COOLDOWN_DEV = 8  # Short for testing

class Particle:
    """Enhanced particle system for explosions and trails"""
    def __init__(self, x, y, color, velocity_x=None, velocity_y=None, particle_type="normal"):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.color = color
        self.lifetime = PARTICLE_LIFETIME
        self.max_lifetime = PARTICLE_LIFETIME
        self.particle_type = particle_type
        
        if velocity_x is None or velocity_y is None:
            if particle_type == "explosion":
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(3, 12)
            else:
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(1, 6)
            
            self.vel_x = math.cos(angle) * speed
            self.vel_y = math.sin(angle) * speed
        else:
            self.vel_x = velocity_x
            self.vel_y = velocity_y
        
        self.size = random.randint(2, 6) if particle_type == "explosion" else random.randint(1, 3)
        self.gravity = 0.1 if particle_type == "explosion" else 0.05
        self.friction = 0.98
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += self.gravity
        self.vel_x *= self.friction
        self.vel_y *= self.friction
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, screen, world_to_screen_func, scale):
        if self.lifetime > 0:
            screen_x, screen_y = world_to_screen_func(self.x, self.y)
            
            alpha_factor = self.lifetime / self.max_lifetime
            size = max(1, int(self.size * scale * alpha_factor))
            
            if size > 0:
                # Create surface with alpha
                surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                alpha = int(255 * alpha_factor)
                fade_color = (*self.color, alpha)
                pygame.draw.circle(surf, fade_color, (size, size), size)
                screen.blit(surf, (screen_x - size, screen_y - size))

class Fireball:
    """Enhanced fireball projectile with trails and advanced effects"""
    def __init__(self, start_x, start_y, target_x, target_y, color):
        self.x = start_x
        self.y = start_y
        self.color = color
        
        # Calculate direction
        angle = math.atan2(target_y - start_y, target_x - start_x)
        self.vel_x = FIREBALL_SPEED * math.cos(angle)
        self.vel_y = FIREBALL_SPEED * math.sin(angle)
        
        self.lifetime = FIREBALL_LIFETIME
        self.trail = []  # Store previous positions
        self.radius = FIREBALL_RADIUS
        
        # Visual effects
        self.pulse_timer = 0
        self.rotation = 0
        
    def update(self):
        # Store position for trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > TRAIL_LENGTH:
            self.trail.pop(0)
        
        # Update position
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Update visual effects
        self.pulse_timer += 0.2
        self.rotation += 0.1
        
        self.lifetime -= 1
        return self.lifetime > 0
    
    def check_wall_collision(self, walls):
        """Check collision with walls and return collision point if hit"""
        fireball_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, 
                                   self.radius * 2, self.radius * 2)
        
        for wall in walls:
            if fireball_rect.colliderect(wall):
                return (self.x, self.y)
        
        # Check play area boundaries
        if (self.x < BORDER_WIDTH + self.radius or 
            self.x > PLAY_AREA_WIDTH - BORDER_WIDTH - self.radius or
            self.y < BORDER_WIDTH + self.radius or 
            self.y > PLAY_AREA_HEIGHT - BORDER_WIDTH - self.radius):
            return (self.x, self.y)
        
        return None
    
    def draw(self, screen, world_to_screen_func, scale):
        # Draw trail
        if len(self.trail) > 1:
            trail_points = []
            for i, (tx, ty) in enumerate(self.trail):
                screen_x, screen_y = world_to_screen_func(tx, ty)
                trail_points.append((screen_x, screen_y))
            
            # Draw trail with fading effect
            for i in range(len(trail_points) - 1):
                alpha = int(255 * (i / len(trail_points)))
                trail_color = (*self.color, alpha)
                if alpha > 10:  # Only draw visible parts
                    width = max(1, int(3 * scale * (i / len(trail_points))))
                    if len(trail_points) > i + 1:
                        start_pos = trail_points[i]
                        end_pos = trail_points[i + 1]
                        pygame.draw.line(screen, self.color, start_pos, end_pos, width)
        
        # Draw main fireball
        screen_x, screen_y = world_to_screen_func(self.x, self.y)
        scaled_radius = max(3, int(self.radius * scale))
        
        # Pulsing effect
        pulse_factor = 1 + 0.2 * math.sin(self.pulse_timer * 5)
        current_radius = int(scaled_radius * pulse_factor)
        
        # Draw glow
        for i in range(GLOW_INTENSITY):
            glow_radius = current_radius + (GLOW_INTENSITY - i) * 2
            glow_alpha = 50 - (i * 15)
            if glow_alpha > 0:
                glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                glow_color = (*self.color, glow_alpha)
                pygame.draw.circle(glow_surf, glow_color, (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surf, (screen_x - glow_radius, screen_y - glow_radius))
        
        # Draw main fireball
        pygame.draw.circle(screen, self.color, (screen_x, screen_y), current_radius)
        
        # Draw inner core
        core_radius = max(1, current_radius // 2)
        core_color = tuple(min(255, c + 50) for c in self.color)
        pygame.draw.circle(screen, core_color, (screen_x, screen_y), core_radius)

class ShakeDemoGame:
    """Single-player shake demo with comprehensive developer testing tools"""
    
    def __init__(self):
        # Set up the display (from base_original.py)
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Shake Demo - Developer Testing Environment")
        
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

        # Single player starting position - center
        self.red_pos_x = PLAY_AREA_WIDTH // 4
        self.red_pos_y = PLAY_AREA_HEIGHT // 4
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        
        # Projectiles (from base_original.py)
        self.projectiles = []
        self.red_shoot_cooldown = 0
        
        # Fireballs (from demo-shake.py)
        self.fireballs = []
        self.red_fireball_cooldown = 0
        
        # Screen shake system (from demo-shake.py)
        self.shake_time_left = 0
        self.shake_intensity = 0
        self.current_shake_offset = (0, 0)
        
        # Particle system
        self.particles = []
        
        # DEV TESTING - Manual power-up toggles (no collection, just instant toggles)
        self.dev_speed_boost = False
        self.dev_rapid_fire = False
        self.dev_shield = False
        self.dev_multishot = False
        
        # Collision walls - SOLID walls that player bounces off
        center_x = PLAY_AREA_WIDTH // 2
        center_y = PLAY_AREA_HEIGHT // 2
        self.walls = [
            # Border walls
            pygame.Rect(0, 0, PLAY_AREA_WIDTH, BORDER_WIDTH),  # Top
            pygame.Rect(0, PLAY_AREA_HEIGHT - BORDER_WIDTH, PLAY_AREA_WIDTH, BORDER_WIDTH),  # Bottom
            pygame.Rect(0, 0, BORDER_WIDTH, PLAY_AREA_HEIGHT),  # Left
            pygame.Rect(PLAY_AREA_WIDTH - BORDER_WIDTH, 0, BORDER_WIDTH, PLAY_AREA_HEIGHT),  # Right
            # Center + walls (SOLID for player collision)
            pygame.Rect(center_x - 100, center_y - 10, 200, WALL_THICKNESS),  # Center horizontal
            pygame.Rect(center_x - 10, center_y - 100, WALL_THICKNESS, 200),  # Center vertical
        ]
        
        # VISUAL DEBUG TOGGLES - F1 through F5+
        self.show_player_hitbox = False      # F1
        self.show_projectile_hitboxes = False  # F2
        self.show_projectile_trails = False     # F3
        self.show_projectile_trajectories = False  # F4
        self.show_fireball_trails = True       # F5
        self.show_shake_info = True            # F6
        self.show_dev_info = True              # F7
        self.show_fireball_trajectories = False    # F8
        
        # Key tracking for toggles
        self.key_states = {
            'f1': False, 'f2': False, 'f3': False, 'f4': False, 'f5': False,
            'f6': False, 'f7': False, 'f8': False, 'f9': False, 'f10': False,
            '1': False, '2': False, '3': False, '4': False
        }
        
        # Projectile trail history for visual debugging
        self.projectile_trails = {}  # Will store trails for each projectile
        self.projectile_id_counter = 0
        
        # Clock for controlling frame rate (from base_original.py)
        self.clock = pygame.time.Clock()
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates with shake offset"""
        screen_x = int(x * self.scale + self.offset_x + self.current_shake_offset[0])
        screen_y = int(y * self.scale + self.offset_y + self.current_shake_offset[1])
        return screen_x, screen_y
    
    def start_shake(self, duration_frames, intensity):
        """Start screen shake effect"""
        self.shake_time_left = max(self.shake_time_left, duration_frames)
        self.shake_intensity = max(self.shake_intensity, intensity)
    
    def update_shake(self):
        """Update screen shake state"""
        if self.shake_time_left > 0:
            self.shake_time_left -= 1
            self.shake_intensity *= SHAKE_DECAY_RATE
            
            offset_x = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            offset_y = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            self.current_shake_offset = (offset_x, offset_y)
        else:
            self.current_shake_offset = (0, 0)
            self.shake_intensity = 0
    
    def create_explosion_particles(self, x, y, color, count=EXPLOSION_PARTICLE_COUNT):
        """Create explosion particles at specified location"""
        for _ in range(count):
            particle = Particle(x, y, color, particle_type="explosion")
            self.particles.append(particle)
    
    def check_wall_collision(self, x, y, radius):
        """Check if a circle collides with any wall"""
        circle_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
        for wall in self.walls:
            if circle_rect.colliderect(wall):
                return wall
        return None
    
    def handle_input(self):
        """Enhanced input handling for dev testing"""
        keys = pygame.key.get_pressed()
        
        # Exit game if ESC is pressed
        if keys[pygame.K_ESCAPE]:
            return False
        
        # VISUAL DEBUG TOGGLES - F1 through F7
        toggles = [
            ('f1', pygame.K_F1, 'show_player_hitbox'),
            ('f2', pygame.K_F2, 'show_projectile_hitboxes'),
            ('f3', pygame.K_F3, 'show_projectile_trails'),
            ('f4', pygame.K_F4, 'show_projectile_trajectories'),
            ('f5', pygame.K_F5, 'show_fireball_trails'),
            ('f6', pygame.K_F6, 'show_shake_info'),
            ('f7', pygame.K_F7, 'show_dev_info'),
            ('f8', pygame.K_F8, 'show_fireball_trajectories'),  # <-- Add this line
        ]
        
        for key_name, key_code, attr_name in toggles:
            key_pressed = keys[key_code]
            if key_pressed and not self.key_states[key_name]:
                current_value = getattr(self, attr_name)
                setattr(self, attr_name, not current_value)
            self.key_states[key_name] = key_pressed
        
        # DEV POWER-UP TOGGLES - Number keys 1-4
        power_toggles = [
            ('1', pygame.K_1, 'dev_speed_boost'),
            ('2', pygame.K_2, 'dev_rapid_fire'),
            ('3', pygame.K_3, 'dev_shield'),
            ('4', pygame.K_4, 'dev_multishot'),
        ]
        
        for key_name, key_code, attr_name in power_toggles:
            key_pressed = keys[key_code]
            if key_pressed and not self.key_states[key_name]:
                current_value = getattr(self, attr_name)
                setattr(self, attr_name, not current_value)
            self.key_states[key_name] = key_pressed
        
        # Manual shake testing
        if keys[pygame.K_SPACE]:
            self.start_shake(30, 15)
        
        # Movement with dev power-ups
        red_accel_x = 0
        red_accel_y = 0
        
        speed_multiplier = 2.0 if self.dev_speed_boost else 1.0
        
        # WASD Movement
        if keys[pygame.K_w]:
            red_accel_y = -0.5 * speed_multiplier
        if keys[pygame.K_s]:
            red_accel_y = 0.5 * speed_multiplier
        if keys[pygame.K_a]:
            red_accel_x = -0.5 * speed_multiplier
        if keys[pygame.K_d]:
            red_accel_x = 0.5 * speed_multiplier
        
        # Apply acceleration and movement
        self.red_vel_x += red_accel_x
        self.red_vel_y += red_accel_y
        
        # Apply friction
        if red_accel_x == 0 and red_accel_y == 0:
            self.red_vel_x *= 0.9
            self.red_vel_y *= 0.9
        
        # Limit maximum speed
        red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
        max_speed = DOT_MAX_SPEED * speed_multiplier
        if red_speed > max_speed:
            scale_factor = max_speed / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor
        
        # Calculate new position
        new_x = self.red_pos_x + self.red_vel_x
        new_y = self.red_pos_y + self.red_vel_y
        
        # Check wall collisions and bounce
        collision_wall = self.check_wall_collision(new_x, self.red_pos_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_x = -self.red_vel_x * 0.7  # Bounce with energy loss
        else:
            self.red_pos_x = new_x
            
        collision_wall = self.check_wall_collision(self.red_pos_x, new_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_y = -self.red_vel_y * 0.7  # Bounce with energy loss
        else:
            self.red_pos_y = new_y
        
        # Update direction based on movement
        if red_speed > 0.5:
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
        
        # Shooting with dev rapid fire
        cooldown_max = SHOOT_COOLDOWN_DEV // 3 if self.dev_rapid_fire else SHOOT_COOLDOWN_DEV
        
        if keys[pygame.K_g] and self.red_shoot_cooldown <= 0:
            if self.dev_multishot:
                self.shoot_red_multishot()
            else:
                self.shoot_red_projectile()
            self.red_shoot_cooldown = cooldown_max
        
        # Fireball shooting
        fireball_cooldown_max = FIREBALL_COOLDOWN_DEV // 2 if self.dev_rapid_fire else FIREBALL_COOLDOWN_DEV
        
        if keys[pygame.K_f] and self.red_fireball_cooldown <= 0:
            mouse_pos = pygame.mouse.get_pos()
            world_x = (mouse_pos[0] - self.offset_x - self.current_shake_offset[0]) / self.scale
            world_y = (mouse_pos[1] - self.offset_y - self.current_shake_offset[1]) / self.scale
            fireball = Fireball(self.red_pos_x, self.red_pos_y, world_x, world_y, RED_FIREBALL_COLOR)
            self.fireballs.append(fireball)
            self.red_fireball_cooldown = fireball_cooldown_max
        
        # Reduce cooldowns
        if self.red_shoot_cooldown > 0:
            self.red_shoot_cooldown -= 1
        if self.red_fireball_cooldown > 0:
            self.red_fireball_cooldown -= 1
        
        # Reset position (DEV TESTING)
        if keys[pygame.K_r]:
            self.red_pos_x = PLAY_AREA_WIDTH // 4
            self.red_pos_y = PLAY_AREA_HEIGHT // 4
            self.red_vel_x = 0
            self.red_vel_y = 0
        
        return True
    
    def rotate_red_direction(self, angle):
        """Rotate the red dot's direction vector by angle (in radians)"""
        old_x = self.red_dir_x
        old_y = self.red_dir_y
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)
        
        self.red_dir_x = old_x * cos_angle - old_y * sin_angle
        self.red_dir_y = old_x * sin_angle + old_y * cos_angle
        
        length = math.sqrt(self.red_dir_x**2 + self.red_dir_y**2)
        if length > 0:
            self.red_dir_x /= length
            self.red_dir_y /= length
    
    def shoot_red_projectile(self):
        """Create a red projectile with trail tracking"""
        proj_x = self.red_pos_x
        proj_y = self.red_pos_y
        vel_x = self.red_dir_x * PROJECTILE_SPEED
        vel_y = self.red_dir_y * PROJECTILE_SPEED
        
        # Add projectile with unique ID for trail tracking
        proj_id = self.projectile_id_counter
        self.projectile_id_counter += 1
        
        # [x, y, vel_x, vel_y, lifetime, color, id]
        self.projectiles.append([proj_x, proj_y, vel_x, vel_y, PROJECTILE_LIFETIME, RED_PROJECTILE_COLOR, proj_id])
        self.projectile_trails[proj_id] = [(proj_x, proj_y)]
    
    def shoot_red_multishot(self):
        """Shoot multiple red projectiles in a spread pattern"""
        angles = [-0.3, 0, 0.3]
        for angle_offset in angles:
            base_angle = math.atan2(self.red_dir_y, self.red_dir_x)
            new_angle = base_angle + angle_offset
            
            proj_x = self.red_pos_x
            proj_y = self.red_pos_y
            vel_x = PROJECTILE_SPEED * math.cos(new_angle)
            vel_y = PROJECTILE_SPEED * math.sin(new_angle)
            
            proj_id = self.projectile_id_counter
            self.projectile_id_counter += 1
            
            self.projectiles.append([proj_x, proj_y, vel_x, vel_y, PROJECTILE_LIFETIME, RED_PROJECTILE_COLOR, proj_id])
            self.projectile_trails[proj_id] = [(proj_x, proj_y)]
    
    def update_projectiles(self):
        """Update projectiles with trail tracking and trajectory calculation"""
        projectiles_to_keep = []
        
        for proj in self.projectiles:
            proj_x, proj_y, vel_x, vel_y, lifetime, color, proj_id = proj
            
            # Store position in trail
            if proj_id in self.projectile_trails:
                self.projectile_trails[proj_id].append((proj_x, proj_y))
                if len(self.projectile_trails[proj_id]) > 20:  # Keep last 20 positions
                    self.projectile_trails[proj_id].pop(0)
            
            # Update position
            proj_x += vel_x
            proj_y += vel_y
            lifetime -= 1
            
            # Bounce off walls
            if proj_x < BORDER_WIDTH or proj_x > PLAY_AREA_WIDTH - BORDER_WIDTH:
                vel_x = -vel_x
            if proj_y < BORDER_WIDTH or proj_y > PLAY_AREA_HEIGHT - BORDER_WIDTH:
                vel_y = -vel_y
                
            proj_x = max(BORDER_WIDTH, min(proj_x, PLAY_AREA_WIDTH - BORDER_WIDTH))
            proj_y = max(BORDER_WIDTH, min(proj_y, PLAY_AREA_HEIGHT - BORDER_WIDTH))
            
            if lifetime > 0:
                projectiles_to_keep.append([proj_x, proj_y, vel_x, vel_y, lifetime, color, proj_id])
            else:
                # Remove trail when projectile dies
                if proj_id in self.projectile_trails:
                    del self.projectile_trails[proj_id]
        
        self.projectiles = projectiles_to_keep
    
    def update_fireballs(self):
        """Update fireballs and handle wall collisions"""
        fireballs_to_keep = []
        
        for fireball in self.fireballs:
            if fireball.update():
                # Check wall collision
                collision_point = fireball.check_wall_collision(self.walls)
                if collision_point:
                    # Calculate distance-based shake intensity
                    distance = math.sqrt((collision_point[0] - self.red_pos_x)**2 + 
                                       (collision_point[1] - self.red_pos_y)**2)
                    
                    max_distance = math.sqrt(PLAY_AREA_WIDTH**2 + PLAY_AREA_HEIGHT**2)
                    normalized_distance = min(1.0, distance / max_distance)
                    
                    intensity = SHAKE_INTENSITY_MAX * (1 - normalized_distance * 0.7)
                    duration = int(SHAKE_DURATION_MAX * (1 - normalized_distance * 0.5))
                    
                    self.start_shake(duration, intensity)
                    
                    # Create explosion particles
                    self.create_explosion_particles(collision_point[0], collision_point[1], fireball.color)
                    
                else:
                    fireballs_to_keep.append(fireball)
        
        self.fireballs = fireballs_to_keep
    
    def update_particles(self):
        """Update particle system"""
        particles_to_keep = []
        
        for particle in self.particles:
            if particle.update():
                particles_to_keep.append(particle)
        
        self.particles = particles_to_keep
    
    def calculate_projectile_trajectory(self, proj):
        """Calculate future trajectory for a projectile"""
        proj_x, proj_y, vel_x, vel_y, lifetime, color, proj_id = proj
        trajectory = []
        
        # Simulate future positions
        sim_x, sim_y = proj_x, proj_y
        sim_vel_x, sim_vel_y = vel_x, vel_y
        
        for step in range(min(60, lifetime)):  # Show next 60 frames or until death
            sim_x += sim_vel_x
            sim_y += sim_vel_y
            
            # Simulate bouncing
            if sim_x < BORDER_WIDTH or sim_x > PLAY_AREA_WIDTH - BORDER_WIDTH:
                sim_vel_x = -sim_vel_x
            if sim_y < BORDER_WIDTH or sim_y > PLAY_AREA_HEIGHT - BORDER_WIDTH:
                sim_vel_y = -sim_vel_y
                
            sim_x = max(BORDER_WIDTH, min(sim_x, PLAY_AREA_WIDTH - BORDER_WIDTH))
            sim_y = max(BORDER_WIDTH, min(sim_y, PLAY_AREA_HEIGHT - BORDER_WIDTH))
            
            trajectory.append((sim_x, sim_y))
        
        return trajectory
    
    def calculate_fireball_trajectory(self, fireball):
        """Simulate and return the future trajectory of a fireball"""
        sim_x, sim_y = fireball.x, fireball.y
        sim_vel_x, sim_vel_y = fireball.vel_x, fireball.vel_y
        sim_radius = fireball.radius
        trajectory = []
        steps = min(60, fireball.lifetime)
        for _ in range(steps):
            sim_x += sim_vel_x
            sim_y += sim_vel_y
            # Check wall collision (simulate)
            fireball_rect = pygame.Rect(sim_x - sim_radius, sim_y - sim_radius, sim_radius * 2, sim_radius * 2)
            collided = False
            for wall in self.walls:
                if fireball_rect.colliderect(wall):
                    collided = True
                    break
            if (sim_x < BORDER_WIDTH + sim_radius or 
                sim_x > PLAY_AREA_WIDTH - BORDER_WIDTH - sim_radius or
                sim_y < BORDER_WIDTH + sim_radius or 
                sim_y > PLAY_AREA_HEIGHT - BORDER_WIDTH - sim_radius):
                collided = True
            trajectory.append((sim_x, sim_y))
            if collided:
                break
        return trajectory
    
    def draw_play_area(self):
        """Draw play area with grid"""
        play_area_rect = pygame.Rect(
            self.offset_x + self.current_shake_offset[0],
            self.offset_y + self.current_shake_offset[1],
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
    
    def draw_walls(self):
        """Draw collision walls"""
        for wall in self.walls:
            screen_x, screen_y = self.world_to_screen(wall.x, wall.y)
            scaled_width = int(wall.width * self.scale)
            scaled_height = int(wall.height * self.scale)
            
            wall_rect = pygame.Rect(screen_x, screen_y, scaled_width, scaled_height)
            pygame.draw.rect(self.screen, WALL_COLOR, wall_rect)
    
    def draw_dot(self, x, y, color):
        """Draw player dot with optional shield effect"""
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw shield effect if active
        if self.dev_shield:
            shield_radius = scaled_radius + 8
            shield_alpha = int(100 + 50 * math.sin(time.time() * 10))
            shield_surf = pygame.Surface((shield_radius * 2, shield_radius * 2), pygame.SRCALPHA)
            shield_color = (0, 191, 255, shield_alpha)
            pygame.draw.circle(shield_surf, shield_color, (shield_radius, shield_radius), shield_radius, 3)
            self.screen.blit(shield_surf, (screen_x - shield_radius, screen_y - shield_radius))
        
        # Draw speed boost trails
        if self.dev_speed_boost:
            for i in range(3):
                trail_radius = scaled_radius + i * 2
                trail_alpha = 50 - i * 15
                if trail_alpha > 0:
                    trail_surf = pygame.Surface((trail_radius * 2, trail_radius * 2), pygame.SRCALPHA)
                    trail_color = (*color, trail_alpha)
                    pygame.draw.circle(trail_surf, trail_color, (trail_radius, trail_radius), trail_radius)
                    self.screen.blit(trail_surf, (screen_x - trail_radius, screen_y - trail_radius))
        
        # Draw main dot
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (highlight_x, highlight_y), max(1, scaled_radius // 3))
        
        # Draw player hitbox if enabled
        if self.show_player_hitbox:
            pygame.draw.circle(self.screen, (255, 255, 0), (screen_x, screen_y), scaled_radius, 2)
    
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
    
    def draw_projectiles(self):
        """Draw projectiles with optional debug visuals"""
        for proj in self.projectiles:
            proj_x, proj_y, vel_x, vel_y, lifetime, color, proj_id = proj
            screen_x, screen_y = self.world_to_screen(proj_x, proj_y)
            scaled_radius = max(1, int(PROJECTILE_RADIUS * self.scale))
            
            # Draw main projectile
            pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
            
            # Draw projectile hitbox if enabled
            if self.show_projectile_hitboxes:
                pygame.draw.circle(self.screen, (255, 255, 0), (screen_x, screen_y), scaled_radius, 1)
            
            # Draw projectile trail if enabled
            if self.show_projectile_trails and proj_id in self.projectile_trails:
                trail = self.projectile_trails[proj_id]
                if len(trail) > 1:
                    trail_points = []
                    for tx, ty in trail:
                        trail_screen_x, trail_screen_y = self.world_to_screen(tx, ty)
                        trail_points.append((trail_screen_x, trail_screen_y))
                    
                    if len(trail_points) > 1:
                        pygame.draw.lines(self.screen, (255, 255, 255), False, trail_points, 2)
            
            # Draw projectile trajectory if enabled
            if self.show_projectile_trajectories:
                trajectory = self.calculate_projectile_trajectory(proj)
                if len(trajectory) > 1:
                    traj_points = []
                    for tx, ty in trajectory:
                        traj_screen_x, traj_screen_y = self.world_to_screen(tx, ty)
                        traj_points.append((traj_screen_x, traj_screen_y))
                    
                    if len(traj_points) > 1:
                        pygame.draw.lines(self.screen, (0, 255, 255), False, traj_points, 1)
    
    def draw_fireballs(self):
        """Draw fireballs with optional trails and trajectories"""
        for fireball in self.fireballs:
            # Draw trajectory if enabled
            if self.show_fireball_trajectories:
                trajectory = self.calculate_fireball_trajectory(fireball)
                if len(trajectory) > 1:
                    traj_points = [self.world_to_screen(x, y) for x, y in trajectory]
                    pygame.draw.lines(self.screen, (0, 255, 128), False, traj_points, 2)
            # Draw trail or just the fireball
            if self.show_fireball_trails:
                fireball.draw(self.screen, self.world_to_screen, self.scale)
            else:
                screen_x, screen_y = self.world_to_screen(fireball.x, fireball.y)
                scaled_radius = max(3, int(fireball.radius * self.scale))
                pygame.draw.circle(self.screen, fireball.color, (screen_x, screen_y), scaled_radius)
    
    def draw_particles(self):
        """Draw particle effects"""
        for particle in self.particles:
            particle.draw(self.screen, self.world_to_screen, self.scale)
    
    def draw_ui(self):
        """Draw comprehensive developer UI"""
        # Title
        title_text = "SHAKE DEMO - Developer Testing Environment"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        
        # Visual Debug Toggle Status
        debug_y = 70
        debug_toggles = [
            (f"F1: Player Hitbox [{self.show_player_hitbox}]", (255, 255, 0) if self.show_player_hitbox else (100, 100, 100)),
            (f"F2: Projectile Hitboxes [{self.show_projectile_hitboxes}]", (255, 255, 0) if self.show_projectile_hitboxes else (100, 100, 100)),
            (f"F3: Projectile Trails [{self.show_projectile_trails}]", (255, 255, 255) if self.show_projectile_trails else (100, 100, 100)),
            (f"F4: Projectile Trajectories [{self.show_projectile_trajectories}]", (0, 255, 255) if self.show_projectile_trajectories else (100, 100, 100)),
            (f"F5: Fireball Trails [{self.show_fireball_trails}]", (255, 165, 0) if self.show_fireball_trails else (100, 100, 100)),
            (f"F6: Shake Info [{self.show_shake_info}]", (255, 100, 100) if self.show_shake_info else (100, 100, 100)),
            (f"F7: Dev Info [{self.show_dev_info}]", (100, 255, 100) if self.show_dev_info else (100, 100, 100)),
            (f"F8: Fireball Trajectories [{self.show_fireball_trajectories}]", (0, 255, 128) if self.show_fireball_trajectories else (100, 100, 100)),  # <-- Add this line
        ]
        
        for i, (text, color) in enumerate(debug_toggles):
            if i < 4:  # Left column
                surf = self.small_font.render(text, True, color)
                self.screen.blit(surf, (20, debug_y + i * 25))
            else:  # Right column
                surf = self.small_font.render(text, True, color)
                self.screen.blit(surf, (self.actual_width - surf.get_width() - 20, debug_y + (i - 4) * 25))
        
        # Dev Power-Up Toggle Status
        power_y = 200
        power_toggles = [
            (f"1: Speed Boost [{self.dev_speed_boost}]", (255, 255, 0) if self.dev_speed_boost else (100, 100, 100)),
            (f"2: Rapid Fire [{self.dev_rapid_fire}]", (255, 165, 0) if self.dev_rapid_fire else (100, 100, 100)),
            (f"3: Shield [{self.dev_shield}]", (0, 191, 255) if self.dev_shield else (100, 100, 100)),
            (f"4: Multishot [{self.dev_multishot}]", (128, 0, 128) if self.dev_multishot else (100, 100, 100)),
        ]
        
        power_title = self.debug_font.render("DEV POWER-UP TOGGLES:", True, (200, 200, 200))
        self.screen.blit(power_title, (20, power_y - 30))
        
        for i, (text, color) in enumerate(power_toggles):
            surf = self.small_font.render(text, True, color)
            self.screen.blit(surf, (20, power_y + i * 25))
        
        # Controls
        controls_y = self.actual_height - 120
        controls = [
            "WASD: Move | G: Projectile | F: Fireball | Q/E: Rotate | Space: Manual Shake",
            "ESC: Exit | Mouse: Fireball Target"
        ]
        
        for i, text in enumerate(controls):
            surf = self.small_font.render(text, True, (200, 200, 200))
            self.screen.blit(surf, (self.actual_width // 2 - surf.get_width() // 2, controls_y + i * 25))
        
        # Shake info
        if self.show_shake_info and (self.shake_time_left > 0 or self.shake_intensity > 0):
            shake_text = f"SHAKE: Duration={self.shake_time_left}f | Intensity={self.shake_intensity:.1f} | Offset={self.current_shake_offset}"
            shake_surf = self.debug_font.render(shake_text, True, (255, 100, 100))
            self.screen.blit(shake_surf, (self.actual_width // 2 - shake_surf.get_width() // 2, self.actual_height - 60))
        
        # Dev info
        if self.show_dev_info:
            dev_info = [
                f"FPS: {self.clock.get_fps():.1f}",
                f"Player: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
                f"Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
                f"Projectiles: {len(self.projectiles)}",
                f"Fireballs: {len(self.fireballs)}",
                f"Particles: {len(self.particles)}",
            ]
            
            dev_title = self.debug_font.render("DEV INFO:", True, (100, 255, 100))
            self.screen.blit(dev_title, (self.actual_width - 300, 200))
            
            for i, text in enumerate(dev_info):
                surf = self.small_font.render(text, True, (100, 255, 100))
                self.screen.blit(surf, (self.actual_width - 300, 230 + i * 20))
    
    def draw(self):
        """Main draw method"""
        self.screen.fill(BACKGROUND_COLOR)
        
        self.draw_play_area()
        self.draw_walls()
        self.draw_particles()
        self.draw_projectiles()
        self.draw_fireballs()
        
        # Draw player
        self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR)
        self.draw_direction_indicator(self.red_pos_x, self.red_pos_y, self.red_dir_x, self.red_dir_y, (255, 255, 0))
        
        self.draw_ui()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            
            running = self.handle_input()
            
            self.update_projectiles()
            self.update_fireballs()
            self.update_particles()
            self.update_shake()
            
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

def main():
    """Main function"""
    try:
        print("🎮 Single-Player Shake Demo - Developer Testing Environment! ✨")
        print("")
        print("FOCUS: Screen shake effects testing with comprehensive visual debug tools")
        print("")
        print("FEATURES:")
        print("- Single-player gameplay (green dot removed)")
        print("- Solid wall collision for player (center + walls)")
        print("- Screen shake when fireballs hit walls")
        print("- Manual power-up toggles for testing (no collection needed)")
        print("- Comprehensive visual debug modes")
        print("- Reduced cooldowns for rapid testing")
        print("")
        print("VISUAL DEBUG TOGGLES:")
        print("F1: Player hitbox | F2: Projectile hitboxes | F3: Projectile trails")
        print("F4: Projectile trajectories | F5: Fireball trails | F6: Shake info | F7: Dev info")
        print("")
        print("POWER-UP TESTING:")
        print("1: Speed Boost | 2: Rapid Fire | 3: Shield | 4: Multishot")
        print("")
        print("CONTROLS:")
        print("WASD: Move | G: Projectile | F: Fireball | Q/E: Rotate")
        print("Space: Manual shake | Mouse: Fireball target | ESC: Exit")
        print("")
        print("Starting shake demo...")
        
        game = ShakeDemoGame()
        game.run()
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()
def run_demo():
    main()  # or whatever starts your demo

if __name__ == "__main__":
    run_demo()
