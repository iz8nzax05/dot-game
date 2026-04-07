#!/usr/bin/env python3
"""
Improved Audio Manager - Handles sound effects properly without overlapping issues
"""

import pygame
import os
from pathlib import Path

class AudioManager:
    def __init__(self, game):
        self.game = game
        self.sounds = {}
        self.music_playing = False
        self.sound_cooldowns = {}  # Prevent sound spam
        
        # Initialize pygame mixer with better settings
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        except pygame.error:
            print("Warning: Could not initialize audio")
        
        # Load sounds
        self.load_sounds()
    
    def load_sounds(self):
        """Load all game sounds"""
        # Determine the base path to assets
        base_dir = Path(__file__).resolve().parent.parent
        sounds_dir = os.path.join(base_dir, "assets", "sounds")
        
        # Create the directory if it doesn't exist
        if not os.path.exists(sounds_dir):
            os.makedirs(sounds_dir)
        
        # Define sound file paths
        sound_files = {
            "shoot": "shoot.wav",
            "hit": "hit.wav", 
            "bounce": "bounce.wav",
            "win": "win.wav"
        }
        
        # Load each sound if the file exists
        for sound_name, file_name in sound_files.items():
            file_path = os.path.join(sounds_dir, file_name)
            if os.path.exists(file_path):
                try:
                    self.sounds[sound_name] = pygame.mixer.Sound(file_path)
                    # Set reasonable volumes
                    if sound_name == "shoot":
                        self.sounds[sound_name].set_volume(0.3)  # Quieter shooting
                    elif sound_name == "hit":
                        self.sounds[sound_name].set_volume(0.5)  # Medium hit sound
                    elif sound_name == "bounce":
                        self.sounds[sound_name].set_volume(0.2)  # Quiet bounce
                    elif sound_name == "win":
                        self.sounds[sound_name].set_volume(0.7)  # Clear win sound
                except pygame.error as e:
                    print(f"Failed to load sound {file_path}: {e}")
    
    def play_sound(self, sound_name, cooldown_ms=0):
        """Play a sound by name with optional cooldown to prevent spam"""
        if sound_name not in self.sounds:
            return
        
        # Check cooldown
        current_time = pygame.time.get_ticks()
        if sound_name in self.sound_cooldowns:
            if current_time - self.sound_cooldowns[sound_name] < cooldown_ms:
                return  # Still in cooldown
        
        # Update cooldown timer
        self.sound_cooldowns[sound_name] = current_time
        
        # Stop any currently playing instance of this sound to prevent overlap
        try:
            self.sounds[sound_name].stop()
        except:
            pass
        
        # Play the sound
        try:
            self.sounds[sound_name].play()
        except pygame.error:
            pass  # Audio not available
    
    def play_music(self, music_name):
        """Play background music"""
        # Determine the base path to assets
        base_dir = Path(__file__).resolve().parent.parent
        music_dir = os.path.join(base_dir, "assets", "music")
        
        # Create the directory if it doesn't exist
        if not os.path.exists(music_dir):
            os.makedirs(music_dir)
        
        # Set up the music file path
        music_path = os.path.join(music_dir, f"{music_name}.mp3")
        
        # Play the music if the file exists
        if os.path.exists(music_path):
            try:
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play(-1)  # Loop indefinitely
                pygame.mixer.music.set_volume(0.3)  # Quieter background music
                self.music_playing = True
            except pygame.error as e:
                print(f"Failed to play music: {music_path}: {e}")
    
    def stop_music(self):
        """Stop the currently playing music"""
        if self.music_playing:
            try:
                pygame.mixer.music.stop()
                self.music_playing = False
            except pygame.error:
                pass
    
    def set_volume(self, volume):
        """Set the volume for all sounds (0.0 to 1.0)"""
        # Set individual sound volumes
        for sound in self.sounds.values():
            try:
                sound.set_volume(volume)
            except:
                pass
        
        # Set music volume
        try:
            pygame.mixer.music.set_volume(volume)
        except pygame.error:
            pass
