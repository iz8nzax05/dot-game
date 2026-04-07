#!/usr/bin/env python3
"""
Simple Map Maker - Drag & Drop Editor for Dot Game
Uses components from your existing demos
"""

import pygame
import sys
import math
import json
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

# UI Settings
UI_PANEL_WIDTH = 250
UI_BACKGROUND = (30, 30, 40)
UI_BUTTON_COLOR = (60, 60, 80)
UI_BUTTON_HOVER = (80, 80, 100)
UI_TEXT_COLOR = (255, 255, 255)

class DraggableObject:
    """Base class for draggable map objects"""
    def __init__(self, x, y, obj_type, color, size):
        self.x = x
        self.y = y
        self.obj_type = obj_type
        self.color = color
        self.size = size
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.selected = False
        self.rotation = 0  # For rotatable objects
        
    def get_rect(self):
        """Get bounding rectangle"""
        return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)
    
    def handle_mouse_down(self, mouse_pos):
        """Handle mouse down event"""
        if self.get_rect().collidepoint(mouse_pos):
            self.dragging = True
            self.selected = True
            self.drag_offset_x = mouse_pos[0] - self.x
            self.drag_offset_y = mouse_pos[1] - self.y
            return True
        return False
    
    def handle_mouse_up(self):
        """Handle mouse up event"""
        self.dragging = False
    
    def handle_mouse_motion(self, mouse_pos):
        """Handle mouse motion event"""
        if self.dragging:
            self.x = mouse_pos[0] - self.drag_offset_x
            self.y = mouse_pos[1] - self.drag_offset_y
            
            # Keep within play area
            self.x = max(self.size//2, min(PLAY_AREA_WIDTH - self.size//2, self.x))
            self.y = max(self.size//2, min(PLAY_AREA_HEIGHT - self.size//2, self.y))
    
    def rotate(self):
        """Rotate object by 90 degrees"""
        self.rotation = (self.rotation + 90) % 360
    
    def draw(self, screen, scale, offset_x, offset_y):
        """Draw the object"""
        screen_x = int(self.x * scale + offset_x)
        screen_y = int(self.y * scale + offset_y)
        screen_size = max(4, int(self.size * scale))
        
        # Draw selection highlight
        if self.selected:
            pygame.draw.circle(screen, (255, 255, 0), (screen_x, screen_y), screen_size + 5, 3)
        
        if self.obj_type == "wall":
            # Draw rectangular wall
            if self.rotation in [90, 270]:
                # Vertical wall
                wall_rect = pygame.Rect(screen_x - screen_size//4, screen_y - screen_size//2, screen_size//2, screen_size)
            else:
                # Horizontal wall
                wall_rect = pygame.Rect(screen_x - screen_size//2, screen_y - screen_size//4, screen_size, screen_size//2)
            
            pygame.draw.rect(screen, self.color, wall_rect)
            pygame.draw.rect(screen, (255, 255, 255), wall_rect, 2)
            
        elif self.obj_type == "landmine":
            # Draw landmine (from your landmine demo)
            pygame.draw.rect(screen, self.color, (screen_x - screen_size//2, screen_y - screen_size//2, screen_size, screen_size))
            pygame.draw.rect(screen, (255, 165, 0), (screen_x - screen_size//2, screen_y - screen_size//2, screen_size, screen_size), 3)
            pygame.draw.circle(screen, (255, 0, 0), (screen_x, screen_y), screen_size//4)
            
        elif self.obj_type == "pressure_plate":
            # Draw pressure plate (from your demos)
            pygame.draw.rect(screen, self.color, (screen_x - screen_size//2, screen_y - screen_size//2, screen_size, screen_size), 0, 5)
            # Grid pattern
            for i in range(1, 3):
                line_y = screen_y - screen_size//2 + (screen_size//3) * i
                pygame.draw.line(screen, (0, 150, 150), (screen_x - screen_size//2 + 4, line_y), (screen_x + screen_size//2 - 4, line_y), 2)
            for i in range(1, 3):
                line_x = screen_x - screen_size//2 + (screen_size//3) * i
                pygame.draw.line(screen, (0, 150, 150), (line_x, screen_y - screen_size//2 + 4), (line_x, screen_y + screen_size//2 - 4), 2)
                
        elif self.obj_type == "spawn_red":
            # Red spawn point
            pygame.draw.circle(screen, (255, 0, 0), (screen_x, screen_y), screen_size//2)
            pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), screen_size//2, 2)
            
        elif self.obj_type == "spawn_green":
            # Green spawn point
            pygame.draw.circle(screen, (0, 255, 0), (screen_x, screen_y), screen_size//2)
            pygame.draw.circle(screen, (255, 255, 255), (screen_x, screen_y), screen_size//2, 2)

class ToolButton:
    """Tool selection button"""
    def __init__(self, x, y, width, height, text, obj_type, color, size):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.obj_type = obj_type
        self.color = color
        self.size = size
        self.selected = False
        self.hovered = False
    
    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, screen, font):
        # Button background
        if self.selected:
            bg_color = (100, 100, 120)
        elif self.hovered:
            bg_color = UI_BUTTON_HOVER
        else:
            bg_color = UI_BUTTON_COLOR
            
        pygame.draw.rect(screen, bg_color, self.rect)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2)
        
        # Button text
        text_surf = font.render(self.text, True, UI_TEXT_COLOR)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

class MapMaker:
    """Simple Map Maker using your demo components"""
    
    def __init__(self):
        # Setup display
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Dot Game - Map Maker")
        
        # Calculate scaling
        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2
        
        # Fonts
        try:
            self.font = pygame.font.SysFont("consolas", 20)
            self.small_font = pygame.font.SysFont("consolas", 16)
            self.title_font = pygame.font.SysFont("consolas", 32, bold=True)
        except:
            self.font = pygame.font.Font(None, 20)
            self.small_font = pygame.font.Font(None, 16)
            self.title_font = pygame.font.Font(None, 32)
        
        # Map objects
        self.objects = []
        self.selected_tool = None
        
        # Create tool buttons
        self.create_tool_buttons()
        
        # UI state
        self.dragging_from_ui = False
        self.ui_panel_rect = pygame.Rect(self.actual_width - UI_PANEL_WIDTH, 0, UI_PANEL_WIDTH, self.actual_height)
        
        # Clock
        self.clock = pygame.time.Clock()
    
    def create_tool_buttons(self):
        """Create tool selection buttons"""
        self.tools = []
        
        button_width = 200
        button_height = 40
        start_x = self.actual_width - UI_PANEL_WIDTH + 25
        start_y = 80
        
        tool_configs = [
            ("Wall", "wall", (128, 128, 128), 100),
            ("Landmine", "landmine", (255, 255, 0), 40),
            ("Pressure Plate", "pressure_plate", (0, 200, 200), 60),
            ("Red Spawn", "spawn_red", (255, 0, 0), 30),
            ("Green Spawn", "spawn_green", (0, 255, 0), 30),
        ]
        
        for i, (name, obj_type, color, size) in enumerate(tool_configs):
            y = start_y + i * (button_height + 10)
            button = ToolButton(start_x, y, button_width, button_height, name, obj_type, color, size)
            self.tools.append(button)
    
    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates"""
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y
    
    def screen_to_world(self, screen_x, screen_y):
        """Convert screen coordinates to world coordinates"""
        world_x = (screen_x - self.offset_x) / self.scale
        world_y = (screen_y - self.offset_y) / self.scale
        return world_x, world_y
    
    def handle_mouse_down(self, mouse_pos):
        """Handle mouse down events"""
        # Check if clicking on UI panel
        if self.ui_panel_rect.collidepoint(mouse_pos):
            # Check tool buttons
            for tool in self.tools:
                if tool.is_clicked(mouse_pos):
                    # Deselect all tools
                    for t in self.tools:
                        t.selected = False
                    # Select clicked tool
                    tool.selected = True
                    self.selected_tool = tool
                    return
            return
        
        # Check if clicking on existing object in play area
        world_x, world_y = self.screen_to_world(mouse_pos[0], mouse_pos[1])
        
        # Deselect all objects first
        for obj in self.objects:
            obj.selected = False
        
        # Check for object selection (only one at a time)
        for obj in reversed(self.objects):  # Check from top to bottom
            if obj.handle_mouse_down((world_x, world_y)):
                obj.selected = True
                break  # Only select one object
        else:
            # If no object clicked and we have a selected tool, create new object
            if self.selected_tool and 0 <= world_x <= PLAY_AREA_WIDTH and 0 <= world_y <= PLAY_AREA_HEIGHT:
                new_obj = DraggableObject(
                    world_x, world_y,
                    self.selected_tool.obj_type,
                    self.selected_tool.color,
                    self.selected_tool.size
                )
                self.objects.append(new_obj)

    def handle_mouse_up(self, mouse_pos):
        """Handle mouse up events"""
        for obj in self.objects:
            obj.handle_mouse_up()
    
    def handle_mouse_motion(self, mouse_pos):
        """Handle mouse motion events"""
        # Update tool button hover states
        for tool in self.tools:
            tool.update(mouse_pos)
        
        # Handle object dragging
        world_x, world_y = self.screen_to_world(mouse_pos[0], mouse_pos[1])
        for obj in self.objects:
            obj.handle_mouse_motion((world_x, world_y))
    
    def handle_key_down(self, key, mod=None):
        """Handle key press events"""
        # Use event.mod for modifier keys if provided
        ctrl_held = False
        if mod is not None:
            ctrl_held = mod & pygame.KMOD_CTRL
        else:
            ctrl_held = pygame.key.get_mods() & pygame.KMOD_CTRL

        if key == pygame.K_DELETE or key == pygame.K_BACKSPACE:
            # Delete selected objects
            self.objects = [obj for obj in self.objects if not obj.selected]

        elif key == pygame.K_r:
            # Rotate selected objects
            for obj in self.objects:
                if obj.selected:
                    obj.rotate()

        elif key == pygame.K_s and ctrl_held:
            # Save map (Ctrl+S)
            self.save_map()

        elif key == pygame.K_o and ctrl_held:
            # Load map (Ctrl+O)
            self.load_map()

        elif key == pygame.K_n and ctrl_held:
            # New map (Ctrl+N)
            self.objects.clear()

    def save_map(self):
        """Save current map to JSON file"""
        map_data = {
            "objects": []
        }

        for obj in self.objects:
            obj_data = {
                "type": obj.obj_type,
                "x": obj.x,
                "y": obj.y,
                "size": obj.size,
                "rotation": obj.rotation,
                "color": list(obj.color)  # Ensure color is serializable
            }
            map_data["objects"].append(obj_data)

        # Create maps directory if it doesn't exist
        os.makedirs("maps", exist_ok=True)

        # Save with timestamp
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"maps/map_{timestamp}.json"

        with open(filename, 'w') as f:
            json.dump(map_data, f, indent=2)

        print(f"Map saved to {filename}")

    def load_map(self):
        """Load most recent map from JSON file"""
        maps_dir = "maps"
        if not os.path.exists(maps_dir):
            print("No maps directory found")
            return

        # Find most recent map file by modification time
        map_files = [f for f in os.listdir(maps_dir) if f.endswith('.json')]
        if not map_files:
            print("No map files found")
            return

        # Get the most recently modified file
        latest_map = max(map_files, key=lambda f: os.path.getmtime(os.path.join(maps_dir, f)))
        filepath = os.path.join(maps_dir, latest_map)

        try:
            with open(filepath, 'r') as f:
                map_data = json.load(f)

            # Clear existing objects
            self.objects.clear()

            # Load objects
            for obj_data in map_data.get("objects", []):
                obj = DraggableObject(
                    obj_data["x"], obj_data["y"],
                    obj_data["type"],
                    tuple(obj_data["color"]),
                    obj_data["size"]
                )
                obj.rotation = obj_data.get("rotation", 0)
                self.objects.append(obj)

            print(f"Map loaded from {filepath}")

        except Exception as e:
            print(f"Error loading map: {e}")

    def draw_play_area(self):
        """Draw the play area"""
        play_area_rect = pygame.Rect(
            self.offset_x,
            self.offset_y,
            PLAY_AREA_WIDTH * self.scale,
            PLAY_AREA_HEIGHT * self.scale
        )
        
        pygame.draw.rect(self.screen, (10, 10, 10), play_area_rect)
        pygame.draw.rect(self.screen, BORDER_COLOR, play_area_rect, max(1, int(BORDER_WIDTH * self.scale)))
        
        # Draw grid
        grid_spacing = 100
        grid_color = (25, 25, 25)
        
        for x in range(0, PLAY_AREA_WIDTH + 1, grid_spacing):
            start_x, start_y = self.world_to_screen(x, 0)
            end_x, end_y = self.world_to_screen(x, PLAY_AREA_HEIGHT)
            pygame.draw.line(self.screen, grid_color, (start_x, start_y), (end_x, end_y))
        
        for y in range(0, PLAY_AREA_HEIGHT + 1, grid_spacing):
            start_x, start_y = self.world_to_screen(0, y)
            end_x, end_y = self.world_to_screen(PLAY_AREA_WIDTH, y)
            pygame.draw.line(self.screen, grid_color, (start_x, start_y), (end_x, end_y))
    
    def draw_ui(self):
        """Draw the UI panel"""
        # Draw UI background
        pygame.draw.rect(self.screen, UI_BACKGROUND, self.ui_panel_rect)
        pygame.draw.line(self.screen, (100, 100, 100), 
                        (self.ui_panel_rect.left, 0), 
                        (self.ui_panel_rect.left, self.actual_height), 2)
        
        # Title
        title_surf = self.title_font.render("MAP MAKER", True, UI_TEXT_COLOR)
        title_rect = title_surf.get_rect(centerx=self.ui_panel_rect.centerx, y=20)
        self.screen.blit(title_surf, title_rect)
        
        # Draw tool buttons
        for tool in self.tools:
            tool.draw(self.screen, self.font)
        
        # Instructions
        instructions = [
            "",
            "CONTROLS:",
            "• Click tools to select",
            "• Click in play area to place",
            "• Drag objects to move",
            "• R - Rotate selected",
            "• Del - Delete selected",
            "",
            "FILE OPERATIONS:",
            "• Ctrl+S - Save map",
            "• Ctrl+O - Load latest map", 
            "• Ctrl+N - New map",
            "",
            "ESC - Exit to menu"
        ]
        
        start_y = 350
        for i, instruction in enumerate(instructions):
            if instruction:
                text_surf = self.small_font.render(instruction, True, UI_TEXT_COLOR)
            else:
                text_surf = self.small_font.render("", True, UI_TEXT_COLOR)
            self.screen.blit(text_surf, (self.ui_panel_rect.left + 10, start_y + i * 20))
        
        # Object count
        count_text = f"Objects: {len(self.objects)}"
        count_surf = self.font.render(count_text, True, UI_TEXT_COLOR)
        self.screen.blit(count_surf, (self.ui_panel_rect.left + 10, self.actual_height - 50))
    
    def draw(self):
        """Main draw method"""
        self.screen.fill(BACKGROUND_COLOR)
        
        self.draw_play_area()
        
        # Draw all objects
        for obj in self.objects:
            obj.draw(self.screen, self.scale, self.offset_x, self.offset_y)
        
        self.draw_ui()
        
        pygame.display.flip()
    
    def run(self):
        """Main loop"""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_s, pygame.K_o, pygame.K_n):
                        self.handle_key_down(event.key, event.mod)
                    else:
                        self.handle_key_down(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_mouse_down(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:  # Left click
                        self.handle_mouse_up(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    self.handle_mouse_motion(event.pos)

            self.draw()
            self.clock.tick(60)

        pygame.quit()

def main():
    print("🛠️ Starting Map Maker...")
    print("Controls:")
    print("- Select tools from right panel")
    print("- Click in play area to place objects")
    print("- Drag objects to move them")
    print("- Press R to rotate selected objects")
    print("- Press Delete to remove selected objects")
    print("- Ctrl+S to save, Ctrl+O to load, Ctrl+N for new map")
    print("- ESC to exit")
    
    map_maker = MapMaker()
    map_maker.run()

if __name__ == "__main__":
    main()
def run_demo():
    main()  # or whatever starts your demo

if __name__ == "__main__":
    run_demo()
