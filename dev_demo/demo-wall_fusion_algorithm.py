#!/usr/bin/env python3
"""
Wall Fusion Algorithm Demo - Simplified Outline Management
Built on base_original.py foundation - focuses on smart outline rendering with simple collision detection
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

# Play Area Settings
PLAY_AREA_WIDTH = SCREEN_WIDTH - 40
PLAY_AREA_HEIGHT = SCREEN_HEIGHT - 40

# Dot Settings
DOT_RADIUS = 8
RED_DOT_COLOR = (255, 0, 0)
DOT_SPEED = 6
DOT_MAX_SPEED = 12

# Wall Settings - Simplified
WALL_SIZE = 100
WALL_COLOR = (128, 128, 128)  # Grey fill
WALL_OUTLINE_COLOR = (255, 255, 255)  # White outline
WALL_OUTLINE_WIDTH = 3

class DraggableWall:
    """Draggable wall rectangle with smart outline rendering"""
    def __init__(self, x, y, width, height, wall_id):
        self.rect = pygame.Rect(x, y, width, height)
        self.wall_id = wall_id
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0

    def handle_mouse_down(self, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            self.dragging = True
            self.drag_offset_x = mouse_pos[0] - self.rect.x
            self.drag_offset_y = mouse_pos[1] - self.rect.y
            return True
        return False

    def handle_mouse_up(self):
        self.dragging = False

    def handle_mouse_motion(self, mouse_pos):
        if self.dragging:
            self.rect.x = mouse_pos[0] - self.drag_offset_x
            self.rect.y = mouse_pos[1] - self.drag_offset_y

class PixelPerfectOutlineManager:
    """Pixel-perfect outline management - only hides exact overlapping portions"""
    
    def __init__(self):
        pass
    
    def get_rectangle_intersection(self, rect1, rect2):
        """Get the exact pixel intersection between two rectangles"""
        left = max(rect1.left, rect2.left)
        top = max(rect1.top, rect2.top)
        right = min(rect1.right, rect2.right)
        bottom = min(rect1.bottom, rect2.bottom)
        
        if left < right and top < bottom:
            return pygame.Rect(left, top, right - left, bottom - top)
        return None
    
    def get_edge_segments_to_draw(self, wall, all_walls):
        """Get precise segments of each wall edge that should have outlines"""
        rect = wall.rect
        segments_to_draw = []
        
        # Process each edge separately
        edges = [
            ("top", rect.left, rect.top, rect.right, rect.top),
            ("bottom", rect.left, rect.bottom, rect.right, rect.bottom),
            ("left", rect.left, rect.top, rect.left, rect.bottom),
            ("right", rect.right, rect.top, rect.right, rect.bottom)
        ]
        
        for edge_name, start_x, start_y, end_x, end_y in edges:
            # Get non-overlapping segments for this edge
            visible_segments = self.get_visible_segments_for_edge(
                edge_name, start_x, start_y, end_x, end_y, wall, all_walls)
            
            for segment in visible_segments:
                segments_to_draw.append((edge_name, segment))
        
        return segments_to_draw
    
    def get_visible_segments_for_edge(self, edge_name, start_x, start_y, end_x, end_y, current_wall, all_walls):
        """Calculate which portions of an edge should be visible (pixel-perfect)"""
        # Create list of blocked intervals along this edge
        blocked_intervals = []
        
        for other_wall in all_walls:
            if other_wall == current_wall:
                continue
                
            # Get intersection between walls
            intersection = self.get_rectangle_intersection(current_wall.rect, other_wall.rect)
            if not intersection:
                continue
            
            # Calculate which part of this edge is blocked by the intersection
            if edge_name == "top" and intersection.top <= start_y <= intersection.bottom:
                # Top edge blocked where intersection overlaps horizontally
                blocked_start = max(start_x, intersection.left)
                blocked_end = min(end_x, intersection.right)
                if blocked_start < blocked_end:
                    blocked_intervals.append((blocked_start, blocked_end))
                    
            elif edge_name == "bottom" and intersection.top <= start_y <= intersection.bottom:
                # Bottom edge blocked where intersection overlaps horizontally
                blocked_start = max(start_x, intersection.left)
                blocked_end = min(end_x, intersection.right)
                if blocked_start < blocked_end:
                    blocked_intervals.append((blocked_start, blocked_end))
                    
            elif edge_name == "left" and intersection.left <= start_x <= intersection.right:
                # Left edge blocked where intersection overlaps vertically
                blocked_start = max(start_y, intersection.top)
                blocked_end = min(end_y, intersection.bottom)
                if blocked_start < blocked_end:
                    blocked_intervals.append((blocked_start, blocked_end))
                    
            elif edge_name == "right" and intersection.left <= start_x <= intersection.right:
                # Right edge blocked where intersection overlaps vertically
                blocked_start = max(start_y, intersection.top)
                blocked_end = min(end_y, intersection.bottom)
                if blocked_start < blocked_end:
                    blocked_intervals.append((blocked_start, blocked_end))
        
        # Merge overlapping blocked intervals
        merged_blocked = self.merge_intervals(blocked_intervals)
        
        # Calculate visible segments (gaps between blocked intervals)
        visible_segments = []
        
        if edge_name in ["top", "bottom"]:
            # Horizontal edge
            current_pos = start_x
            for blocked_start, blocked_end in sorted(merged_blocked):
                if current_pos < blocked_start:
                    # Add visible segment before this blocked interval
                    visible_segments.append(((current_pos, start_y), (blocked_start, start_y)))
                current_pos = max(current_pos, blocked_end)
            
            # Add final segment if there's space
            if current_pos < end_x:
                visible_segments.append(((current_pos, start_y), (end_x, start_y)))
                
        else:
            # Vertical edge
            current_pos = start_y
            for blocked_start, blocked_end in sorted(merged_blocked):
                if current_pos < blocked_start:
                    # Add visible segment before this blocked interval
                    visible_segments.append(((start_x, current_pos), (start_x, blocked_start)))
                current_pos = max(current_pos, blocked_end)
            
            # Add final segment if there's space
            if current_pos < end_y:
                visible_segments.append(((start_x, current_pos), (start_x, end_y)))
        
        return visible_segments
    
    def merge_intervals(self, intervals):
        """Merge overlapping intervals"""
        if not intervals:
            return []
        
        sorted_intervals = sorted(intervals)
        merged = [sorted_intervals[0]]
        
        for current in sorted_intervals[1:]:
            last = merged[-1]
            if current[0] <= last[1]:
                # Overlapping intervals - merge them
                merged[-1] = (last[0], max(last[1], current[1]))
            else:
                # Non-overlapping - add as new interval
                merged.append(current)
        
        return merged

class WallFusionDemoGame:
    """Wall Fusion Algorithm Demo - Simplified Version"""
    
    def __init__(self):
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Wall Fusion Algorithm Demo - Simplified")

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
        except:
            self.score_font = pygame.font.Font(None, int(36 * self.scale))
            self.title_font = pygame.font.Font(None, int(72 * self.scale))
            self.debug_font = pygame.font.Font(None, int(24 * self.scale))
            self.small_font = pygame.font.Font(None, int(18 * self.scale))

        # Player position
        self.red_pos_x = PLAY_AREA_WIDTH // 2
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0

        # Create walls - positioned for easy testing
        self.walls = []
        positions = [
            (PLAY_AREA_WIDTH // 4 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 2 - WALL_SIZE // 2),
            ((PLAY_AREA_WIDTH * 3) // 4 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 2 - WALL_SIZE // 2),
            (PLAY_AREA_WIDTH // 2 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 4 - WALL_SIZE // 2),
            (PLAY_AREA_WIDTH // 2 - WALL_SIZE // 2, (PLAY_AREA_HEIGHT * 3) // 4 - WALL_SIZE // 2),
        ]
        for idx, (x, y) in enumerate(positions):
            self.walls.append(DraggableWall(x, y, WALL_SIZE, WALL_SIZE, f"Wall{idx+1}"))

        # Pixel-perfect outline manager
        self.outline_manager = PixelPerfectOutlineManager()
        
        # Debug mode
        self.debug_mode = False
        self.f3_was_pressed = False
        
        # Clock
        self.clock = pygame.time.Clock()

    def world_to_screen(self, x, y):
        screen_x = int(x * self.scale + self.offset_x)
        screen_y = int(y * self.scale + self.offset_y)
        return screen_x, screen_y

    def screen_to_world(self, screen_x, screen_y):
        world_x = (screen_x - self.offset_x) / self.scale
        world_y = (screen_y - self.offset_y) / self.scale
        return world_x, world_y

    def check_wall_collision(self, x, y, radius):
        """Simple collision detection - check each wall individually"""
        circle_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
        
        for wall in self.walls:
            if circle_rect.colliderect(wall.rect):
                return wall.rect
        
        return None

    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_ESCAPE]:
            return False
        
        # Toggle debug mode with F3
        f3_is_pressed = keys[pygame.K_F3]
        if f3_is_pressed and not self.f3_was_pressed:
            self.debug_mode = not self.debug_mode
        self.f3_was_pressed = f3_is_pressed

        # Player movement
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

        # Apply physics
        self.red_vel_x += red_accel_x
        self.red_vel_y += red_accel_y

        if red_accel_x == 0 and red_accel_y == 0:
            self.red_vel_x *= 0.9
            self.red_vel_y *= 0.9

        red_speed = math.hypot(self.red_vel_x, self.red_vel_y)
        if red_speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor

        # Movement with collision detection
        new_x = self.red_pos_x + self.red_vel_x
        new_y = self.red_pos_y + self.red_vel_y

        # Check wall collisions - simple approach
        collision_wall = self.check_wall_collision(new_x, self.red_pos_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_x = -self.red_vel_x * 0.7  # Bounce
        else:
            self.red_pos_x = new_x

        collision_wall = self.check_wall_collision(self.red_pos_x, new_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_y = -self.red_vel_y * 0.7  # Bounce
        else:
            self.red_pos_y = new_y

        # Boundary checking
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

        # Update direction
        if red_speed > 0.5:
            length = math.hypot(self.red_vel_x, self.red_vel_y)
            if length > 0:
                self.red_dir_x = self.red_vel_x / length
                self.red_dir_y = self.red_vel_y / length

        return True

    def handle_mouse_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                world_pos = self.screen_to_world(event.pos[0], event.pos[1])
                for wall in self.walls:
                    if wall.handle_mouse_down(world_pos):
                        break
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                for wall in self.walls:
                    wall.handle_mouse_up()
        elif event.type == pygame.MOUSEMOTION:
            world_pos = self.screen_to_world(event.pos[0], event.pos[1])
            for wall in self.walls:
                wall.handle_mouse_motion(world_pos)

    def draw_play_area(self):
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

    def draw_walls(self):
        """Draw walls with pixel-perfect outline management"""
        
        # First pass: Draw all wall fills
        for wall in self.walls:
            screen_x, screen_y = self.world_to_screen(wall.rect.x, wall.rect.y)
            screen_width = int(wall.rect.width * self.scale)
            screen_height = int(wall.rect.height * self.scale)
            screen_rect = pygame.Rect(screen_x, screen_y, screen_width, screen_height)
            
            # Draw grey fill
            pygame.draw.rect(self.screen, WALL_COLOR, screen_rect)
        
        # Second pass: Draw pixel-perfect outline segments
        for wall in self.walls:
            # Get precise segments that should have outlines drawn
            segments_to_draw = self.outline_manager.get_edge_segments_to_draw(wall, self.walls)
            outline_width = max(1, int(WALL_OUTLINE_WIDTH * self.scale))
            
            # Draw each visible segment
            for edge_name, segment in segments_to_draw:
                # Convert world coordinates to screen coordinates
                start_world, end_world = segment
                start_screen = self.world_to_screen(start_world[0], start_world[1])
                end_screen = self.world_to_screen(end_world[0], end_world[1])
                
                pygame.draw.line(self.screen, WALL_OUTLINE_COLOR,
                               start_screen, end_screen, outline_width)

    def draw_dot(self, x, y, color):
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        
        # Draw dot with glow
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
        
        # Highlight
        highlight_x = int(screen_x - scaled_radius // 2)
        highlight_y = int(screen_y - scaled_radius // 2)
        pygame.draw.circle(self.screen, (255, 255, 255), (highlight_x, highlight_y), max(1, scaled_radius // 3))

    def draw_direction_indicator(self, x, y, dir_x, dir_y, color):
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
        if not self.debug_mode:
            return
        
        debug_info = [
            "=== SIMPLIFIED WALL OUTLINE DEBUG ===",
            f"FPS: {self.clock.get_fps():.1f}",
            f"Player: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
            f"Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
            "",
            "=== WALL STATUS ===",
        ]
        
        for idx, wall in enumerate(self.walls):
            debug_info.append(f"Wall {idx+1}: ({wall.rect.x}, {wall.rect.y}) Dragging: {wall.dragging}")
            
            # Show which segments are being drawn
            segments_to_draw = self.outline_manager.get_edge_segments_to_draw(wall, self.walls)  # <-- FIXED HERE
            segment_names = [seg[0] for seg in segments_to_draw]
            debug_info.append(f"  Outline segments: {segment_names}")
        
        debug_info.extend([
            "",
            "=== ALGORITHM STATUS ===",
            "Approach: Advanced overlap detection",
            "Handles: Full/partial overlap, corners",
            "Collision: Individual wall rectangles",
            "",
            "=== CONTROLS ===",
            "WASD: Move Player",
            "Mouse: Drag Walls", 
            "F3: Toggle Debug",
            "ESC: Exit"
        ])
        
        # Draw debug info in top-right corner
        start_x = self.actual_width - 450
        start_y = 20
        line_idx = 0
        
        for text in debug_info:
            if text.startswith("==="):
                color = (255, 255, 0)  # Yellow headers
            elif text == "":
                continue
            else:
                color = (255, 255, 255)  # White text
            
            debug_surf = self.small_font.render(text, True, color)
            self.screen.blit(debug_surf, (start_x, start_y + line_idx * 20))
            line_idx += 1

    def draw_ui(self):
        title_text = "Wall Fusion Algorithm Demo - Simplified"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        
        instructions = [
            "WASD: Move Red Dot | Mouse: Drag Walls | F3: Debug Info | ESC: Exit",
            "Drag walls together - internal outline lines disappear automatically!"
        ]
        
        for i, instruction in enumerate(instructions):
            instruction_surf = self.debug_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(instruction_surf, (self.actual_width // 2 - instruction_surf.get_width() // 2, 60 + i * 30))

    def draw(self):
        self.screen.fill(BACKGROUND_COLOR)
        self.draw_play_area()
        self.draw_walls()
        self.draw_dot(self.red_pos_x, self.red_pos_y, RED_DOT_COLOR)
        self.draw_direction_indicator(self.red_pos_x, self.red_pos_y, self.red_dir_x, self.red_dir_y, (255, 255, 0))
        self.draw_ui()
        self.draw_debug_info()
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_mouse_events(event)
            
            running = self.handle_input()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()

def main():
    try:
        print("🎮 Wall Fusion Algorithm Demo - Simplified Version! ✨")
        print("")
        print("FOCUS: Smart outline management with simple collision detection")
        print("")
        print("FEATURES:")
        print("- Multiple draggable 100x100 wall rectangles")
        print("- Smart outline rendering - hides internal lines")
        print("- Simple collision detection with original wall sizes")
        print("- Clean external perimeter visualization")
        print("- Comprehensive debug information (F3)")
        print("")
        print("APPROACH:")
        print("- Keep walls as individual rectangles")
        print("- Only hide outline segments where walls touch")
        print("- Collision detection remains simple and fast")
        print("- Visual result: unified appearance, simple implementation")
        print("")
        print("CONTROLS:")
        print("WASD: Move red dot | Mouse: Drag walls | F3: Debug | ESC: Exit")
        print("")
        print("Starting simplified wall fusion demo...")

        game = WallFusionDemoGame()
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
