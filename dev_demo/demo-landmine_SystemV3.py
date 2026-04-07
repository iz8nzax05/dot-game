#!/usr/bin/env python3
import pygame
import sys
import math
import random
import time
import os

# Initialize Pygame
pygame.init()

# Screen Settings
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (50, 50, 50)
BORDER_WIDTH = 6

# Play Area Settings
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings
DOT_RADIUS = 8
RED_DOT_COLOR = (255, 0, 0)
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Landmine Settings
LANDMINE_SIZE = 20
LANDMINE_OUTLINE_COLOR = (255, 165, 0)
LANDMINE_OUTLINE_WIDTH = 3
DEATH_DISTANCE = 30.0

# Explosion Physics Settings
EXPLOSION_FORCE_BASE = 800
EXPLOSION_FORCE_RANGE = 150
EXPLOSION_KNOCKBACK_MULTIPLIER = 1.5
PHYSICS_DAMPING = 0.95

# Screen Shake Settings
SHAKE_INTENSITY_MAX = 30
SHAKE_DURATION_MAX = 60
SHAKE_DECAY_RATE = 0.9

# Particle System Settings
EXPLOSION_PARTICLE_COUNT = 50
DEBRIS_PARTICLE_COUNT = 30
FIRE_PARTICLE_COUNT = 25
SMOKE_PARTICLE_COUNT = 20

# Audio Settings
EXPLOSION_VOLUME = 0.8

# Health Bar Settings
HEALTH_BAR_WIDTH = 40
HEALTH_BAR_HEIGHT = 6
HEALTH_BAR_OFFSET_Y = 20
HEALTH_COLOR_FULL = (0, 255, 0)
HEALTH_COLOR_EMPTY = (255, 0, 0)
HEALTH_BAR_OUTLINE = (255, 255, 255)

# Pressure Plate Settings
PRESSURE_PLATE_SIZE = 30
PRESSURE_PLATE_COLOR = (0, 200, 200)  # Cyan/blue color
PRESSURE_PLATE_DELAY = 30  # Frames before explosion

# Atomic Bomb Settings
ATOMIC_BOMB_SIZE = 40
ATOMIC_BOMB_COLOR = (0, 255, 255)
ATOMIC_BOMB_OUTLINE_COLOR = (255, 255, 0)
ATOMIC_BOMB_OUTLINE_WIDTH = 5
ATOMIC_BOMB_DEATH_DISTANCE = 60.0
ATOMIC_BOMB_EXPLOSION_MULTIPLIER = 7
ATOMIC_BOMB_SHAKE_INTENSITY = SHAKE_INTENSITY_MAX * 4
ATOMIC_BOMB_SHAKE_DURATION = SHAKE_DURATION_MAX * 2
ATOMIC_BOMB_EXPLOSION_VOLUME = 1.0
ATOMIC_BOMB_SLOWMO_FRAMES = 90  # 1.5 seconds at 60fps

class Particle:
    def __init__(self, x, y, particle_type="explosion"):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.particle_type = particle_type

        if particle_type == "explosion":
            self.color = random.choice([(255, 100, 0), (255, 200, 0), (255, 255, 100)])
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(8, 20)
            self.vel_x = math.cos(angle) * speed
            self.vel_y = math.sin(angle) * speed
            self.lifetime = random.randint(40, 80)
            self.size = random.randint(3, 8)
            self.gravity = 0.15
        elif particle_type == "debris":
            self.color = random.choice([(100, 100, 100), (150, 150, 150), (200, 200, 200)])
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(5, 15)
            self.vel_x = math.cos(angle) * speed
            self.vel_y = math.sin(angle) * speed - random.uniform(3, 8)
            self.lifetime = random.randint(60, 120)
            self.size = random.randint(2, 5)
            self.gravity = 0.25
        elif particle_type == "fire":
            self.color = random.choice([(255, 0, 0), (255, 100, 0), (255, 200, 0)])
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 12)
            self.vel_x = math.cos(angle) * speed
            self.vel_y = math.sin(angle) * speed - random.uniform(2, 6)
            self.lifetime = random.randint(30, 60)
            self.size = random.randint(2, 6)
            self.gravity = 0.05
        elif particle_type == "smoke":
            self.color = random.choice([(50, 50, 50), (80, 80, 80), (120, 120, 120)])
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, 6)
            self.vel_x = math.cos(angle) * speed
            self.vel_y = math.sin(angle) * speed - random.uniform(1, 3)
            self.lifetime = random.randint(80, 150)
            self.size = random.randint(4, 10)
            self.gravity = -0.02

        self.max_lifetime = self.lifetime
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
                surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                alpha = int(255 * alpha_factor)
                fade_color = (*self.color, alpha)
                pygame.draw.circle(surf, fade_color, (size, size), size)
                screen.blit(surf, (screen_x - size, screen_y - size))

class ExplosionEffect:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.particles = []
        self.active = True
        self.explosion_timer = 0
        self.max_explosion_time = 120
        self.create_explosion_particles()
        self.create_debris_particles()
        self.create_fire_particles()
        self.create_smoke_particles()

    def create_explosion_particles(self):
        for _ in range(EXPLOSION_PARTICLE_COUNT):
            particle = Particle(self.x, self.y, "explosion")
            self.particles.append(particle)

    def create_debris_particles(self):
        for _ in range(DEBRIS_PARTICLE_COUNT):
            particle = Particle(self.x, self.y, "debris")
            self.particles.append(particle)

    def create_fire_particles(self):
        for _ in range(FIRE_PARTICLE_COUNT):
            particle = Particle(self.x, self.y, "fire")
            self.particles.append(particle)

    def create_smoke_particles(self):
        for _ in range(SMOKE_PARTICLE_COUNT):
            particle = Particle(self.x, self.y, "smoke")
            self.particles.append(particle)

    def update(self):
        self.explosion_timer += 1
        self.particles = [p for p in self.particles if p.update()]
        if self.explosion_timer >= self.max_explosion_time and len(self.particles) == 0:
            self.active = False
        return self.active

    def draw(self, screen, world_to_screen_func, scale):
        for particle in self.particles:
            particle.draw(screen, world_to_screen_func, scale)

class AudioManager:
    def __init__(self):
        self.sounds = {}
        self.load_sounds()

    def load_sounds(self):
        try:
            # Use absolute path for explosion.wav
            sound_path = os.path.join("C:\\Users\\Shadow\\Desktop\\dot_game\\dev_demo", "explosion.wav")
            if os.path.exists(sound_path):
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
                self.sounds['explosion'] = pygame.mixer.Sound(sound_path)
            else:
                print(f"Warning: explosion.wav not found at {sound_path}")
        except pygame.error:
            print("Audio system not available")
        except Exception as e:
            print(f"Could not load explosion sound: {e}")

    def play_explosion(self):
        if 'explosion' in self.sounds:
            self.sounds['explosion'].set_volume(EXPLOSION_VOLUME)
            self.sounds['explosion'].play()
        else:
            # Simple beep as fallback
            duration = 200
            freq = 440
            try:
                import winsound
                winsound.Beep(freq, duration)
            except ImportError:
                pass

    def stop_all_sounds(self):
        try:
            pygame.mixer.stop()
        except:
            pass

class LandminePart:
    def __init__(self, x, y, angle, speed, color, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.vel_x = math.cos(angle) * speed
        self.vel_y = math.sin(angle) * speed
        self.gravity = 0.0  # <-- Top-down: no gravity!
        self.lifetime = random.randint(60, 120)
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
        screen_x, screen_y = world_to_screen_func(self.x, self.y)
        pygame.draw.circle(screen, self.color, (int(screen_x), int(screen_y)), max(4, int(self.radius * scale)))

class PressurePlate:
    """Pressure plate that triggers when stepped ON (opposite of landmine)"""
    def __init__(self, x, y, size=30):
        self.x = x
        self.y = y
        self.size = size
        self.rect = pygame.Rect(x - size//2, y - size//2, size, size)
        self.active = True
        self.pressed = False
        self.trigger_timer = 0
        self.trigger_delay = PRESSURE_PLATE_DELAY  # Half second delay before explosion
        self.color = PRESSURE_PLATE_COLOR
        self.pulse_timer = 0

    def update(self):
        self.pulse_timer += 0.1
        if self.pressed and self.active:
            self.trigger_timer += 1
            if self.trigger_timer >= self.trigger_delay:
                return True  # Trigger explosion
        return False

    def check_collision(self, player_x, player_y, radius):
        if not self.active:
            return False
        distance = math.sqrt((player_x - self.x)**2 + (player_y - self.y)**2)
        was_pressed = self.pressed
        self.pressed = distance <= self.size/2 + radius
        return self.pressed and not was_pressed

    def draw(self, screen, world_to_screen, scale):
        if not self.active:
            return
        screen_x, screen_y = world_to_screen(self.x, self.y)
        scaled_size = int(self.size * scale)
        pulse = 0
        if self.pressed:
            pulse = abs(math.sin(self.pulse_timer * 5)) * 0.3
        plate_color = self.color
        if self.pressed:
            plate_color = tuple(min(255, c + 50) for c in self.color)
        glow_size = scaled_size + int(scaled_size * pulse) + 4
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        glow_color = (*self.color[:3], 100)
        pygame.draw.rect(glow_surf, glow_color, (glow_size//2, glow_size//2, glow_size, glow_size), 0, 5)
        screen.blit(glow_surf, (screen_x - glow_size, screen_y - glow_size))
        plate_rect = pygame.Rect(
            screen_x - scaled_size//2,
            screen_y - scaled_size//2,
            scaled_size, scaled_size
        )
        pygame.draw.rect(screen, plate_color, plate_rect, 0, 5)
        grid_color = (0, 150, 150)
        line_width = max(1, int(2 * scale))
        gap = scaled_size // 4
        for i in range(1, 3):
            line_y = screen_y - scaled_size//2 + gap * i
            pygame.draw.line(screen, grid_color,
                           (screen_x - scaled_size//2 + 4, line_y),
                           (screen_x + scaled_size//2 - 4, line_y),
                           line_width)
        for i in range(1, 3):
            line_x = screen_x - scaled_size//2 + gap * i
            pygame.draw.line(screen, grid_color,
                           (line_x, screen_y - scaled_size//2 + 4),
                           (line_x, screen_y + scaled_size//2 - 4),
                           line_width)
        if self.pressed:
            warning_size = max(1, int(3 * scale))
            warning_color = (255, 255, 0)
            pulse_size = int(warning_size * (1 + pulse * 2))
            corners = [
                (screen_x - scaled_size//2, screen_y - scaled_size//2),
                (screen_x + scaled_size//2, screen_y - scaled_size//2),
                (screen_x - scaled_size//2, screen_y + scaled_size//2),
                (screen_x + scaled_size//2, screen_y + scaled_size//2),
            ]
            for corner in corners:
                pygame.draw.circle(screen, warning_color, corner, pulse_size)
        if self.pressed:
            percentage = min(1.0, self.trigger_timer / self.trigger_delay)
            timer_width = int(scaled_size * percentage)
            timer_height = max(4, int(3 * scale))
            timer_y = screen_y + scaled_size//2 + timer_height * 2
            bg_rect = pygame.Rect(
                screen_x - scaled_size//2,
                timer_y,
                scaled_size,
                timer_height
            )
            pygame.draw.rect(screen, (50, 50, 50), bg_rect, 0, 2)
            if timer_width > 0:
                fill_rect = pygame.Rect(
                    screen_x - scaled_size//2,
                    timer_y,
                    timer_width,
                    timer_height
                )
                r = int(255 * percentage)
                g = int(255 * (1 - percentage))
                b = 0
                fill_color = (r, g, b)
                pygame.draw.rect(screen, fill_color, fill_rect, 0, 2)

class AtomicBomb:
    def __init__(self, x, y, size=ATOMIC_BOMB_SIZE):
        self.x = x
        self.y = y
        self.size = size
        self.active = True

    def check_collision(self, player_x, player_y, radius):
        if not self.active:
            return False
        distance = math.sqrt((player_x - self.x) ** 2 + (player_y - self.y) ** 2)
        return distance <= ATOMIC_BOMB_DEATH_DISTANCE + radius

    def draw(self, screen, world_to_screen, scale):
        if not self.active:
            return
        screen_x, screen_y = world_to_screen(self.x, self.y)
        scaled_size = int(self.size * scale)
        outline_width = max(2, int(ATOMIC_BOMB_OUTLINE_WIDTH * scale))
        # Draw bomb body
        pygame.draw.circle(screen, ATOMIC_BOMB_COLOR, (screen_x, screen_y), scaled_size)
        # Draw outline
        pygame.draw.circle(screen, ATOMIC_BOMB_OUTLINE_COLOR, (screen_x, screen_y), scaled_size, outline_width)
        # Draw warning symbol
        warning_size = int(scaled_size * 0.5)
        pygame.draw.line(screen, (255, 0, 0), (screen_x, screen_y - warning_size), (screen_x, screen_y + warning_size), outline_width)
        pygame.draw.line(screen, (255, 0, 0), (screen_x - warning_size, screen_y), (screen_x + warning_size, screen_y), outline_width)

class AtomicExplosionEffect:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.particles = []
        self.active = True
        self.explosion_timer = 0
        self.max_explosion_time = 180  # Longer for atomic bomb
        self.create_explosion_particles()
        self.create_debris_particles()
        self.create_fire_particles()
        self.create_smoke_particles()

    def create_explosion_particles(self):
        for _ in range(EXPLOSION_PARTICLE_COUNT * 4):
            particle = Particle(self.x, self.y, "explosion")
            self.particles.append(particle)

    def create_debris_particles(self):
        for _ in range(DEBRIS_PARTICLE_COUNT * 3):
            particle = Particle(self.x, self.y, "debris")
            self.particles.append(particle)

    def create_fire_particles(self):
        for _ in range(FIRE_PARTICLE_COUNT * 3):
            particle = Particle(self.x, self.y, "fire")
            self.particles.append(particle)

    def create_smoke_particles(self):
        for _ in range(SMOKE_PARTICLE_COUNT * 5):
            particle = Particle(self.x, self.y, "smoke")
            self.particles.append(particle)

    def update(self):
        self.explosion_timer += 1
        self.particles = [p for p in self.particles if p.update()]
        if self.explosion_timer >= self.max_explosion_time and len(self.particles) == 0:
            self.active = False
        return self.active

    def draw(self, screen, world_to_screen_func, scale):
        for particle in self.particles:
            particle.draw(screen, world_to_screen_func, scale)

class Landmine:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = LANDMINE_SIZE
        self.active = True

    def draw(self, screen, world_to_screen, scale):
        if not self.active:
            return
        screen_x, screen_y = world_to_screen(self.x, self.y)
        scaled_size = max(4, int(self.size * scale))
        landmine_rect = pygame.Rect(
            screen_x - scaled_size // 2,
            screen_y - scaled_size // 2,
            scaled_size,
            scaled_size
        )
        pygame.draw.rect(screen, (255, 255, 0), landmine_rect)
        outline_width = max(1, int(LANDMINE_OUTLINE_WIDTH * scale))
        pygame.draw.rect(screen, LANDMINE_OUTLINE_COLOR, landmine_rect, outline_width)
        center_size = max(2, scaled_size // 4)
        pygame.draw.circle(screen, (255, 0, 0), (screen_x, screen_y), center_size)

class LandmineDemoGame:
    def __init__(self):
        # Fullscreen setup
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Landmine Demo - Enhanced Physics & Effects")

        # Scaling
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2

        # Fonts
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

        # Audio
        self.audio_manager = AudioManager()

        # Player
        self.red_pos_x = 100
        self.red_pos_y = 520
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0

        # Landmine
        center_x = PLAY_AREA_WIDTH // 2
        center_y = PLAY_AREA_HEIGHT // 2
        self.landmine_x = center_x
        self.landmine_y = center_y

        # Pressure plate (opposite side of screen)
        self.pressure_plate = PressurePlate(
            PLAY_AREA_WIDTH - 300,
            PLAY_AREA_HEIGHT // 2,
            PRESSURE_PLATE_SIZE
        )

        atomic_bomb_x = (self.red_pos_x + (PLAY_AREA_WIDTH // 2)) // 2
        atomic_bomb_y = (self.red_pos_y + (PLAY_AREA_HEIGHT // 2)) // 2
        self.atomic_bomb = AtomicBomb(atomic_bomb_x, atomic_bomb_y)

        # Health and state
        self.player_health = 1
        self.is_dead = False
        self.death_message_displayed = False

        # Explosion
        self.explosion_active = False
        self.explosion_effect = None
        self.player_in_explosion = False
        self.explosion_knockback_vel_x = 0
        self.explosion_knockback_vel_y = 0

        # Screen shake
        self.shake_time_left = 0
        self.shake_intensity = 0
        self.current_shake_offset = (0, 0)

        # Game state
        self.game_paused_by_explosion = False
        self.explosion_death_timer = 0

        # Debug
        self.debug_mode = False
        self.f3_was_pressed = False

        # Track if player was on landmine last frame
        self.was_on_landmine = False

        # Landmine parts
        self.landmine_parts = []

        # Atomic bomb/explosion state (add these lines)
        self.atomic_explosion_active = False
        self.atomic_explosion_effect = None
        self.atomic_bomb_slowmo = False
        self.atomic_bomb_slowmo_timer = 0

        # Clock
        self.clock = pygame.time.Clock()

    def reset_game(self):
        self.red_pos_x = 100
        self.red_pos_y = 520
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0
        self.player_health = 1
        self.is_dead = False
        self.death_message_displayed = False
        self.explosion_active = False
        self.explosion_effect = None
        self.player_in_explosion = False
        self.explosion_knockback_vel_x = 0
        self.explosion_knockback_vel_y = 0
        self.shake_time_left = 0
        self.shake_intensity = 0
        self.current_shake_offset = (0, 0)
        self.game_paused_by_explosion = False
        self.explosion_death_timer = 0
        self.audio_manager.stop_all_sounds()
        self.was_on_landmine = False
        self.landmine_parts = []
        self.death_by_pressure_plate = False
        # Reset pressure plate
        self.pressure_plate = PressurePlate(
            PLAY_AREA_WIDTH - 300,
            PLAY_AREA_HEIGHT // 2,
            PRESSURE_PLATE_SIZE
        )
        # Reset atomic bomb
        atomic_bomb_x = (self.red_pos_x + (PLAY_AREA_WIDTH // 2)) // 2
        atomic_bomb_y = (self.red_pos_y + (PLAY_AREA_HEIGHT // 2)) // 2
        self.atomic_bomb = AtomicBomb(atomic_bomb_x, atomic_bomb_y)
        self.atomic_explosion_active = False
        self.atomic_explosion_effect = None
        self.atomic_bomb_slowmo = False
        self.atomic_bomb_slowmo_timer = 0

    def calculate_explosion_force(self, player_x, player_y, landmine_x, landmine_y):
        dx = player_x - landmine_x
        dy = player_y - landmine_y
        distance = math.sqrt(dx*dx + dy*dy)
        if distance == 0:
            angle = random.uniform(0, 2 * math.pi)
            dx = math.cos(angle)
            dy = math.sin(angle)
            distance = 1
        else:
            dx /= distance
            dy /= distance
        if distance > EXPLOSION_FORCE_RANGE:
            force = 0
        else:
            force_factor = max(0, (EXPLOSION_FORCE_RANGE - distance) / EXPLOSION_FORCE_RANGE)
            force = EXPLOSION_FORCE_BASE * (force_factor ** 2) * EXPLOSION_KNOCKBACK_MULTIPLIER
        knockback_vel_x = dx * force / 100
        knockback_vel_y = dy * force / 100
        return knockback_vel_x, knockback_vel_y

    def trigger_explosion(self):
        self.explosion_knockback_vel_x, self.explosion_knockback_vel_y = self.calculate_explosion_force(
            self.red_pos_x, self.red_pos_y, self.landmine_x, self.landmine_y
        )
        self.explosion_effect = ExplosionEffect(self.landmine_x, self.landmine_y)
        self.explosion_active = True
        self.player_in_explosion = True
        self.start_screen_shake(SHAKE_DURATION_MAX, SHAKE_INTENSITY_MAX)
        self.audio_manager.play_explosion()
        self.player_health = 0

        # --- Landmine breaks into parts ---
        self.landmine_parts = []
        mine_radius = LANDMINE_SIZE // 2
        num_parts = 8
        part_colors = [
            (60, 60, 60),  # body
            LANDMINE_OUTLINE_COLOR,  # outline
            (180, 0, 0),   # red center
            (200, 200, 200), # metallic
        ]
        for i in range(num_parts):
            angle = math.radians(i * (360 / num_parts))
            speed = random.uniform(12, 22)
            color = part_colors[i % len(part_colors)]
            radius = random.randint(10, 16)
            part = LandminePart(self.landmine_x, self.landmine_y, angle, speed, color, radius)
            self.landmine_parts.append(part)

    def start_screen_shake(self, duration, intensity):
        self.shake_time_left = duration
        self.shake_intensity = intensity

    def update_screen_shake(self):
        if self.shake_time_left > 0:
            self.shake_time_left -= 1
            self.shake_intensity *= SHAKE_DECAY_RATE
            offset_x = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            offset_y = random.randint(-int(self.shake_intensity), int(self.shake_intensity))
            self.current_shake_offset = (offset_x, offset_y)
        else:
            self.current_shake_offset = (0, 0)
            self.shake_intensity = 0

    def update_explosion_physics(self):
        if self.player_in_explosion and not self.game_paused_by_explosion:
            self.red_vel_x = self.explosion_knockback_vel_x
            self.red_vel_y = self.explosion_knockback_vel_y
            self.explosion_knockback_vel_x *= PHYSICS_DAMPING
            self.explosion_knockback_vel_y *= PHYSICS_DAMPING
            self.red_pos_x += self.red_vel_x
            self.red_pos_y += self.red_vel_y
            if self.red_pos_x < DOT_RADIUS + BORDER_WIDTH:
                self.red_pos_x = DOT_RADIUS + BORDER_WIDTH
                self.red_vel_x = -self.red_vel_x * 0.6
                self.explosion_knockback_vel_x = -self.explosion_knockback_vel_x * 0.6
            elif self.red_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
                self.red_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
                self.red_vel_x = -self.red_vel_x * 0.6
                self.explosion_knockback_vel_x = -self.explosion_knockback_vel_x * 0.6
            if self.red_pos_y < DOT_RADIUS + BORDER_WIDTH:
                self.red_pos_y = DOT_RADIUS + BORDER_WIDTH
                self.red_vel_y = -self.red_vel_y * 0.6
                self.explosion_knockback_vel_y = -self.explosion_knockback_vel_y * 0.6
            elif self.red_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
                self.red_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
                self.red_vel_y = -self.red_vel_y * 0.6
                self.explosion_knockback_vel_y = -self.explosion_knockback_vel_y * 0.6

        # Update landmine parts
        if self.explosion_active:
            self.landmine_parts = [p for p in self.landmine_parts if p.update()]

    def check_explosion_complete(self):
        if self.explosion_active and self.explosion_effect:
            if not self.explosion_effect.active and len(self.landmine_parts) == 0:
                self.game_paused_by_explosion = True
                self.is_dead = True
                self.death_message_displayed = True
                self.audio_manager.stop_all_sounds()

    def check_landmine_collision(self):
        if self.is_dead or self.explosion_active:
            return
        distance = math.sqrt((self.red_pos_x - self.landmine_x)**2 + (self.red_pos_y - self.landmine_y)**2)
        on_landmine = distance <= DEATH_DISTANCE
        # Explode when player gets OFF the landmine
        if self.was_on_landmine and not on_landmine:
            self.trigger_explosion()
        self.was_on_landmine = on_landmine

    def world_to_screen(self, x, y):
        screen_x = int(x * self.scale + self.offset_x + self.current_shake_offset[0])
        screen_y = int(y * self.scale + self.offset_y + self.current_shake_offset[1])
        return screen_x, screen_y

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            return False
        if self.is_dead and self.game_paused_by_explosion:
            if keys[pygame.K_SPACE]:
                self.reset_game()
            return True
        if not self.explosion_active and not self.game_paused_by_explosion:
            f3_is_pressed = keys[pygame.K_F3]
            if f3_is_pressed and not self.f3_was_pressed:
                self.debug_mode = not self.debug_mode
            self.f3_was_pressed = f3_is_pressed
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
            self.red_vel_x += red_accel_x
            self.red_vel_y += red_accel_y
            if red_accel_x == 0 and red_accel_y == 0:
                self.red_vel_x *= 0.9
                self.red_vel_y *= 0.9
            red_speed = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
            if red_speed > DOT_MAX_SPEED:
                scale_factor = DOT_MAX_SPEED / red_speed
                self.red_vel_x *= scale_factor
                self.red_vel_y *= scale_factor
            self.red_pos_x += self.red_vel_x
            self.red_pos_y += self.red_vel_y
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
            if red_speed > 0.5:
                length = math.sqrt(self.red_vel_x**2 + self.red_vel_y**2)
                if length > 0:
                    self.red_dir_x = self.red_vel_x / length
                    self.red_dir_y = self.red_vel_y / length
            self.check_landmine_collision()
            self.check_pressure_plate_collision()
            self.check_atomic_bomb_collision()
        return True

    def check_pressure_plate_collision(self):
        if self.is_dead or self.explosion_active:
            return
        # Check if player steps on the plate
        triggered = self.pressure_plate.check_collision(self.red_pos_x, self.red_pos_y, DOT_RADIUS)
        # If pressed, update timer
        if self.pressure_plate.pressed:
            if self.pressure_plate.update():
                self.trigger_pressure_plate_explosion()
        else:
            # Reset timer if stepped off before triggering
            self.pressure_plate.trigger_timer = 0

    def trigger_pressure_plate_explosion(self):
        self.explosion_knockback_vel_x, self.explosion_knockback_vel_y = self.calculate_explosion_force(
            self.red_pos_x, self.red_pos_y, self.pressure_plate.x, self.pressure_plate.y
        )
        self.explosion_effect = ExplosionEffect(self.pressure_plate.x, self.pressure_plate.y)
        self.explosion_active = True
        self.player_in_explosion = True
        self.start_screen_shake(SHAKE_DURATION_MAX, SHAKE_INTENSITY_MAX)
        self.audio_manager.play_explosion()
        self.player_health = 0
        self.death_by_pressure_plate = True
        self.pressure_plate.active = False

    def trigger_atomic_bomb_explosion(self):
        # Massive knockback, screen shake, slowmo, and super loud
        dx = self.red_pos_x - self.atomic_bomb.x
        dy = self.red_pos_y - self.atomic_bomb.y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance == 0:
            angle = random.uniform(0, 2 * math.pi)
            dx = math.cos(angle)
            dy = math.sin(angle)
            distance = 1
        else:
            dx /= distance
            dy /= distance
        force = EXPLOSION_FORCE_BASE * ATOMIC_BOMB_EXPLOSION_MULTIPLIER * 2
        self.explosion_knockback_vel_x = dx * force / 100
        self.explosion_knockback_vel_y = dy * force / 100
        self.atomic_explosion_effect = AtomicExplosionEffect(self.atomic_bomb.x, self.atomic_bomb.y)
        self.atomic_explosion_active = True
        self.player_in_explosion = True
        self.start_screen_shake(ATOMIC_BOMB_SHAKE_DURATION, ATOMIC_BOMB_SHAKE_INTENSITY)
        self.audio_manager.play_explosion()
        # Play extra loud atomic bomb sound if available
        if 'explosion' in self.audio_manager.sounds:
            self.audio_manager.sounds['explosion'].set_volume(ATOMIC_BOMB_EXPLOSION_VOLUME)
            self.audio_manager.sounds['explosion'].play(maxtime=2000)
        self.player_health = 0
        self.is_dead = True
        self.death_message_displayed = True
        self.atomic_bomb.active = False
        self.atomic_bomb_slowmo = True
        self.atomic_bomb_slowmo_timer = ATOMIC_BOMB_SLOWMO_FRAMES

    def update_atomic_bomb_physics(self):
        if self.player_in_explosion and self.atomic_explosion_active:
            self.red_vel_x = self.explosion_knockback_vel_x
            self.red_vel_y = self.explosion_knockback_vel_y
            self.explosion_knockback_vel_x *= PHYSICS_DAMPING
            self.explosion_knockback_vel_y *= PHYSICS_DAMPING
            self.red_pos_x += self.red_vel_x
            self.red_pos_y += self.red_vel_y
            if self.red_pos_x < DOT_RADIUS + BORDER_WIDTH:
                self.red_pos_x = DOT_RADIUS + BORDER_WIDTH
                self.red_vel_x = -self.red_vel_x * 0.6
                self.explosion_knockback_vel_x = -self.explosion_knockback_vel_x * 0.6
            elif self.red_pos_x > PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH:
                self.red_pos_x = PLAY_AREA_WIDTH - DOT_RADIUS - BORDER_WIDTH
                self.red_vel_x = -self.red_vel_x * 0.6
                self.explosion_knockback_vel_x = -self.explosion_knockback_vel_x * 0.6
            if self.red_pos_y < DOT_RADIUS + BORDER_WIDTH:
                self.red_pos_y = DOT_RADIUS + BORDER_WIDTH
                self.red_vel_y = -self.red_vel_y * 0.6
                self.explosion_knockback_vel_y = -self.explosion_knockback_vel_y * 0.6
            elif self.red_pos_y > PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH:
                self.red_pos_y = PLAY_AREA_HEIGHT - DOT_RADIUS - BORDER_WIDTH
                self.red_vel_y = -self.red_vel_y * 0.6
                self.explosion_knockback_vel_y = -self.explosion_knockback_vel_y * 0.6

    def check_atomic_bomb_collision(self):
        if self.is_dead or self.atomic_explosion_active:
            return
        if self.atomic_bomb.check_collision(self.red_pos_x, self.red_pos_y, DOT_RADIUS):
            self.trigger_atomic_bomb_explosion()

    def check_atomic_explosion_complete(self):
        if self.atomic_explosion_active and self.atomic_explosion_effect:
            if not self.atomic_explosion_effect.active:
                self.atomic_explosion_active = False
                self.player_in_explosion = False
                self.audio_manager.stop_all_sounds()
                self.game_paused_by_explosion = True  # <-- Add this line

    def draw_play_area(self):
        # Draw the play area border
        rect = pygame.Rect(
            self.offset_x, self.offset_y,
            PLAY_AREA_WIDTH * self.scale,
            PLAY_AREA_HEIGHT * self.scale
        )
        pygame.draw.rect(self.screen, BORDER_COLOR, rect, BORDER_WIDTH)

    # --- 1. Classic Dot Drawing Function ---
    def draw_dot(self, x, y, color):
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (highlight_x, highlight_y), max(1, scaled_radius // 3))

    # --- 2. Classic Health Bar Above Player ---
    def draw_health_bar_hologram(self, x, y):
        screen_x, screen_y = self.world_to_screen(x, y)
        bar_width = int(HEALTH_BAR_WIDTH * self.scale)
        bar_height = int(HEALTH_BAR_HEIGHT * self.scale)
        bar_x = screen_x - bar_width // 2
        bar_y = screen_y - int(HEALTH_BAR_OFFSET_Y * self.scale)
        # Background
        pygame.draw.rect(self.screen, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height))
        # Health fill (always show at least 4px)
        if self.player_health > 0:
            fill_width = max(4, int(bar_width * self.player_health))
            pygame.draw.rect(self.screen, HEALTH_COLOR_FULL, (bar_x, bar_y, fill_width, bar_height))
        else:
            pygame.draw.rect(self.screen, HEALTH_COLOR_EMPTY, (bar_x, bar_y, 4, bar_height))
        # (No outline drawn)

    # --- 3. Classic Health Bar in Top-Left Corner ---
    def draw_screen_health_display(self):
        bar_width = int(HEALTH_BAR_WIDTH * self.scale * 1.5)
        bar_height = int(HEALTH_BAR_HEIGHT * self.scale * 1.5)
        bar_x = 30
        bar_y = 30
        pygame.draw.rect(self.screen, (40, 40, 40), (bar_x, bar_y, bar_width, bar_height))
        fill_width = int(bar_width * max(0, self.player_health))
        pygame.draw.rect(self.screen, HEALTH_COLOR_FULL if self.player_health > 0 else HEALTH_COLOR_EMPTY, (bar_x, bar_y, fill_width, bar_height))
        pygame.draw.rect(self.screen, HEALTH_BAR_OUTLINE, (bar_x, bar_y, bar_width, bar_height), 2)
        text = f"Health: {max(0, int(self.player_health * 100))}%"
        color = HEALTH_COLOR_FULL if self.player_health > 0 else HEALTH_COLOR_EMPTY
        surf = self.score_font.render(text, True, color)
        self.screen.blit(surf, (bar_x + bar_width + 16, bar_y - 2))

    # --- 4. Classic Landmine Drawing (with bolts) ---
    # In your main loop, replace the landmine drawing block with the following code:
    # (This code should be placed inside the main loop where 'game' is defined)
    # if not game.explosion_active:
    #     center = game.world_to_screen(game.landmine_x, game.landmine_y)
    #     base_radius = int(LANDMINE_SIZE * game.scale)
    #     pygame.draw.circle(game.screen, (60, 60, 60), center, base_radius)
    #     pygame.draw.circle(game.screen, LANDMINE_OUTLINE_COLOR, center, base_radius, LANDMINE_OUTLINE_WIDTH)
    #     pygame.draw.circle(game.screen, (180, 0, 0), center, int(base_radius * 0.4))
    #     for i in range(8):
    #         angle = i * (2 * math.pi / 8)
    #         bolt_x = int(center[0] + math.cos(angle) * base_radius * 0.8)
    #         bolt_y = int(center[1] + math.sin(angle) * base_radius * 0.8)
    #         pygame.draw.circle(game.screen, (200, 200, 200), (bolt_x, bolt_y), max(2, int(4 * game.scale)))

    # --- 5. Classic Dot Player Drawing in Main Loop ---
    # Replace your player drawing line with:
    # game.draw_dot(game.red_pos_x, game.red_pos_y, RED_DOT_COLOR)

    # --- 6. Classic Grid Background ---
    def draw_grid_background(self):
        grid_color = (30, 30, 30)
        grid_spacing = int(100 * self.scale)
        for x in range(0, PLAY_AREA_WIDTH + 1, 100):
            screen_x1, screen_y1 = self.world_to_screen(x, 0)
            screen_x2, screen_y2 = self.world_to_screen(x, PLAY_AREA_HEIGHT)
            pygame.draw.line(self.screen, grid_color, (screen_x1, screen_y1), (screen_x2, screen_y2), 1)
        for y in range(0, PLAY_AREA_HEIGHT + 1, 100):
            screen_x1, screen_y1 = self.world_to_screen(0, y)
            screen_x2, screen_y2 = self.world_to_screen(PLAY_AREA_WIDTH, y)
            pygame.draw.line(self.screen, grid_color, (screen_x1, screen_y1), (screen_x2, screen_y2), 1)

    # --- 7. Classic UI and Debug Info (optional, for overlays) ---
    def draw_ui(self):
        title_text = "Landmine Demo - Simple Foundation"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        instructions = [
            "WASD: Move Red Dot | F3: Debug Info | ESC: Exit",
            "Simple foundation - landmine does nothing yet"
        ]
        for i, instruction in enumerate(instructions):
            instruction_surf = self.debug_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(instruction_surf, (self.actual_width // 2 - instruction_surf.get_width() // 2, 60 + i * 30))

    def draw_debug_info(self):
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
            f"Position: ({self.landmine_x}, {self.landmine_y})",
            "",
            "=== DISTANCE ===",
            f"Distance to landmine: {math.sqrt((self.red_pos_x - self.landmine_x)**2 + (self.red_pos_y - self.landmine_y)**2):.1f}",
            "",
            "=== CONTROLS ===",
            "WASD: Move Player",
            "F3: Toggle Debug",
            "ESC: Exit"
        ]
        start_x = self.actual_width - 350
        start_y = 20
        for i, text in enumerate(debug_info):
            if text.startswith("==="):
                color = (255, 255, 0)
            elif text == "":
                continue
            else:
                color = (255, 255, 255)
            debug_surf = self.small_font.render(text, True, color)
            self.screen.blit(debug_surf, (start_x, start_y + i * 20))

    def draw_death_screen(self):
        if not self.is_dead:
            return
        overlay = pygame.Surface((self.actual_width, self.actual_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        dead_text = "DEAD"
        dead_surf = self.title_font.render(dead_text, True, (255, 0, 0))
        dead_x = (self.actual_width - dead_surf.get_width()) // 2
        self.screen.blit(dead_surf, (dead_x, 50))
        reset_text = "Press SPACE to reset"
        reset_surf = self.score_font.render(reset_text, True, (255, 255, 255))
        reset_x = (self.actual_width - reset_surf.get_width()) // 2
        reset_y = self.actual_height // 2
        self.screen.blit(reset_surf, (reset_x, reset_y))

def run_demo():
    game = LandmineDemoGame()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        running = game.handle_input()
        game.update_screen_shake()
        # Atomic bomb slowmo
        slowmo = False
        if game.atomic_bomb_slowmo:
            if game.atomic_bomb_slowmo_timer > 0:
                game.atomic_bomb_slowmo_timer -= 1
                slowmo = True
            else:
                game.atomic_bomb_slowmo = False
        # Explosion updates
        if game.atomic_explosion_active:
            if game.atomic_explosion_effect:
                game.atomic_explosion_effect.update()
            game.update_atomic_bomb_physics()
            game.check_atomic_explosion_complete()
        if game.explosion_active:
            if game.explosion_effect:
                game.explosion_effect.update()
            game.update_explosion_physics()
            game.check_explosion_complete()
        # Drawing
        game.screen.fill(BACKGROUND_COLOR)
        game.draw_grid_background()
        game.draw_play_area()

        # Draw landmine (if not exploded)
        if not game.explosion_active:
            center = game.world_to_screen(game.landmine_x, game.landmine_y)
            base_radius = int(LANDMINE_SIZE * game.scale)
            pygame.draw.circle(game.screen, (60, 60, 60), center, base_radius)
            pygame.draw.circle(game.screen, LANDMINE_OUTLINE_COLOR, center, base_radius, LANDMINE_OUTLINE_WIDTH)
            pygame.draw.circle(game.screen, (180, 0, 0), center, int(base_radius * 0.4))
            for i in range(8):
                angle = i * (2 * math.pi / 8)
                bolt_x = int(center[0] + math.cos(angle) * base_radius * 0.8)
                bolt_y = int(center[1] + math.sin(angle) * base_radius * 0.8)
                pygame.draw.circle(game.screen, (200, 200, 200), (bolt_x, bolt_y), max(2, int(4 * game.scale)))

        # Draw landmine parts (if exploded)
        for part in game.landmine_parts:
            part.draw(game.screen, game.world_to_screen, game.scale)

        # Draw pressure plate
        game.pressure_plate.draw(game.screen, game.world_to_screen, game.scale)

        # Draw atomic bomb
        game.atomic_bomb.draw(game.screen, game.world_to_screen, game.scale)

        # Draw player (classic glowing dot)
        game.draw_dot(game.red_pos_x, game.red_pos_y, RED_DOT_COLOR)

        # Draw atomic explosion effect
        if game.atomic_explosion_active and game.atomic_explosion_effect:
            game.atomic_explosion_effect.draw(game.screen, game.world_to_screen, game.scale)
        # Draw landmine explosion effect
        if game.explosion_active and game.explosion_effect:
            game.explosion_effect.draw(game.screen, game.world_to_screen, game.scale)

        # Draw health bar above player
        game.draw_health_bar_hologram(game.red_pos_x, game.red_pos_y)
        # Draw health bar in top-left
        game.draw_screen_health_display()
        # Draw UI and debug info
        game.draw_ui()
        game.draw_debug_info()
        # Draw death screen if needed
        game.draw_death_screen()
        pygame.display.flip()
        # Slowmo effect: reduce FPS
        if slowmo:
            game.clock.tick(15)
        else:
            game.clock.tick(60)
    pygame.quit()

if __name__ == "__main__":
    run_demo()
