#!/usr/bin/env python3
"""
Two-Player Dot Movement Game with MAGIC SYSTEM! 🔥⚡❄️✨
Added awesome magic spells with particle effects and visual magic!
"""

import pygame
import sys
import math
import random
import time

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

# Magic Settings ✨
MAGIC_COOLDOWN = 25  # 3 seconds at 60fps
FIREBALL_DAMAGE = 3
LIGHTNING_DAMAGE = 2
ICE_DAMAGE = 1
EXPLOSION_DAMAGE = 4

class Particle:
    """Particle system for magic effects"""
    def __init__(self, x, y, vel_x, vel_y, color, size=2, lifetime=60, fade=True):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.fade = fade
        
    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.lifetime -= 1
        
        # Add gravity to some particles
        if hasattr(self, 'gravity'):
            self.vel_y += 0.1
            
        return self.lifetime > 0
    
    def draw(self, screen, scale, offset_x, offset_y):
        if self.lifetime <= 0:
            return
            
        screen_x = int(self.x * scale + offset_x)
        screen_y = int(self.y * scale + offset_y)
        
        if self.fade:
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            color = (*self.color, alpha)
        else:
            color = self.color
            
        size = max(1, int(self.size * scale))
        
        # Create surface with per-pixel alpha
        if self.fade and alpha < 255:
            surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (size, size), size)
            screen.blit(surf, (screen_x - size, screen_y - size))
        else:
            pygame.draw.circle(screen, self.color, (screen_x, screen_y), size)

class MagicSpell:
    """Base class for magic spells"""
    def __init__(self, x, y, target_x, target_y, caster_color):
        self.x = x
        self.y = y
        self.target_x = target_x
        self.target_y = target_y
        self.caster_color = caster_color
        self.particles = []
        self.lifetime = 120
        self.active = True
        
    def update(self):
        # Update particles
        self.particles = [p for p in self.particles if p.update()]
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.active = False
        return self.active
    
    def draw(self, screen, scale, offset_x, offset_y):
        for particle in self.particles:
            particle.draw(screen, scale, offset_x, offset_y)
    
    def check_collision(self, target_x, target_y, radius):
        return False  # Override in subclasses

class Fireball(MagicSpell):
    """Fireball spell with trailing fire particles"""
    def __init__(self, x, y, target_x, target_y, caster_color):
        super().__init__(x, y, target_x, target_y, caster_color)
        
        # Calculate direction
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx*dx + dy*dy)
        if distance > 0:
            self.vel_x = (dx / distance) * 20
            self.vel_y = (dy / distance) * 20
        else:
            self.vel_x = self.vel_y = 0
            
        self.size = 8
        self.damage = FIREBALL_DAMAGE
        
    def update(self):
        # Move fireball
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Create fire trail particles
        for i in range(3):
            px = self.x + random.uniform(-5, 5)
            py = self.y + random.uniform(-5, 5)
            vel_x = random.uniform(-2, 2)
            vel_y = random.uniform(-2, 2)
            
            # Fire colors (red to yellow to orange)
            colors = [(255, 0, 0), (255, 100, 0), (255, 200, 0), (255, 255, 0)]
            color = random.choice(colors)
            
            particle = Particle(px, py, vel_x, vel_y, color, 
                              random.uniform(2, 4), random.randint(20, 40))
            self.particles.append(particle)
        
        return super().update()
    
    def check_collision(self, target_x, target_y, radius):
        distance = math.sqrt((self.x - target_x)**2 + (self.y - target_y)**2)
        return distance < (self.size + radius)
    
    def draw(self, screen, scale, offset_x, offset_y):
        super().draw(screen, scale, offset_x, offset_y)
        
        # Draw fireball core
        screen_x = int(self.x * scale + offset_x)
        screen_y = int(self.y * scale + offset_y)
        size = max(2, int(self.size * scale))
        
        # Glow effect
        pygame.draw.circle(screen, (255, 100, 0), (screen_x, screen_y), size + 2)
        pygame.draw.circle(screen, (255, 200, 0), (screen_x, screen_y), size)
        pygame.draw.circle(screen, (255, 255, 100), (screen_x, screen_y), size // 2)

class Lightning(MagicSpell):
    """Lightning bolt spell - instant strike"""
    def __init__(self, x, y, target_x, target_y, caster_color):
        super().__init__(x, y, target_x, target_y, caster_color)
        self.lifetime = 30  # Short duration
        self.damage = LIGHTNING_DAMAGE
        self.strike_points = self.generate_lightning_path()
        
        # Create electric particles
        for i in range(20):
            px = random.uniform(min(x, target_x), max(x, target_x))
            py = random.uniform(min(y, target_y), max(y, target_y))
            vel_x = random.uniform(-3, 3)
            vel_y = random.uniform(-3, 3)
            
            color = random.choice([(100, 100, 255), (150, 150, 255), (200, 200, 255), (255, 255, 255)])
            particle = Particle(px, py, vel_x, vel_y, color, 2, 40)
            self.particles.append(particle)
    
    def generate_lightning_path(self):
        """Generate jagged lightning path"""
        points = [(self.x, self.y)]
        
        segments = 8
        for i in range(1, segments):
            progress = i / segments
            base_x = self.x + (self.target_x - self.x) * progress
            base_y = self.y + (self.target_y - self.y) * progress
            
            # Add random offset for jagged effect
            offset_x = random.uniform(-20, 20)
            offset_y = random.uniform(-20, 20)
            
            points.append((base_x + offset_x, base_y + offset_y))
        
        points.append((self.target_x, self.target_y))
        return points
    
    def check_collision(self, target_x, target_y, radius):
        # Lightning hits if target is close to the strike path
        for i in range(len(self.strike_points) - 1):
            x1, y1 = self.strike_points[i]
            x2, y2 = self.strike_points[i + 1]
            
            # Check distance from point to line segment
            distance = self.point_to_line_distance(target_x, target_y, x1, y1, x2, y2)
            if distance < radius + 10:
                return True
        return False
    
    def point_to_line_distance(self, px, py, x1, y1, x2, y2):
        """Calculate distance from point to line segment"""
        A = px - x1
        B = py - y1
        C = x2 - x1
        D = y2 - y1
        
        dot = A * C + B * D
        len_sq = C * C + D * D
        
        if len_sq == 0:
            return math.sqrt(A * A + B * B)
        
        param = dot / len_sq
        
        if param < 0:
            xx, yy = x1, y1
        elif param > 1:
            xx, yy = x2, y2
        else:
            xx = x1 + param * C
            yy = y1 + param * D
        
        dx = px - xx
        dy = py - yy
        return math.sqrt(dx * dx + dy * dy)
    
    def draw(self, screen, scale, offset_x, offset_y):
        super().draw(screen, scale, offset_x, offset_y)
        
        # Draw lightning bolt
        if len(self.strike_points) > 1:
            screen_points = []
            for x, y in self.strike_points:
                screen_x = int(x * scale + offset_x)
                screen_y = int(y * scale + offset_y)
                screen_points.append((screen_x, screen_y))
            
            # Draw multiple lines for thickness
            colors = [(255, 255, 255), (150, 150, 255), (100, 100, 255)]
            widths = [1, 2, 3]
            
            for color, width in zip(colors, widths):
                if len(screen_points) > 1:
                    pygame.draw.lines(screen, color, False, screen_points, width)

class IceBlast(MagicSpell):
    """Ice blast spell with freezing effect"""
    def __init__(self, x, y, target_x, target_y, caster_color):
        super().__init__(x, y, target_x, target_y, caster_color)
        
        # Calculate direction
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx*dx + dy*dy)
        if distance > 0:
            self.vel_x = (dx / distance) * 15
            self.vel_y = (dy / distance) * 15
        else:
            self.vel_x = self.vel_y = 0
            
        self.size = 6
        self.damage = ICE_DAMAGE
        
    def update(self):
        # Move ice blast
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Create ice particles
        for i in range(2):
            px = self.x + random.uniform(-3, 3)
            py = self.y + random.uniform(-3, 3)
            vel_x = random.uniform(-1, 1)
            vel_y = random.uniform(-1, 1)
            
            # Ice colors (light blue to white)
            colors = [(100, 200, 255), (150, 225, 255), (200, 240, 255), (255, 255, 255)]
            color = random.choice(colors)
            
            particle = Particle(px, py, vel_x, vel_y, color, 
                              random.uniform(1, 3), random.randint(30, 60))
            self.particles.append(particle)
        
        return super().update()
    
    def check_collision(self, target_x, target_y, radius):
        distance = math.sqrt((self.x - target_x)**2 + (self.y - target_y)**2)
        return distance < (self.size + radius)
    
    def draw(self, screen, scale, offset_x, offset_y):
        super().draw(screen, scale, offset_x, offset_y)
        
        # Draw ice blast core
        screen_x = int(self.x * scale + offset_x)
        screen_y = int(self.y * scale + offset_y)
        size = max(2, int(self.size * scale))
        
        # Ice effect
        pygame.draw.circle(screen, (100, 200, 255), (screen_x, screen_y), size + 1)
        pygame.draw.circle(screen, (200, 240, 255), (screen_x, screen_y), size)
        pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), size // 2)

class MagicExplosion(MagicSpell):
    """Explosive magic spell"""
    def __init__(self, x, y, target_x, target_y, caster_color):
        super().__init__(x, y, target_x, target_y, caster_color)
        self.x = target_x  # Explosion happens at target location
        self.y = target_y
        self.radius = 0
        self.max_radius = 50
        self.damage = EXPLOSION_DAMAGE
        self.lifetime = 60
        
        # Create explosion particles
        for i in range(30):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(5, 15)
            vel_x = math.cos(angle) * speed
            vel_y = math.sin(angle) * speed
            
            colors = [(255, 0, 0), (255, 100, 0), (255, 200, 0), (255, 255, 0)]
            color = random.choice(colors)
            
            particle = Particle(self.x, self.y, vel_x, vel_y, color, 
                              random.uniform(3, 6), random.randint(40, 80))
            particle.gravity = True  # Add gravity to explosion particles
            self.particles.append(particle)
    
    def update(self):
        # Expand explosion radius
        if self.radius < self.max_radius:
            self.radius += 2
        
        return super().update()
    
    def check_collision(self, target_x, target_y, radius):
        distance = math.sqrt((self.x - target_x)**2 + (self.y - target_y)**2)
        return distance < (self.radius + radius)
    
    def draw(self, screen, scale, offset_x, offset_y):
        super().draw(screen, scale, offset_x, offset_y)
        
        # Draw explosion shockwave
        screen_x = int(self.x * scale + offset_x)
        screen_y = int(self.y * scale + offset_y)
        radius = max(2, int(self.radius * scale))
        
        if radius > 0:
            # Multiple colored rings for explosion effect
            colors = [(255, 0, 0), (255, 100, 0), (255, 200, 0)]
            for i, color in enumerate(colors):
                ring_radius = radius - i * 3
                if ring_radius > 0:
                    pygame.draw.circle(screen, color, (screen_x, screen_y), ring_radius, 2)

class DotGame:
    def __init__(self):
        # Set up the display
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Two-Player Dot Movement - MAGIC EDITION! ✨🔥⚡❄️")
        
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
            self.magic_font = pygame.font.SysFont("consolas", int(20 * self.scale))
        except:
            self.score_font = pygame.font.Font(None, int(36 * self.scale))
            self.title_font = pygame.font.Font(None, int(72 * self.scale))
            self.debug_font = pygame.font.Font(None, int(24 * self.scale))
            self.magic_font = pygame.font.Font(None, int(20 * self.scale))
        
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
        
        # Magic spells list
        self.magic_spells = []
        
        # Cooldown for shooting (in frames)
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        self.SHOOT_COOLDOWN_MAX = 10  # Allow shooting every 10 frames (1/6 second)
        
        # Magic cooldowns
        self.red_magic_cooldown = 0
        self.green_magic_cooldown = 0
        
        # Player status effects
        self.red_frozen = 0  # Frames remaining frozen
        self.green_frozen = 0
        self.red_shield = 0  # Shield remaining time
        self.green_shield = 0
        
        # Debug mode
        self.debug_mode = False
        
        # Key press tracking for toggle keys
        self.f3_was_pressed = False
        
        # Mouse position for targeting magic
        self.mouse_x = 0
        self.mouse_y = 0

        # Teleport effects always initialized
        self.teleport_effects = []
        
        # Clock for controlling frame rate
        self.clock = pygame.time.Clock()
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates with proper scaling"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def screen_to_world(self, screen_x, screen_y):
        """Convert screen coordinates to world coordinates"""
        world_x = (screen_x - self.offset_x) / self.scale
        world_y = (screen_y - self.offset_y) / self.scale
        return world_x, world_y
    
    def cast_magic_spell(self, spell_type, caster, target_x, target_y):
        """Cast a magic spell"""
        if caster == "red":
            if self.red_magic_cooldown > 0:
                return False
            caster_x, caster_y = self.red_pos_x, self.red_pos_y
            caster_color = RED_DOT_COLOR
            self.red_magic_cooldown = MAGIC_COOLDOWN
        else:
            if self.green_magic_cooldown > 0:
                return False
            caster_x, caster_y = self.green_pos_x, self.green_pos_y
            caster_color = GREEN_DOT_COLOR
            self.green_magic_cooldown = MAGIC_COOLDOWN
        
        if spell_type == "fireball":
            spell = Fireball(caster_x, caster_y, target_x, target_y, caster_color)
        elif spell_type == "lightning":
            spell = Lightning(caster_x, caster_y, target_x, target_y, caster_color)
        elif spell_type == "ice":
            spell = IceBlast(caster_x, caster_y, target_x, target_y, caster_color)
        elif spell_type == "explosion":
            spell = MagicExplosion(caster_x, caster_y, target_x, target_y, caster_color)
        elif spell_type == "shield":
            if caster == "red":
                self.red_shield = 300  # 5 seconds
            else:
                self.green_shield = 300
            return True
        elif spell_type == "teleport":
            if caster == "red":
                self.red_pos_x = max(DOT_RADIUS + BORDER_WIDTH, 
                                   min(target_x, PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH))
                self.red_pos_y = max(DOT_RADIUS + BORDER_WIDTH, 
                                   min(target_y, PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH))
                # Create teleport particles
                for i in range(20):
                    px = self.red_pos_x + random.uniform(-20, 20)
                    py = self.red_pos_y + random.uniform(-20, 20)
                    vel_x = random.uniform(-5, 5)
                    vel_y = random.uniform(-5, 5)
                    color = (255, 0, 255)  # Purple teleport effect
                    particle = Particle(px, py, vel_x, vel_y, color, 3, 60)
                    self.teleport_effects.append(particle)
            else:
                self.green_pos_x = max(DOT_RADIUS + BORDER_WIDTH, 
                                     min(target_x, PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH))
                self.green_pos_y = max(DOT_RADIUS + BORDER_WIDTH, 
                                     min(target_y, PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH))
                # Create teleport particles
                for i in range(20):
                    px = self.green_pos_x + random.uniform(-20, 20)
                    py = self.green_pos_y + random.uniform(-20, 20)
                    vel_x = random.uniform(-5, 5)
                    vel_y = random.uniform(-5, 5)
                    color = (255, 0, 255)  # Purple teleport effect
                    particle = Particle(px, py, vel_x, vel_y, color, 3, 60)
                    self.teleport_effects.append(particle)
            return True
        else:
            return False
        
        self.magic_spells.append(spell)
        return True
    
    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        # Get mouse position for magic targeting
        mouse_pos = pygame.mouse.get_pos()
        self.mouse_x, self.mouse_y = self.screen_to_world(mouse_pos[0], mouse_pos[1])
        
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
        
        # Apply frozen effect (reduce movement)
        red_move_multiplier = 0.2 if self.red_frozen > 0 else 1.0
        green_move_multiplier = 0.2 if self.green_frozen > 0 else 1.0
        
        # RED DOT: WASD Movement with smooth acceleration
        if keys[pygame.K_w]:
            red_accel_y = -0.5 * red_move_multiplier
        if keys[pygame.K_s]:
            red_accel_y = 0.5 * red_move_multiplier
        if keys[pygame.K_a]:
            red_accel_x = -0.5 * red_move_multiplier
        if keys[pygame.K_d]:
            red_accel_x = 0.5 * red_move_multiplier
        
        # GREEN DOT: Arrow keys Movement
        if keys[pygame.K_UP]:
            green_accel_y = -0.5 * green_move_multiplier
        if keys[pygame.K_DOWN]:
            green_accel_y = 0.5 * green_move_multiplier
        if keys[pygame.K_LEFT]:
            green_accel_x = -0.5 * green_move_multiplier
        if keys[pygame.K_RIGHT]:
            green_accel_x = 0.5 * green_move_multiplier
        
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
        
        # Handle regular shooting
        if keys[pygame.K_g] and self.red_shoot_cooldown <= 0:
            self.shoot_red_projectile()
            self.red_shoot_cooldown = self.SHOOT_COOLDOWN_MAX
        
        if keys[pygame.K_KP0] and self.green_shoot_cooldown <= 0:
            self.shoot_green_projectile()
            self.green_shoot_cooldown = self.SHOOT_COOLDOWN_MAX
        
        # MAGIC SPELLS! ✨🔥⚡❄️💥🛡️🌀
        # Red player magic (keys 1-6)
        if keys[pygame.K_1]:  # Fireball
            self.cast_magic_spell("fireball", "red", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_2]:  # Lightning
            self.cast_magic_spell("lightning", "red", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_3]:  # Ice blast
            self.cast_magic_spell("ice", "red", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_4]:  # Magic explosion
            self.cast_magic_spell("explosion", "red", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_5]:  # Shield
            self.cast_magic_spell("shield", "red", 0, 0)
        elif keys[pygame.K_6]:  # Teleport
            self.cast_magic_spell("teleport", "red", self.mouse_x, self.mouse_y)
        
        # Green player magic (numpad 1-6)
        if keys[pygame.K_KP1]:  # Fireball
            self.cast_magic_spell("fireball", "green", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_KP2]:  # Lightning
            self.cast_magic_spell("lightning", "green", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_KP3]:  # Ice blast
            self.cast_magic_spell("ice", "green", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_KP4]:  # Magic explosion
            self.cast_magic_spell("explosion", "green", self.mouse_x, self.mouse_y)
        elif keys[pygame.K_KP5]:  # Shield
            self.cast_magic_spell("shield", "green", 0, 0)
        elif keys[pygame.K_KP6]:  # Teleport
            self.cast_magic_spell("teleport", "green", self.mouse_x, self.mouse_y)
        
        # Reduce cooldowns
        if self.red_shoot_cooldown > 0:
            self.red_shoot_cooldown -= 1
        if self.green_shoot_cooldown > 0:
            self.green_shoot_cooldown -= 1
        if self.red_magic_cooldown > 0:
            self.red_magic_cooldown -= 1
        if self.green_magic_cooldown > 0:
            self.green_magic_cooldown -= 1
        
        # Reduce status effects
        if self.red_frozen > 0:
            self.red_frozen -= 1
        if self.green_frozen > 0:
            self.green_frozen -= 1
        if self.red_shield > 0:
            self.red_shield -= 1
        if self.green_shield > 0:
            self.green_shield -= 1
        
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
    
    def update_magic_spells(self):
        """Update all active magic spells"""
        self.magic_spells = [spell for spell in self.magic_spells if spell.update()]
        
        # Update teleport effects
        self.teleport_effects = [p for p in self.teleport_effects if p.update()]
    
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
                if self.green_shield <= 0:  # Shield blocks damage
                    self.red_score += 1
                    red_score_increased = True
                collision = True
            
            # Green projectile hit red dot
            elif color == GREEN_PROJECTILE_COLOR and dist_to_red < hit_radius:
                if self.red_shield <= 0:  # Shield blocks damage
                    self.green_score += 1
                    green_score_increased = True
                collision = True
            
            # Keep projectile if no collision
            if not collision:
                projectiles_to_keep.append(proj)
        
        # Replace old list with new list
        self.projectiles = projectiles_to_keep
        
        # Check magic spell collisions
        for spell in self.magic_spells:
            # Check collision with red dot
            if spell.check_collision(self.red_pos_x, self.red_pos_y, DOT_RADIUS):
                if spell.caster_color != RED_DOT_COLOR and self.red_shield <= 0:
                    self.green_score += spell.damage
                    green_score_increased = True
                    if hasattr(spell, 'damage') and isinstance(spell, IceBlast):
                        self.red_frozen = 120  # Freeze for 2 seconds
                    spell.active = False
            
            # Check collision with green dot
            if spell.check_collision(self.green_pos_x, self.green_pos_y, DOT_RADIUS):
                if spell.caster_color != GREEN_DOT_COLOR and self.green_shield <= 0:
                    self.red_score += spell.damage
                    red_score_increased = True
                    if hasattr(spell, 'damage') and isinstance(spell, IceBlast):
                        self.green_frozen = 120  # Freeze for 2 seconds
                    spell.active = False
        
        # Check for win conditions
        if red_score_increased and self.red_score >= 15:  # Increased win score due to magic
            self.game_paused = True
            self.winner = "Red"
            self.pause_timer = 5 * 60  # 5 seconds at 60fps
        
        if green_score_increased and self.green_score >= 15:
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
        
        # Clear projectiles and magic
        self.projectiles = []
        self.magic_spells = []
        self.teleport_effects = []
        
        # Reset cooldowns
        self.red_shoot_cooldown = 0
        self.green_shoot_cooldown = 0
        self.red_magic_cooldown = 0
        self.green_magic_cooldown = 0
        
        # Reset status effects
        self.red_frozen = 0
        self.green_frozen = 0
        self.red_shield = 0
        self.green_shield = 0
        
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
    
    def draw_dot(self, x, y, color, frozen=False, shield=False):
        """Draw a dot at the specified position with the given color"""
        # Convert world coordinates to screen coordinates
        screen_x, screen_y = self.world_to_screen(x, y)
        
        # Scale the radius
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw shield effect
        if shield:
            shield_radius = scaled_radius + 8
            shield_color = (100, 200, 255, 100)
            shield_surf = pygame.Surface((shield_radius * 2, shield_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(shield_surf, shield_color, (shield_radius, shield_radius), shield_radius)
            self.screen.blit(shield_surf, (screen_x - shield_radius, screen_y - shield_radius))
        
        # Modify color if frozen
        if frozen:
            # Add blue tint for frozen effect
            color = (min(255, color[0] + 50), min(255, color[1] + 100), 255)
        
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
        
        # Draw magic spells
        for spell in self.magic_spells:
            spell.draw(self.screen, self.scale, self.offset_x, self.offset_y)
        
        # Draw teleport effects
        for particle in self.teleport_effects:
            particle.draw(self.screen, self.scale, self.offset_x, self.offset_y)
        
        # Draw red dot and its direction indicator
        self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR, 
                     self.red_frozen > 0, self.red_shield > 0)
        self.draw_direction_indicator(
            self.red_pos_x, self.red_pos_y, 
            self.red_dir_x, self.red_dir_y, 
            (255, 255, 0)  # Yellow
        )
        
        # Draw green dot and its direction indicator
        self.draw_dot(self.green_pos_x, self.green_pos_y, GREEN_DOT_COLOR,
                     self.green_frozen > 0, self.green_shield > 0)
        self.draw_direction_indicator(
            self.green_pos_x, self.green_pos_y, 
            self.green_dir_x, self.green_dir_y, 
            (255, 255, 0)  # Yellow
        )
        
        # Draw crosshair at mouse position for magic targeting
        mouse_screen_x, mouse_screen_y = pygame.mouse.get_pos()
        pygame.draw.line(self.screen, (255, 255, 255), 
                        (mouse_screen_x - 10, mouse_screen_y), 
                        (mouse_screen_x + 10, mouse_screen_y), 2)
        pygame.draw.line(self.screen, (255, 255, 255), 
                        (mouse_screen_x, mouse_screen_y - 10), 
                        (mouse_screen_x, mouse_screen_y + 10), 2)
        
        # Draw scores
        red_score_text = f"Red: {self.red_score}"
        green_score_text = f"Green: {self.green_score}"
        
        red_score_surf = self.score_font.render(red_score_text, True, RED_DOT_COLOR)
        green_score_surf = self.score_font.render(green_score_text, True, GREEN_DOT_COLOR)
        
        # Position scores in top corners
        self.screen.blit(red_score_surf, (20, 20))
        self.screen.blit(green_score_surf, (self.actual_width - green_score_surf.get_width() - 20, 20))
        
        # Draw magic cooldowns
        red_magic_text = f"Magic: {max(0, self.red_magic_cooldown // 60 + 1)}s" if self.red_magic_cooldown > 0 else "Magic: Ready!"
        green_magic_text = f"Magic: {max(0, self.green_magic_cooldown // 60 + 1)}s" if self.green_magic_cooldown > 0 else "Magic: Ready!"
        
        red_magic_surf = self.magic_font.render(red_magic_text, True, RED_DOT_COLOR)
        green_magic_surf = self.magic_font.render(green_magic_text, True, GREEN_DOT_COLOR)
        
        self.screen.blit(red_magic_surf, (20, 60))
        self.screen.blit(green_magic_surf, (self.actual_width - green_magic_surf.get_width() - 20, 60))
        
        # Draw status effects
        if self.red_frozen > 0:
            frozen_text = f"FROZEN: {self.red_frozen // 60 + 1}s"
            frozen_surf = self.magic_font.render(frozen_text, True, (100, 200, 255))
            self.screen.blit(frozen_surf, (20, 90))
        
        if self.red_shield > 0:
            shield_text = f"SHIELD: {self.red_shield // 60 + 1}s"
            shield_surf = self.magic_font.render(shield_text, True, (100, 200, 255))
            self.screen.blit(shield_surf, (20, 120))
        
        if self.green_frozen > 0:
            frozen_text = f"FROZEN: {self.green_frozen // 60 + 1}s"
            frozen_surf = self.magic_font.render(frozen_text, True, (100, 200, 255))
            self.screen.blit(frozen_surf, (self.actual_width - 200, 90))
        
        if self.green_shield > 0:
            shield_text = f"SHIELD: {self.green_shield // 60 + 1}s"
            shield_surf = self.magic_font.render(shield_text, True, (100, 200, 255))
            self.screen.blit(shield_surf, (self.actual_width - 200, 120))
        
        # Draw magic controls
        magic_controls = [
            "🔥MAGIC SPELLS🔥  Red: 1-6 keys | Green: Numpad 1-6",
            "1/N1: Fireball 🔥 | 2/N2: Lightning ⚡ | 3/N3: Ice Blast ❄️",
            "4/N4: Explosion 💥 | 5/N5: Shield 🛡️ | 6/N6: Teleport 🌀",
            "Aim with mouse cursor! Magic cooldown: 3 seconds"
        ]
        
        for i, text in enumerate(magic_controls):
            controls_surf = self.debug_font.render(text, True, (255, 200, 100))
            self.screen.blit(controls_surf, (self.actual_width // 2 - controls_surf.get_width() // 2, 20 + i * 25))
        
        # Draw regular game controls
        controls_text = "Red: WASD + G (Q/E rotate) | Green: Arrows + 0 (./rotate) | F3: Debug | ESC: Exit"
        controls_surf = self.debug_font.render(controls_text, True, (200, 200, 200))
        self.screen.blit(controls_surf, (self.actual_width // 2 - controls_surf.get_width() // 2, 150))
        
        # Draw win message if game is paused due to win
        if self.game_paused and self.winner:
            win_text = f"{self.winner} Wins! 🎉✨"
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
                f"Projectiles: {len(self.projectiles)}",
                f"Magic Spells: {len(self.magic_spells)}",
                f"Mouse World Pos: ({self.mouse_x:.1f}, {self.mouse_y:.1f})"
            ]
            
            for i, text in enumerate(debug_info):
                debug_surf = self.debug_font.render(text, True, (255, 255, 255))
                self.screen.blit(debug_surf, (20, 200 + i * 25))  # Positioned below other UI
        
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
                self.update_magic_spells()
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

def show_menu(screen, width, height, font):
    screen.fill((0, 0, 0))
    title = font.render("MAGIC DOT GAME", True, (255, 255, 255))
    subtitle = font.render("Press SPACE to Start", True, (200, 200, 100))
    screen.blit(title, ((width - title.get_width()) // 2, height // 3))
    screen.blit(subtitle, ((width - subtitle.get_width()) // 2, height // 2))
    pygame.display.flip()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False

def main():
    try:
        print("🎮 Starting MAGIC DOT GAME! ✨🔥⚡❄️💥🛡️🌀")
        print("Use keys 1-6 (Red) and Numpad 1-6 (Green) to cast magic spells!")
        print("Aim spells with your mouse cursor!")
        info = pygame.display.Info()
        screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
        font = pygame.font.SysFont("consolas", int(72 * (info.current_h / 1080)))
        show_menu(screen, info.current_w, info.current_h, font)
        game = DotGame()
        game.run()
    except Exception as e:
        # Print any error that occurs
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
