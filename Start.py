#!/usr/bin/env python3
"""
Updated Start.py with Professional Menu System - OPTIMIZED NO LAG VERSION
Replace your existing Start.py with this version
"""

import pygame
import sys
from src.core.game import Game
from src.start_menu import create_professional_menu

def main():
    # Initialize pygame ONCE at startup
    pygame.init()
    
    # Initialize mixer early for better audio support
    try:
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
        pygame.mixer.init()
        print("🔊 Audio system initialized successfully!")
    except pygame.error as e:
        print(f"⚠️ Audio initialization failed: {e}")
    
    # Get screen info and create fullscreen display ONCE
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h
    screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN)
    pygame.display.set_caption("Dot Game - Professional Edition")

    # Create professional menu ONCE
    menu = create_professional_menu(screen, width, height)
    clock = pygame.time.Clock()
    
    print("🎮 Starting professional menu system...")
    
    # Main menu loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if menu.state == "main":
                        running = False
                    else:
                        # Go back to main menu from sub-menus
                        menu.state = "main"
            
            # Handle menu events
            if menu.handle_event(event):
                # Start game was selected
                selected_level = menu.get_selected_level()
                print(f"🎮 Starting game with level: {selected_level['name']}")
                
                # Temporarily stop menu music
                menu.stop_music()
                
                # Start the game using EXISTING screen (no re-initialization!)
                try:
                    game = Game(screen=screen)  # Pass existing screen!
                    game.run()  # This will return cleanly
                    
                    print("🔄 Game ended, returning to menu...")
                    
                except Exception as e:
                    print(f"❌ Game error: {e}")
                    import traceback
                    traceback.print_exc()
                
                # After game ends, just restart menu music - no re-initialization needed!
                try:
                    pygame.display.set_caption("Dot Game - Professional Edition")
                    menu.start_music()
                    print("✅ Returned to menu successfully!")
                except Exception as e:
                    print(f"❌ Menu restoration error: {e}")
        
        # Update and draw menu
        menu.update()
        menu.draw()
        pygame.display.flip()
        clock.tick(60)
    
    # Final cleanup and quit
    menu.cleanup()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()