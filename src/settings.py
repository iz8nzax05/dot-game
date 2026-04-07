#!/usr/bin/env python3
"""
Game settings and constants - Fixed version with clear color separation
"""

# Screen Settings
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
BACKGROUND_COLOR = (0, 0, 0)  # Black background
BORDER_COLOR = (50, 50, 50)   # Gray border
BORDER_WIDTH = 6              # Visible border width

# Play Area Settings
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings - Bright, saturated colors for the players
DOT_RADIUS = 8
RED_DOT_COLOR = (255, 0, 0)    # Bright red
GREEN_DOT_COLOR = (0, 255, 0)  # Bright green
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Projectile Settings - Clearly distinguishable from dot colors
RED_PROJECTILE_COLOR = (255, 100, 100)    # Light red/pink
GREEN_PROJECTILE_COLOR = (100, 255, 100)  # Light green
PROJECTILE_RADIUS = 4  # Smaller projectiles
PROJECTILE_SPEED = 15
PROJECTILE_LIFETIME = 120  # Longer lifetime for larger area

# Game Settings
SHOOT_COOLDOWN_MAX = 10
WIN_SCORE = 10
PAUSE_TIMER = 5 * 60  # 5 seconds at 60 FPS
