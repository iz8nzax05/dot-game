#!/usr/bin/env python3
"""
Professional Main Menu System for Dot Game with Secret Dev Access
Enhanced version of src/start_menu.py
"""

import pygame
import random
import math
import os
import json
import subprocess
import sys
from pathlib import Path
import glob
import importlib.util
import traceback
import re

# Get the base directory (dot_game folder) for resolving paths
# __file__ is src/start_menu.py, so parent.parent = dot_game folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Color scheme for professional look
BG_COLOR = (8, 12, 20)
UI_PRIMARY = (25, 35, 50)
UI_SECONDARY = (35, 45, 65)
UI_ACCENT = (70, 130, 220)
UI_ACCENT_HOVER = (90, 150, 240)
UI_SUCCESS = (50, 180, 80)
UI_TEXT = (220, 230, 250)
UI_TEXT_DIM = (150, 160, 180)
UI_BORDER = (60, 70, 90)

# Dev access colors
DEV_ACCESS_COLOR = (255, 100, 100)
PASSWORD_BOX_COLOR = (40, 40, 60)

class Star:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.reset()

    def reset(self):
        self.x = random.randint(0, self.width)
        self.y = random.randint(0, self.height)
        self.size = random.choice([1, 1, 1, 2])
        self.brightness = random.randint(120, 255)
        self.twinkle_speed = random.uniform(0.01, 0.03)
        self.twinkle_offset = random.uniform(0, 2 * math.pi)

    def update(self):
        self.brightness = 150 + int(50 * math.sin(pygame.time.get_ticks() * self.twinkle_speed + self.twinkle_offset))
        self.brightness = max(80, min(255, self.brightness))

    def draw(self, screen):
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)

class MenuButton:
    def __init__(self, x, y, width, height, text, font, enabled=True):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.enabled = enabled
        self.hovered = False
        self.pressed = False
        self.hover_animation = 0.0
        self.click_animation = 0.0

    def update(self, mouse_pos, mouse_pressed):
        if self.enabled:
            self.hovered = self.rect.collidepoint(mouse_pos)
            self.pressed = self.hovered and mouse_pressed
        else:
            self.hovered = False
            self.pressed = False
        
        # Smooth animations
        target_hover = 1.0 if self.hovered else 0.0
        target_click = 1.0 if self.pressed else 0.0
        self.hover_animation += (target_hover - self.hover_animation) * 0.15
        self.click_animation += (target_click - self.click_animation) * 0.3

    def draw(self, screen):
        # Calculate colors based on state
        if not self.enabled:
            bg_color = UI_PRIMARY
            border_color = UI_BORDER
            text_color = UI_TEXT_DIM
        elif (self.text == "PLAY" and hasattr(self, 'play_enabled') and self.play_enabled) or (self.text == "START"):
            # Special green color for enabled play/start button
            base_color = UI_SUCCESS
            hover_color = (70, 200, 100)
            bg_color = self._lerp_color(base_color, hover_color, self.hover_animation)
            border_color = self._lerp_color((80, 140, 100), (100, 220, 120), self.hover_animation)
            text_color = (255, 255, 255)
        elif self.text == "DEV":
            # Special red color for dev button
            base_color = DEV_ACCESS_COLOR
            hover_color = (255, 150, 150)
            bg_color = self._lerp_color(base_color, hover_color, self.hover_animation)
            border_color = self._lerp_color((200, 50, 50), (255, 100, 100), self.hover_animation)
            text_color = (255, 255, 255)
        else:
            base_color = UI_PRIMARY
            hover_color = UI_ACCENT
            bg_color = self._lerp_color(base_color, hover_color, self.hover_animation)
            border_color = self._lerp_color(UI_BORDER, UI_ACCENT_HOVER, self.hover_animation)
            text_color = self._lerp_color(UI_TEXT, (255, 255, 255), self.hover_animation)
        
        # Draw button with click animation
        button_rect = self.rect.copy()
        if self.click_animation > 0:
            shrink = int(3 * self.click_animation)
            button_rect.inflate_ip(-shrink, -shrink)
        
        # Draw glow effect when hovered
        if self.hover_animation > 0.1 and self.enabled:
            glow_rect = button_rect.inflate(int(8 * self.hover_animation), int(8 * self.hover_animation))
            glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            glow_color = (*border_color[:3], int(60 * self.hover_animation))
            pygame.draw.rect(glow_surf, glow_color, glow_surf.get_rect(), border_radius=8)
            screen.blit(glow_surf, glow_rect.topleft)
        
        # Draw main button
        pygame.draw.rect(screen, bg_color, button_rect, border_radius=8)
        pygame.draw.rect(screen, border_color, button_rect, 2, border_radius=8)
        
        # Draw text
        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=button_rect.center)
        screen.blit(text_surf, text_rect)

    def _lerp_color(self, color1, color2, t):
        """Linear interpolation between two colors"""
        return tuple(int(color1[i] + (color2[i] - color1[i]) * t) for i in range(3))

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and 
                self.hovered and self.enabled)

class LevelThumbnail:
    def __init__(self, level_data, x, y, width, height):
        self.level_data = level_data
        self.rect = pygame.Rect(x, y, width, height)
        self.hovered = False
        self.selected = False
        self.hover_animation = 0.0
        self.select_animation = 0.0
        self.blur_alpha = 0.0
        
        # Load or create thumbnail image
        self.load_thumbnail()
        
    def load_thumbnail(self):
        """Load thumbnail image or create placeholder"""
        screenshot_path = BASE_DIR / f"assets/screenshots/level_{self.level_data['id']}.png"
        
        if screenshot_path.exists():
            try:
                self.image = pygame.image.load(str(screenshot_path))
                self.image = pygame.transform.scale(self.image, (self.rect.width, self.rect.height))
                self.create_blur_version()
                return
            except Exception as e:
                pass
        
        # Create placeholder
        self.create_placeholder()
        self.create_blur_version()
    
    def create_placeholder(self):
        """Create a placeholder thumbnail"""
        self.image = pygame.Surface((self.rect.width, self.rect.height))
        
        # Gradient background based on level theme
        colors = {
            'basic': [(40, 40, 60), (20, 20, 40)],
            'arena': [(60, 40, 40), (40, 20, 20)],
            'powerup': [(40, 60, 40), (20, 40, 20)],
            'challenge': [(60, 60, 40), (40, 40, 20)]
        }
        
        theme = self.level_data.get('theme', 'basic')
        color_pair = colors.get(theme, colors['basic'])
        
        # Draw gradient
        for y in range(self.rect.height):
            progress = y / self.rect.height
            color = tuple(int(color_pair[0][i] + (color_pair[1][i] - color_pair[0][i]) * progress) 
                         for i in range(3))
            pygame.draw.line(self.image, color, (0, y), (self.rect.width, y))
        
        # Add geometric pattern
        pattern_color = tuple(min(255, c + 30) for c in color_pair[1])
        for i in range(0, self.rect.width, 40):
            for j in range(0, self.rect.height, 40):
                if (i + j) % 80 == 0:
                    pygame.draw.circle(self.image, pattern_color, (i + 20, j + 20), 8, 2)
        
        # Add level number
        font = pygame.font.Font(None, 72)
        text = font.render(str(self.level_data['id']), True, (200, 200, 200))
        text_rect = text.get_rect(center=(self.rect.width // 2, self.rect.height // 2))
        self.image.blit(text, text_rect)
    
    def create_blur_version(self):
        """Create blurred version for hover effect"""
        # Multi-stage blur for better effect
        blur_surf = pygame.transform.scale(self.image, (self.rect.width // 8, self.rect.height // 8))
        blur_surf = pygame.transform.scale(blur_surf, (self.rect.width // 4, self.rect.height // 4))
        self.blur_image = pygame.transform.scale(blur_surf, (self.rect.width, self.rect.height))
    
    def update(self, mouse_pos):
        """Update thumbnail state"""
        self.hovered = self.rect.collidepoint(mouse_pos)
        
        # Smooth animations
        target_hover = 1.0 if self.hovered else 0.0
        target_select = 1.0 if self.selected else 0.0
        
        self.hover_animation += (target_hover - self.hover_animation) * 0.12
        self.select_animation += (target_select - self.select_animation) * 0.15
        self.blur_alpha = self.hover_animation
    
    def draw(self, screen):
        """Draw the thumbnail with effects"""
        # Calculate zoom effect
        zoom_factor = 1.0 + (0.15 * self.hover_animation) + (0.05 * self.select_animation)
        zoomed_size = (int(self.rect.width * zoom_factor), int(self.rect.height * zoom_factor))
        zoomed_rect = pygame.Rect(0, 0, *zoomed_size)
        zoomed_rect.center = self.rect.center
        
        # Draw selection glow
        if self.selected:
            glow_rect = zoomed_rect.inflate(12, 12)
            glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            glow_color = (*UI_ACCENT[:3], int(120 * self.select_animation))
            pygame.draw.rect(glow_surf, glow_color, glow_surf.get_rect(), border_radius=15)
            screen.blit(glow_surf, glow_rect.topleft)
        
        # Draw hover glow
        if self.hover_animation > 0.1:
            hover_glow_rect = zoomed_rect.inflate(int(6 * self.hover_animation), int(6 * self.hover_animation))
            hover_glow_surf = pygame.Surface((hover_glow_rect.width, hover_glow_rect.height), pygame.SRCALPHA)
            hover_color = (255, 255, 255, int(40 * self.hover_animation))
            pygame.draw.rect(hover_glow_surf, hover_color, hover_glow_surf.get_rect(), border_radius=12)
            screen.blit(hover_glow_surf, hover_glow_rect.topleft)
        
        # Draw border
        border_color = UI_ACCENT if self.selected else UI_BORDER
        if self.hovered:
            border_color = UI_ACCENT_HOVER
        pygame.draw.rect(screen, border_color, zoomed_rect, 3, border_radius=10)
        
        # Draw image with blur effect
        if self.blur_alpha > 0.1:
            # Draw blurred version
            blur_image = pygame.transform.scale(self.blur_image, zoomed_size)
            blur_surf = pygame.Surface(zoomed_size, pygame.SRCALPHA)
            blur_surf.blit(blur_image, (0, 0))
            blur_surf.set_alpha(int(255 * self.blur_alpha))
            screen.blit(blur_surf, zoomed_rect.topleft)
            
            # Draw normal version with reduced alpha
            normal_image = pygame.transform.scale(self.image, zoomed_size)
            normal_surf = pygame.Surface(zoomed_size, pygame.SRCALPHA)
            normal_surf.blit(normal_image, (0, 0))
            normal_surf.set_alpha(int(255 * (1.0 - self.blur_alpha * 0.7)))
            screen.blit(normal_surf, zoomed_rect.topleft)
        else:
            # Just draw normal version
            normal_image = pygame.transform.scale(self.image, zoomed_size)
            screen.blit(normal_image, zoomed_rect.topleft)
        
        # Draw level info overlay when hovered
        if self.hover_animation > 0.5:
            self.draw_info_overlay(screen, zoomed_rect)
    
    def draw_info_overlay(self, screen, rect):
        """Draw level information overlay"""
        overlay_alpha = int(180 * (self.hover_animation - 0.5) * 2)
        overlay_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay_surf.fill((0, 0, 0, overlay_alpha))
        screen.blit(overlay_surf, rect.topleft)
        
        # Level name
        font_large = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 24)
        
        name_text = font_large.render(self.level_data['name'], True, (255, 255, 255))
        name_rect = name_text.get_rect(centerx=rect.centerx, y=rect.y + 20)
        screen.blit(name_text, name_rect)
        
        # Level description
        desc_text = font_small.render(self.level_data['description'], True, (200, 200, 200))
        desc_rect = desc_text.get_rect(centerx=rect.centerx, y=name_rect.bottom + 10)
        screen.blit(desc_text, desc_rect)
        
        # Difficulty indicator
        difficulty = self.level_data.get('difficulty', 1)
        star_y = rect.bottom - 40
        star_spacing = 25
        start_x = rect.centerx - (difficulty * star_spacing) // 2
        
        for i in range(5):
            star_x = start_x + i * star_spacing
            if i < difficulty:
                color = (255, 215, 0)  # Gold
            else:
                color = (100, 100, 100)  # Gray
            
            # Draw star
            star_points = self.get_star_points(star_x, star_y, 8)
            pygame.draw.polygon(screen, color, star_points)

    def get_star_points(self, cx, cy, radius):
        """Generate points for a 5-pointed star"""
        points = []
        for i in range(10):
            angle = i * math.pi / 5
            if i % 2 == 0:
                r = radius
            else:
                r = radius * 0.4
            x = cx + r * math.cos(angle - math.pi / 2)
            y = cy + r * math.sin(angle - math.pi / 2)
            points.append((x, y))
        return points

class DemoThumbnail:
    def __init__(self, demo_data, x, y, width, height):
        self.demo_data = demo_data
        self.rect = pygame.Rect(x, y, width, height)
        self.hovered = False
        self.selected = False
        self.hover_animation = 0.0
        self.select_animation = 0.0
        
        # Create demo thumbnail image
        self.create_demo_thumbnail()
        
    def create_demo_thumbnail(self):
        """Create a thumbnail for the demo"""
        self.image = pygame.Surface((self.rect.width, self.rect.height))
        
        # Different colors for different demo types
        colors = {
            'landmine': [(60, 40, 40), (40, 20, 20)],    # Red theme
            'magic': [(40, 40, 60), (20, 20, 40)],       # Blue theme
            'shake': [(60, 60, 40), (40, 40, 20)],       # Yellow theme
            'training': [(40, 60, 40), (20, 40, 20)],    # Green theme
            'wall': [(50, 50, 50), (30, 30, 30)],        # Gray theme
        }
        
        demo_type = self.demo_data.get('type', 'default')
        color_pair = colors.get(demo_type, [(40, 40, 60), (20, 20, 40)])
        
        # Draw gradient background
        for y in range(self.rect.height):
            progress = y / self.rect.height
            color = tuple(int(color_pair[0][i] + (color_pair[1][i] - color_pair[0][i]) * progress) 
                         for i in range(3))
            pygame.draw.line(self.image, color, (0, y), (self.rect.width, y))
        
        # Add demo icon/pattern
        pattern_color = tuple(min(255, c + 50) for c in color_pair[1])
        center_x, center_y = self.rect.width // 2, self.rect.height // 2
        
        if demo_type == 'landmine':
            # Draw explosion pattern
            for i in range(8):
                angle = i * math.pi / 4
                x1 = center_x + int(20 * math.cos(angle))
                y1 = center_y + int(20 * math.sin(angle))
                x2 = center_x + int(40 * math.cos(angle))
                y2 = center_y + int(40 * math.sin(angle))
                pygame.draw.line(self.image, pattern_color, (x1, y1), (x2, y2), 3)
        elif demo_type == 'magic':
            # Draw star pattern
            points = []
            for i in range(10):
                angle = i * math.pi / 5
                radius = 30 if i % 2 == 0 else 15
                x = center_x + int(radius * math.cos(angle - math.pi / 2))
                y = center_y + int(radius * math.sin(angle - math.pi / 2))
                points.append((x, y))
            pygame.draw.polygon(self.image, pattern_color, points)
        else:
            # Default circle pattern
            pygame.draw.circle(self.image, pattern_color, (center_x, center_y), 25, 3)
        
        # Add demo name
        font = pygame.font.Font(None, 36)
        text = font.render(self.demo_data['name'], True, (200, 200, 200))
        text_rect = text.get_rect(center=(center_x, center_y + 60))
        self.image.blit(text, text_rect)
    
    def update(self, mouse_pos):
        """Update thumbnail state"""
        self.hovered = self.rect.collidepoint(mouse_pos)
        
        # Smooth animations
        target_hover = 1.0 if self.hovered else 0.0
        target_select = 1.0 if self.selected else 0.0
        
        self.hover_animation += (target_hover - self.hover_animation) * 0.12
        self.select_animation += (target_select - self.select_animation) * 0.15
    
    def draw(self, screen):
        """Draw the thumbnail with effects"""
        # Calculate zoom effect
        zoom_factor = 1.0 + (0.1 * self.hover_animation) + (0.05 * self.select_animation)
        zoomed_size = (int(self.rect.width * zoom_factor), int(self.rect.height * zoom_factor))
        zoomed_rect = pygame.Rect(0, 0, *zoomed_size)
        zoomed_rect.center = self.rect.center
        
        # Draw selection glow
        if self.selected:
            glow_rect = zoomed_rect.inflate(12, 12)
            glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            glow_color = (*DEV_ACCESS_COLOR[:3], int(120 * self.select_animation))
            pygame.draw.rect(glow_surf, glow_color, glow_surf.get_rect(), border_radius=15)
            screen.blit(glow_surf, glow_rect.topleft)
        
        # Draw hover glow
        if self.hover_animation > 0.1:
            hover_glow_rect = zoomed_rect.inflate(int(6 * self.hover_animation), int(6 * self.hover_animation))
            hover_glow_surf = pygame.Surface((hover_glow_rect.width, hover_glow_rect.height), pygame.SRCALPHA)
            hover_color = (255, 255, 255, int(40 * self.hover_animation))
            pygame.draw.rect(hover_glow_surf, hover_color, hover_glow_surf.get_rect(), border_radius=12)
            screen.blit(hover_glow_surf, hover_glow_rect.topleft)
        
        # Draw border
        border_color = DEV_ACCESS_COLOR if self.selected else UI_BORDER
        if self.hovered:
            border_color = (255, 150, 150) if self.selected else UI_ACCENT_HOVER
        pygame.draw.rect(screen, border_color, zoomed_rect, 3, border_radius=10)
        
        # Draw image
        scaled_image = pygame.transform.scale(self.image, zoomed_size)
        screen.blit(scaled_image, zoomed_rect.topleft)

class Slider:
    def __init__(self, x, y, width, min_val, max_val, initial_val, label):
        self.rect = pygame.Rect(x, y, width, 30)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.label = label
        self.dragging = False
        self.hover = False
        
    def update(self, mouse_pos, mouse_pressed):
        self.hover = self.rect.collidepoint(mouse_pos)
        
        if mouse_pressed and self.hover and not self.dragging:
            self.dragging = True
        elif not mouse_pressed:
            self.dragging = False
            
        if self.dragging:
            relative_x = mouse_pos[0] - self.rect.x
            relative_x = max(0, min(relative_x, self.rect.width))
            self.val = self.min_val + (relative_x / self.rect.width) * (self.max_val - self.min_val)
    
    def draw(self, screen, font):
        # Draw label
        label_surf = font.render(self.label, True, UI_TEXT)
        screen.blit(label_surf, (self.rect.x, self.rect.y - 25))
        
        # Draw slider track
        track_rect = pygame.Rect(self.rect.x, self.rect.y + 10, self.rect.width, 10)
        pygame.draw.rect(screen, UI_PRIMARY, track_rect, border_radius=5)
        pygame.draw.rect(screen, UI_BORDER, track_rect, 2, border_radius=5)
        
        # Draw slider handle
        handle_x = self.rect.x + (self.val - self.min_val) / (self.max_val - self.min_val) * self.rect.width
        handle_rect = pygame.Rect(handle_x - 8, self.rect.y + 5, 16, 20)
        
        handle_color = UI_ACCENT_HOVER if self.hover or self.dragging else UI_ACCENT
        pygame.draw.rect(screen, handle_color, handle_rect, border_radius=8)
        
        # Draw value
        value_text = f"{self.val:.1f}"
        value_surf = font.render(value_text, True, UI_TEXT)
        screen.blit(value_surf, (self.rect.right + 10, self.rect.y + 5))

class ProfessionalStartMenu:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height
        self.state = "main"  # main, levels, settings, audio, dev
        self.stars = [Star(width, height) for _ in range(100)]
        
        # Dev access system
        self.secret_click_count = 0
        self.secret_area = pygame.Rect(0, 0, 100, 100)  # Top-left corner
        self.show_password_input = False
        self.password_input = ""
        self.dev_mode_unlocked = False
        self.correct_password = "1211"
        
        # Load settings
        self.settings = self.load_settings()
        
        # Initialize fonts
        self.load_fonts()
        
        # Create UI elements
        self.create_buttons()
        self.create_level_data()
        self.create_demo_data()
        self.create_level_thumbnails()
        self.create_demo_thumbnails()
        self.create_sliders()
        
        # Game state
        self.selected_level = None
        self.selected_demo = None
        self.music_loaded = False
        self.music_playing = False

        # Message for demo fixing
        self.fix_demos_message = ""
        self.fix_demos_message_timer = 0
        
        # Load and start menu music
        self.load_menu_music()

        # Demo scrolling
        self.demo_scroll_offset = 0
        self.demo_scroll_max = 0
        self.demo_scroll_speed = 40  # pixels per scroll
        self.demo_scrollbar_drag = False
        self.demo_scrollbar_drag_offset = 0
        self.demo_scrollbar_rect = None
    def load_settings(self):
        """Load settings from file or create defaults"""
        settings_path = BASE_DIR / "settings.json"
        default_settings = {
            "master_volume": 0.7,
            "music_volume": 0.5,
            "sfx_volume": 0.8,
            "fullscreen": True,
            "vsync": True
        }
        
        try:
            if settings_path.exists():
                with open(str(settings_path), 'r') as f:
                    return {**default_settings, **json.load(f)}
        except:
            pass
        
        return default_settings
    
    def save_settings(self):
        """Save current settings to file"""
        try:
            settings_path = BASE_DIR / "settings.json"
            with open(str(settings_path), 'w') as f:
                json.dump(self.settings, f, indent=2)
        except:
            pass
    
    def load_fonts(self):
        """Load fonts with fallbacks"""
        try:
            self.title_font = pygame.font.SysFont("consolas", 72, bold=True)
            self.button_font = pygame.font.SysFont("consolas", 32, bold=True)
            self.text_font = pygame.font.SysFont("consolas", 24)
            self.small_font = pygame.font.SysFont("consolas", 18)
        except:
            self.title_font = pygame.font.Font(None, 72)
            self.button_font = pygame.font.Font(None, 32)
            self.text_font = pygame.font.Font(None, 24)
            self.small_font = pygame.font.Font(None, 18)
    
    def create_buttons(self):
        """Create all menu buttons"""
        button_width = 250
        button_height = 60
        center_x = self.width // 2 - button_width // 2

        # Main menu buttons (remove "levels")
        self.main_button_order = ["play", "settings", "audio", "quit"]
        self.main_buttons = {
            "play": MenuButton(center_x, 300, button_width, button_height, "PLAY", self.button_font, True),
            "settings": MenuButton(center_x, 380, button_width, button_height, "SETTINGS", self.button_font),
            "audio": MenuButton(center_x, 460, button_width, button_height, "AUDIO", self.button_font),
            "quit": MenuButton(center_x, 540, button_width, button_height, "QUIT", self.button_font)
        }

        # Dev button (not in main_buttons by default)
        self.dev_button = MenuButton(center_x, 0, button_width, button_height, "DEV", self.button_font, False)

        # Back buttons for sub-menus
        self.back_button = MenuButton(50, self.height - 120, 150, 50, "← BACK", self.text_font)

        # Level/Demo selection buttons
        # Place the "START" button at the bottom right of the level select screen
        self.level_start_button = MenuButton(
            self.width - button_width - 50,  # 50px margin from right
            self.height - button_height - 50,  # 50px margin from bottom
            button_width, button_height, "START", self.button_font, False
        )
        self.demo_play_button = MenuButton(self.width - 200, self.height - 120, 150, 50, "RUN DEMO", self.text_font, False)

        # Fix demos button
        self.fix_demos_button = MenuButton(self.width // 2 - 200, self.height - 60, 180, 50, "FIX ALL DEMOS", self.text_font)

    def create_level_data(self):
        """Create level data"""
        self.levels = [
            {
                "id": 1,
                "name": "Training Ground",
                "description": "Learn the basics",
                "theme": "basic",
                "difficulty": 1,
                "unlocked": True
            },
            {
                "id": 2,
                "name": "Speed Arena",
                "description": "Fast-paced action",
                "theme": "arena",
                "difficulty": 2,
                "unlocked": True
            },
            {
                "id": 3,
                "name": "Obstacle Course",
                "description": "Navigate the maze",
                "theme": "arena",
                "difficulty": 3,
                "unlocked": True
            },
            {
                "id": 4,
                "name": "Power Play",
                "description": "Collect power-ups",
                "theme": "powerup",
                "difficulty": 2,
                "unlocked": True
            },
            {
                "id": 5,
                "name": "Time Attack",
                "description": "Beat the clock",
                "theme": "challenge",
                "difficulty": 4,
                "unlocked": True
            },
            {
                "id": 6,
                "name": "Final Arena",
                "description": "Ultimate challenge",
                "theme": "challenge",
                "difficulty": 5,
                "unlocked": True
            }
        ]
    
    def create_demo_data(self):
        """Auto-detect all Python demo files in dev_demo folder"""
        demo_dir = BASE_DIR / "dev_demo"
        demo_files = sorted(glob.glob(str(demo_dir / "*.py")))
        self.demos = []
        demo_type_map = {
            "landmine": "landmine",
            "magic": "magic",
            "shake": "shake",
            "training": "training",
            "wall": "wall",
            "perspective": "training",
            "base": "training",
        }
        demo_count = 0
        for path in demo_files:
            filename = os.path.basename(path)
            # Skip non-demo files
            if filename in ["base_original.py", "map_maker.py"]:
                continue
                
            demo_count += 1
            name = filename.replace(".py", "").replace("demo-", "").replace("_", " ").replace("-", " ").title()
            # Try to guess type from filename
            demo_type = "other"
            for key in demo_type_map:
                if key in filename.lower():
                    demo_type = demo_type_map[key]
                    break
            self.demos.append({
                "id": demo_count,
                "name": name,
                "description": f"Auto-detected demo: {filename}",
                "type": demo_type,
                "file": filename
            })
    
    def create_level_thumbnails(self):
        """Create level thumbnail grid"""
        self.thumbnails = []  # Initialize the list!
        cols = 3
        rows = 2
        thumbnail_width = 300
        thumbnail_height = 200
        spacing = 50
        
        grid_width = cols * thumbnail_width + (cols - 1) * spacing
        grid_height = rows * thumbnail_height + (rows - 1) * spacing
        start_x = (self.width - grid_width) // 2
        start_y = (self.height - grid_height) // 2
        
        for i, level in enumerate(self.levels):
            if i >= cols * rows:
                break
            
            col = i % cols
            row = i // cols
            x = start_x + col * (thumbnail_width + spacing)
            y = start_y + row * (thumbnail_height + spacing)
            
            thumbnail = LevelThumbnail(level, x, y, thumbnail_width, thumbnail_height)
            self.thumbnails.append(thumbnail)
    
    def create_demo_thumbnails(self):
        """Create demo thumbnail grid (supports scrolling)"""
        self.demo_thumbnails = []
        cols = 4
        thumbnail_width = 250
        thumbnail_height = 150
        spacing = 40

        total_demos = len(self.demos)
        rows = (total_demos + cols - 1) // cols

        grid_width = cols * thumbnail_width + (cols - 1) * spacing
        grid_height = rows * thumbnail_height + (rows - 1) * spacing
        start_x = (self.width - grid_width) // 2
        start_y = 0  # <-- THIS IS THE FIX!

        # Show 2 rows (8 thumbnails) at a time
        visible_rows = 2
        visible_height = visible_rows * thumbnail_height + (visible_rows - 1) * spacing
        self.demo_scroll_max = max(0, grid_height - visible_height)

        for i, demo in enumerate(self.demos):
            col = i % cols
            row = i // cols
            x = start_x + col * (thumbnail_width + spacing)
            y = start_y + row * (thumbnail_height + spacing)
            thumbnail = DemoThumbnail(demo, x, y, thumbnail_width, thumbnail_height)
            self.demo_thumbnails.append(thumbnail)

    def create_sliders(self):
        """Create audio sliders"""
        self.sliders = {
            "master": Slider(self.width // 2 - 150, 200, 300, 0.0, 1.0, self.settings["master_volume"], "Master Volume"),
            "music": Slider(self.width // 2 - 150, 280, 300, 0.0, 1.0, self.settings["music_volume"], "Music Volume"),
            "sfx": Slider(self.width // 2 - 150, 360, 300, 0.0, 1.0, self.settings["sfx_volume"], "Sound Effects")
        }
    
    def load_menu_music(self):
        """Load and start menu music"""
        try:
            # Don't re-initialize mixer if it's already initialized (Start.py does this)
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            music_paths = [
                BASE_DIR / "assets/music/menu.wav",
                BASE_DIR / "src/assets/music/menu.wav"
            ]
            
            for path in music_paths:
                if path.exists():
                    try:
                        pygame.mixer.music.load(str(path))
                        volume = self.settings["music_volume"] * self.settings["master_volume"]
                        pygame.mixer.music.set_volume(volume)
                        self.music_loaded = True
                        self.start_music()
                        return
                    except Exception as e:
                        continue
                    
        except pygame.error as e:
            pass
        except Exception as e:
            pass
    
    def start_music(self):
        """Start playing menu music"""
        if self.music_loaded and not self.music_playing:
            try:
                # Stop any currently playing music first
                try:
                    pygame.mixer.music.stop()
                except:
                    pass
                
                # Start playing
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.play(-1)  # -1 means loop forever
                    self.music_playing = True
                else:
                    self.music_playing = True
            except pygame.error:
                pass
    
    def stop_music(self):
        """Stop menu music"""
        if self.music_playing:
            try:
                pygame.mixer.music.stop()
                self.music_playing = False
            except pygame.error:
                pass
    
    def update_music_volume(self):
        """Update music volume based on settings"""
        if self.music_loaded:
            volume = self.settings["music_volume"] * self.settings["master_volume"]
            pygame.mixer.music.set_volume(volume)
    
    def update(self):
        """Update menu state"""
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        # Update stars
        for star in self.stars:
            star.update()

        if self.state == "main":
            # Update main menu buttons
            for button in self.main_buttons.values():
                button.update(mouse_pos, mouse_pressed)
            # Update dev button if unlocked
            if self.dev_mode_unlocked:
                self.dev_button.enabled = True
                self.dev_button.update(mouse_pos, mouse_pressed)
        elif self.state == "levels":
            # Update level thumbnails
            for thumbnail in self.thumbnails:
                thumbnail.update(mouse_pos)

            # Update level start button
            self.level_start_button.enabled = self.selected_level is not None
            self.level_start_button.update(mouse_pos, mouse_pressed)
            self.back_button.update(mouse_pos, mouse_pressed)
            
        elif self.state == "dev":
            # Update demo thumbnails
            for thumbnail in self.demo_thumbnails:
                thumbnail.update(mouse_pos)
            # Update demo play button
            self.demo_play_button.enabled = self.selected_demo is not None
            self.demo_play_button.update(mouse_pos, mouse_pressed)
            self.back_button.update(mouse_pos, mouse_pressed)
            self.fix_demos_button.update(mouse_pos, mouse_pressed)  # <-- Add this line
            
        elif self.state == "settings":
            self.back_button.update(mouse_pos, mouse_pressed)
            
        elif self.state == "audio":
            # Update sliders
            for slider in self.sliders.values():
                slider.update(mouse_pos, mouse_pressed)
            
            # Update settings from sliders
            self.settings["master_volume"] = self.sliders["master"].val
            self.settings["music_volume"] = self.sliders["music"].val
            self.settings["sfx_volume"] = self.sliders["sfx"].val
            
            # Update music volume in real-time
            self.update_music_volume()
            
            self.back_button.update(mouse_pos, mouse_pressed)
    
    def handle_event(self, event):
        """Handle menu events"""
        # Handle secret access
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == "main" and not self.dev_mode_unlocked:
                if self.secret_area.collidepoint(event.pos):
                    self.secret_click_count += 1
                    print(f"Secret click {self.secret_click_count}/7")
                    if self.secret_click_count >= 7:
                        self.show_password_input = True
                        self.secret_click_count = 0
                else:
                    # Reset if clicked elsewhere
                    self.secret_click_count = 0
        
        # Handle password input
        if self.show_password_input and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                if self.password_input == self.correct_password:
                    self.dev_mode_unlocked = True
                    self.show_password_input = False
                    self.password_input = ""
                    print("🔓 Dev mode unlocked!")
                else:
                    self.show_password_input = False
                    self.password_input = ""
                    print("❌ Wrong password!")
            elif event.key == pygame.K_BACKSPACE:
                self.password_input = self.password_input[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.show_password_input = False
                self.password_input = ""
            else:
                # Add character to password
                if len(self.password_input) < 10:  # Limit password length
                    self.password_input += event.unicode
        
        # Handle menu navigation
        if self.state == "main":
            return self.handle_main_menu_event(event)
        elif self.state == "levels":
            # Handle Esc key to go back and clear selection
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.selected_level = None
                for t in self.thumbnails:
                    t.selected = False
                self.state = "main"
                return False
            return self.handle_level_select_event(event)
        elif self.state == "dev":
            return self.handle_dev_select_event(event)
        elif self.state == "settings":
            return self.handle_settings_event(event)
        elif self.state == "audio":
            return self.handle_audio_event(event)
        
        return False
    
    def handle_main_menu_event(self, event):
        """Handle main menu events"""
        if self.main_buttons["play"].is_clicked(event):
            self.state = "levels"
            return False
        elif self.dev_mode_unlocked and self.dev_button.is_clicked(event):
            self.state = "dev"
        elif self.main_buttons["settings"].is_clicked(event):
            self.state = "settings"
        elif self.main_buttons["audio"].is_clicked(event):
            self.state = "audio"
        elif self.main_buttons["quit"].is_clicked(event):
            pygame.quit()
            exit()
        return False

    def handle_level_select_event(self, event):
        """Handle level selection events"""
        if self.back_button.is_clicked(event):
            self.selected_level = None
            for t in self.thumbnails:
                t.selected = False
            self.state = "main"
        elif self.level_start_button.is_clicked(event):
            if self.selected_level:
                self.stop_music()
                return True

        # Handle thumbnail clicks
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for thumbnail in self.thumbnails:
                if thumbnail.rect.collidepoint(event.pos) and thumbnail.level_data.get('unlocked', False):
                    # Deselect all thumbnails
                    for t in self.thumbnails:
                        t.selected = False
                    # Select clicked thumbnail
                    thumbnail.selected = True
                    self.selected_level = thumbnail.level_data
                    break

        return False

    def handle_dev_select_event(self, event):
        """Handle dev demo selection events (with scroll and drag)"""
        if self.back_button.is_clicked(event):
            self.state = "main"
        elif self.demo_play_button.is_clicked(event):
            if self.selected_demo:
                self.run_demo(self.selected_demo)
                return False
        elif self.fix_demos_button.is_clicked(event):
            self.fix_all_demos()

        # --- Scrollbar drag logic ---
        visible_rows = 2
        thumbnail_height = 150
        spacing = 40
        visible_height = visible_rows * thumbnail_height + (visible_rows - 1) * spacing
        visible_area_top = 170  # Keep in sync with draw_dev_select

        if self.demo_scrollbar_rect and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.demo_scrollbar_rect.collidepoint(event.pos):
                self.demo_scrollbar_drag = True
                self.demo_scrollbar_drag_offset = event.pos[1] - self.demo_scrollbar_rect.y

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.demo_scrollbar_drag = False

        if self.demo_scrollbar_drag and event.type == pygame.MOUSEMOTION:
            bar_height = self.demo_scrollbar_rect.height
            bar_y = event.pos[1] - self.demo_scrollbar_drag_offset
            bar_y = max(visible_area_top, min(visible_area_top + visible_height - bar_height, bar_y))
            scroll_ratio = (bar_y - visible_area_top) / (visible_height - bar_height)
            self.demo_scroll_offset = int(scroll_ratio * self.demo_scroll_max)
            self.demo_scroll_offset = max(0, min(self.demo_scroll_offset, self.demo_scroll_max))

        # --- Mouse wheel scroll ---
        if event.type == pygame.MOUSEWHEEL:
            self.demo_scroll_offset -= event.y * self.demo_scroll_speed
            self.demo_scroll_offset = max(0, min(self.demo_scroll_offset, self.demo_scroll_max))

        # --- Thumbnail click (adjust for scroll) ---
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.demo_scrollbar_drag:
            mouse_x, mouse_y = event.pos
            for thumbnail in self.demo_thumbnails:
                draw_rect = thumbnail.rect.move(0, -self.demo_scroll_offset)
                if draw_rect.collidepoint(mouse_x, mouse_y - visible_area_top):
                    for t in self.demo_thumbnails:
                        t.selected = False
                    thumbnail.selected = True
                    self.selected_demo = thumbnail.demo_data
                    break

        return False
    
    def handle_settings_event(self, event):
        """Handle settings menu events"""
        if self.back_button.is_clicked(event):
            self.save_settings()
            self.state = "main"
        
        return False
    
    def handle_audio_event(self, event):
        """Handle audio menu events"""
        if self.back_button.is_clicked(event):
            self.save_settings()
            self.state = "main"
        
        return False
    
    def run_demo(self, demo_data):
        """Run the selected demo with ESC monitoring for menu return"""
        demo_file = demo_data['file']
        demo_path = BASE_DIR / 'dev_demo' / demo_file
        
        if not demo_path.exists():
            print(f"❌ Demo file not found: {demo_path}")
            return

        if not demo_file.endswith('.py'):
            print(f"❌ Invalid demo file type: {demo_file}")
            return

        try:
            print(f"🚀 Running demo: {demo_data['name']}")
            
            # Store current pygame state
            current_screen = self.screen.copy()
            
            # Clean up menu temporarily
            self.cleanup()
            
            # Dynamically import the demo module
            import importlib.util
            spec = importlib.util.spec_from_file_location("demo_module", str(demo_path))
            demo_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(demo_module)
            
            # Run the demo with ESC monitoring
            if hasattr(demo_module, "run_demo"):
                
                # Monkey patch pygame.quit to prevent full app closure
                original_quit = pygame.quit
                demo_should_exit = False
                
                def controlled_quit():
                    nonlocal demo_should_exit
                    demo_should_exit = True
                    # Don't actually quit pygame - just signal exit
                    
                pygame.quit = controlled_quit
                
                try:
                    # Run the demo
                    demo_module.run_demo()
                except SystemExit:
                    # Demo tried to exit - that's fine
                    pass
                finally:
                    # Restore original pygame.quit
                    pygame.quit = original_quit
            
            else:
                print(f"❌ No run_demo() function in {demo_file}")
                
        except Exception as e:
            print(f"❌ Failed to run demo {demo_file}: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Always reinitialize pygame and menu after demo
            pygame.init()
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.FULLSCREEN)
            self.load_menu_music()
            self.start_music()
    
    def fix_all_demos(self):
        """Auto-fix all demos in dev_demo folder to work with the menu system."""
        demo_dir = BASE_DIR / "dev_demo"
        footer = (
            "\ndef run_demo():\n"
            "    main()  # or whatever starts your demo\n\n"
            "if __name__ == \"__main__\":\n"
            "    run_demo()\n"
        )
        changed = 0
        for fname in os.listdir(str(demo_dir)):
            if fname.endswith(".py"):
                path = demo_dir / fname
                with open(str(path), "r", encoding="utf-8") as f:
                    code = f.read()
                orig_code = code

                # Remove all sys.exit() calls
                code = re.sub(r'^\s*sys\.exit\s*\(\s*\)\s*$', '', code, flags=re.MULTILINE)

                # Ensure pygame.quit() at the end of run_demo or main
                if "pygame.quit()" not in code:
                    code = re.sub(
                        r'(def\s+run_demo\s*\(.*?\):)([\s\S]*?)(\n\s*return|\Z)',
                        lambda m: m.group(1) + m.group(2) + "\n    pygame.quit()" + (m.group(3) if m.group(3) else ""),
                        code,
                        flags=re.MULTILINE
                    )
                    code = re.sub(
                        r'(def\s+main\s*\(.*?\):)([\s\S]*?)(\n\s*return|\Z)',
                        lambda m: m.group(1) + m.group(2) + "\n    pygame.quit()" + (m.group(3) if m.group(3) else ""),
                        code,
                        flags=re.MULTILINE
                    )

                # Ensure run_demo() block at the end
                if "def run_demo()" not in code:
                    code = code.rstrip() + footer

                if code != orig_code:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(code)
                    changed += 1
        self.fix_demos_message = f"Auto-fixed {changed} demo(s)!"
        self.fix_demos_message_timer = pygame.time.get_ticks()
    
    def draw(self):
        """Draw the menu"""
        # Clear screen
        self.screen.fill(BG_COLOR)
        
        # Draw stars
        for star in self.stars:
            star.draw(self.screen)
        
        if self.state == "main":
            self.draw_main_menu()
        elif self.state == "levels":
            self.draw_level_select()
        elif self.state == "dev":
            self.draw_dev_select()
        elif self.state == "settings":
            self.draw_settings()
        elif self.state == "audio":
            self.draw_audio()
        
        # Draw password input if active
        if self.show_password_input:
            self.draw_password_input()
    
    def draw_main_menu(self):
        """Draw main menu screen"""
        # Draw title
        title_surf = self.title_font.render("DOT GAME", True, UI_TEXT)
        title_rect = title_surf.get_rect(center=(self.width // 2, 150))

        # Title glow effect
        glow_surf = self.title_font.render("DOT GAME", True, UI_ACCENT)
        for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            glow_rect = title_rect.copy()
            glow_rect.x += offset[0]
            glow_rect.y += offset[1]
            self.screen.blit(glow_surf, glow_rect)

        self.screen.blit(title_surf, title_rect)

        # Draw subtitle
        subtitle = "Click PLAY to select a level"
        subtitle_color = UI_TEXT_DIM

        subtitle_surf = self.text_font.render(subtitle, True, subtitle_color)
        subtitle_rect = subtitle_surf.get_rect(center=(self.width // 2, 220))
        self.screen.blit(subtitle_surf, subtitle_rect)

        # Draw buttons, dynamically insert dev button if unlocked
        y = 300
        for key in self.main_button_order:
            btn = self.main_buttons[key]
            btn.rect.y = y
            btn.draw(self.screen)
            y += 80
            if key == "play" and self.dev_mode_unlocked:
                # Insert dev button after "play"
                self.dev_button.rect.y = y
                self.dev_button.draw(self.screen)
                y += 80

        # Draw dev mode indicator
        if self.dev_mode_unlocked:
            dev_indicator = self.small_font.render("🔓 Dev Mode Unlocked", True, DEV_ACCESS_COLOR)
            self.screen.blit(dev_indicator, (20, self.height - 60))

        # Draw secret click indicator (for testing)
        if self.secret_click_count > 0 and not self.dev_mode_unlocked:
            click_text = self.small_font.render(f"Secret: {self.secret_click_count}/7", True, DEV_ACCESS_COLOR)
            self.screen.blit(click_text, (20, self.height - 60))

        # Draw version info
        version_surf = self.small_font.render("v1.0.0 - Early Access", True, UI_TEXT_DIM)
        self.screen.blit(version_surf, (20, self.height - 30))

    def draw_level_select(self):
        """Draw level selection screen"""
        # Title
        title_surf = self.button_font.render("SELECT LEVEL", True, UI_TEXT)
        title_rect = title_surf.get_rect(center=(self.width // 2, 80))
        self.screen.blit(title_surf, title_rect)

        # Instructions
        if self.selected_level:
            instruction = f"Selected: {self.selected_level['name']} - Click START to begin"
            color = UI_SUCCESS
        else:
            instruction = "Click on a level thumbnail to select it"
            color = UI_TEXT_DIM

        instruction_surf = self.text_font.render(instruction, True, color)
        instruction_rect = instruction_surf.get_rect(center=(self.width // 2, 120))
        self.screen.blit(instruction_surf, instruction_rect)

        # Draw thumbnails
        for thumbnail in self.thumbnails:
            thumbnail.draw(self.screen)

            # Draw lock overlay for locked levels
            if not thumbnail.level_data.get('unlocked', False):
                lock_surf = pygame.Surface(thumbnail.rect.size, pygame.SRCALPHA)
                lock_surf.fill((0, 0, 0, 150))
                self.screen.blit(lock_surf, thumbnail.rect.topleft)

                # Draw lock icon
                lock_font = pygame.font.Font(None, 48)
                lock_text = lock_font.render("🔒", True, (200, 200, 200))
                lock_rect = lock_text.get_rect(center=thumbnail.rect.center)
                self.screen.blit(lock_text, lock_rect)

        # Draw buttons
        self.back_button.draw(self.screen)
        self.level_start_button.draw(self.screen)

    def draw_dev_select(self):
        """Draw dev demo selection screen with scrolling and draggable scrollbar"""
        self.create_demo_data()
        self.create_demo_thumbnails()

        # Title
        title_surf = self.button_font.render("🔧 DEVELOPER DEMOS 🔧", True, DEV_ACCESS_COLOR)
        title_rect = title_surf.get_rect(center=(self.width // 2, 80))
        self.screen.blit(title_surf, title_rect)

        # Instructions
        if self.selected_demo:
            instruction = f"Selected: {self.selected_demo['name']} - Click RUN DEMO to test"
            color = DEV_ACCESS_COLOR
        else:
            instruction = "Select a demo to run for testing"
            color = UI_TEXT_DIM

        instruction_surf = self.text_font.render(instruction, True, color)
        instruction_rect = instruction_surf.get_rect(center=(self.width // 2, 120))
        self.screen.blit(instruction_surf, instruction_rect)

        # --- SCROLLABLE AREA ---
        cols = 4
        thumbnail_width = 250
        thumbnail_height = 150
        spacing = 40
        visible_rows = 2
        visible_height = visible_rows * thumbnail_height + (visible_rows - 1) * spacing
        visible_area = pygame.Rect(0, 170, self.width, visible_height)
        surface = pygame.Surface((self.width, visible_height), pygame.SRCALPHA)

        for thumbnail in self.demo_thumbnails:
            draw_rect = thumbnail.rect.move(0, -self.demo_scroll_offset)
            if surface.get_rect().colliderect(draw_rect):
                orig_rect = thumbnail.rect
                thumbnail.rect = draw_rect
                thumbnail.draw(surface)
                thumbnail.rect = orig_rect
        self.screen.blit(surface, (0, visible_area.top))

        # --- Draw draggable scrollbar ---
        if self.demo_scroll_max > 0:
            bar_width = 16
            bar_x = self.width - 30
            bar_height = max(40, int(visible_height * visible_height / (visible_height + self.demo_scroll_max)))
            bar_y = int((self.demo_scroll_offset / self.demo_scroll_max) * (visible_height - bar_height)) + visible_area.top
            self.demo_scrollbar_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
            pygame.draw.rect(self.screen, (80, 80, 120), self.demo_scrollbar_rect, border_radius=8)
            pygame.draw.rect(self.screen, (180, 180, 255), self.demo_scrollbar_rect, 2, border_radius=8)
        else:
            self.demo_scrollbar_rect = None

        # Draw buttons
        self.back_button.draw(self.screen)
        self.demo_play_button.draw(self.screen)
        self.fix_demos_button.draw(self.screen)

        # Draw dev warning
        warning_text = "⚠️ These are development demos - may be unstable ⚠️"
        warning_surf = self.small_font.render(warning_text, True, (255, 200, 100))
        warning_rect = warning_surf.get_rect(center=(self.width // 2, self.height - 80))
        self.screen.blit(warning_surf, warning_rect)

        # Show fix demos message
        if self.fix_demos_message and pygame.time.get_ticks() - self.fix_demos_message_timer < 2000:
            msg_surf = self.small_font.render(self.fix_demos_message, True, (100, 255, 100))
            msg_rect = msg_surf.get_rect(center=(self.width // 2, self.height - 30))
            self.screen.blit(msg_surf, msg_rect)
        elif self.fix_demos_message:
            self.fix_demos_message = ""

    
    def draw_settings(self):
        """Draw settings screen"""
        # Title
        title_surf = self.button_font.render("SETTINGS", True, UI_TEXT)
        title_rect = title_surf.get_rect(center=(self.width // 2, 80))
        self.screen.blit(title_surf, title_rect)
        
        # Settings categories
        y_pos = 200
        categories = [
            ("Display", ["Fullscreen: ON", "Resolution: 1920x1080", "VSync: ON"]),
            ("Gameplay", ["Difficulty: Normal", "Auto-save: ON", "Tutorials: ON"]),
            ("Controls", ["Red Player: WASD + G", "Green Player: Arrows + 0", "Customize..."])
        ]
        
        for category, options in categories:
            # Category header
            category_surf = self.text_font.render(category, True, UI_ACCENT)
            self.screen.blit(category_surf, (self.width // 2 - 200, y_pos))
            y_pos += 40
            
            # Options
            for option in options:
                option_surf = self.small_font.render(f"  • {option}", True, UI_TEXT)
                self.screen.blit(option_surf, (self.width // 2 - 180, y_pos))
                y_pos += 25
            
            y_pos += 20
        
        # Back button
        self.back_button.draw(self.screen)
    
    def draw_audio(self):
        """Draw audio settings screen"""
        # Title
        title_surf = self.button_font.render("AUDIO SETTINGS", True, UI_TEXT)
        title_rect = title_surf.get_rect(center=(self.width // 2, 80))
        self.screen.blit(title_surf, title_rect)
        
        # Draw sliders
        for slider in self.sliders.values():
            slider.draw(self.screen, self.text_font)
        
        # Audio device info
        info_y = 480
        info_items = [
            "Audio Device: Default System Device",
            "Sample Rate: 44.1 kHz",
            "Bit Depth: 16-bit",
            f"Music Status: {'Playing' if self.music_playing else 'Stopped'}"
        ]
        
        for item in info_items:
            item_surf = self.small_font.render(item, True, UI_TEXT_DIM)
            item_rect = item_surf.get_rect(center=(self.width // 2, info_y))
            self.screen.blit(item_surf, item_rect)
            info_y += 25
        
        # Back button
        self.back_button.draw(self.screen)
    
    def draw_password_input(self):
        """Draw password input dialog"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Password input box
        box_width = 400
        box_height = 150
        box_x = (self.width - box_width) // 2
        box_y = (self.height - box_height) // 2
        
        # Draw box background
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        pygame.draw.rect(self.screen, PASSWORD_BOX_COLOR, box_rect, border_radius=15)
        pygame.draw.rect(self.screen, DEV_ACCESS_COLOR, box_rect, 3, border_radius=15)
        
        # Draw title
        title_text = "🔐 Enter Developer Password"
        title_surf = self.text_font.render(title_text, True, UI_TEXT)
        title_rect = title_surf.get_rect(center=(self.width // 2, box_y + 30))
        self.screen.blit(title_surf, title_rect)
        
        # Draw password field
        field_width = 300
        field_height = 40
        field_x = (self.width - field_width) // 2
        field_y = box_y + 60
        
        field_rect = pygame.Rect(field_x, field_y, field_width, field_height)
        pygame.draw.rect(self.screen, UI_PRIMARY, field_rect, border_radius=8)
        pygame.draw.rect(self.screen, UI_ACCENT, field_rect, 2, border_radius=8)
        
        # Draw password (masked)
        masked_password = "*" * len(self.password_input)
        password_surf = self.text_font.render(masked_password, True, UI_TEXT)
        password_rect = password_surf.get_rect(center=field_rect.center)
        self.screen.blit(password_surf, password_rect)
        
        # Draw cursor
        cursor_x = password_rect.right + 5
        cursor_y = field_y + 5
        pygame.draw.line(self.screen, UI_TEXT, (cursor_x, cursor_y), (cursor_x, cursor_y + 30), 2)
        
        # Draw instructions
        instruction_text = "Press ENTER to confirm, ESC to cancel"
        instruction_surf = self.small_font.render(instruction_text, True, UI_TEXT_DIM)
        instruction_rect = instruction_surf.get_rect(center=(self.width // 2, box_y + 120))
        self.screen.blit(instruction_surf, instruction_rect)
    
    def get_selected_level(self):
        """Get the currently selected level data"""
        return self.selected_level
    
    def cleanup(self):
        """Clean up resources"""
        self.stop_music()
        self.save_settings()

# Factory function for easy integration
def create_professional_menu(screen, width, height):
    """Create and return a professional menu instance"""
    return ProfessionalStartMenu(screen, width, height)