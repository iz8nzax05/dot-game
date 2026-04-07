#!/usr/bin/env python3
"""
Wall Fusion Algorithm Demo - Multi-Wall Version
Built on base_original.py foundation - focuses on real-time wall fusion with collision detection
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

# Wall Fusion Algorithm Settings
WALL_SIZE = 100
WALL_COLOR = (128, 128, 128)
WALL_OUTLINE_COLOR = (255, 255, 255)
WALL_OUTLINE_WIDTH = 3
FUSED_WALL_OUTLINE_COLOR = (255, 255, 255)

class DraggableWall:
    """Draggable wall rectangle with fusion capabilities"""
    def __init__(self, x, y, width, height, wall_id):
        self.rect = pygame.Rect(x, y, width, height)
        self.wall_id = wall_id
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0
        self.is_fused = False
        self.fused_with = []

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

    def get_collision_rects(self):
        return [self.rect]

class DisjointSet:
    """Union-Find structure for fusion groups"""
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        px = self.find(x)
        py = self.find(y)
        if px != py:
            self.parent[py] = px

    def groups(self):
        group_map = {}
        for i in range(len(self.parent)):
            root = self.find(i)
            group_map.setdefault(root, []).append(i)
        return list(group_map.values())

class WallFusionAlgorithm:
    """Handles real-time wall fusion detection and outline generation"""
    def __init__(self):
        self.fusion_groups = []

    def detect_overlaps(self, walls):
        overlapping_pairs = []
        for i, wall1 in enumerate(walls):
            for j, wall2 in enumerate(walls):
                if i < j:
                    if self.walls_overlap_or_touch(wall1.rect, wall2.rect):
                        overlapping_pairs.append((i, j))
        return overlapping_pairs

    def walls_overlap_or_touch(self, rect1, rect2):
        return not (rect1.right < rect2.left or 
                   rect2.right < rect1.left or 
                   rect1.bottom < rect2.top or 
                   rect2.bottom < rect1.top)

    def generate_fusion_groups(self, walls):
        n = len(walls)
        ds = DisjointSet(n)
        overlapping_pairs = self.detect_overlaps(walls)
        for i, j in overlapping_pairs:
            ds.union(i, j)
        groups = ds.groups()
        # Mark fusion state
        for wall in walls:
            wall.is_fused = False
            wall.fused_with = []
        for group in groups:
            if len(group) > 1:
                for idx in group:
                    walls[idx].is_fused = True
                    walls[idx].fused_with = [i for i in group if i != idx]
        return groups

    def get_fused_outline_rect(self, wall_group, walls):
        if not wall_group:
            return None
        min_x = min(walls[i].rect.x for i in wall_group)
        min_y = min(walls[i].rect.y for i in wall_group)
        max_x = max(walls[i].rect.right for i in wall_group)
        max_y = max(walls[i].rect.bottom for i in wall_group)
        return pygame.Rect(min_x, min_y, max_x - min_x, max_y - min_y)

class WallFusionDemoGame:
    """Wall Fusion Algorithm Demo - Multi-Wall Version"""
    def __init__(self):
        info = pygame.display.Info()
        self.actual_width = info.current_w
        self.actual_height = info.current_h
        self.screen = pygame.display.set_mode((self.actual_width, self.actual_height), pygame.FULLSCREEN)
        pygame.display.set_caption("Wall Fusion Algorithm Demo")

        self.scale_x = self.actual_width / SCREEN_WIDTH
        self.scale_y = self.actual_height / SCREEN_HEIGHT
        self.scale = min(self.scale_x, self.scale_y)
        self.offset_x = (self.actual_width - PLAY_AREA_WIDTH * self.scale) / 2
        self.offset_y = (self.actual_height - PLAY_AREA_HEIGHT * self.scale) / 2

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

        self.red_pos_x = PLAY_AREA_WIDTH // 2
        self.red_pos_y = PLAY_AREA_HEIGHT // 2
        self.red_vel_x = 0
        self.red_vel_y = 0
        self.red_dir_x = 1
        self.red_dir_y = 0

        # Add as many walls as you want here!
        self.walls = []
        positions = [
            (PLAY_AREA_WIDTH // 4 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 2 - WALL_SIZE // 2),
            ((PLAY_AREA_WIDTH * 3) // 4 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 2 - WALL_SIZE // 2),
            (PLAY_AREA_WIDTH // 2 - WALL_SIZE // 2, PLAY_AREA_HEIGHT // 4 - WALL_SIZE // 2),
            (PLAY_AREA_WIDTH // 2 - WALL_SIZE // 2, (PLAY_AREA_HEIGHT * 3) // 4 - WALL_SIZE // 2),
        ]
        for idx, (x, y) in enumerate(positions):
            self.walls.append(DraggableWall(x, y, WALL_SIZE, WALL_SIZE, f"Wall{idx+1}"))

        self.fusion_algorithm = WallFusionAlgorithm()
        self.fusion_groups = []
        self.debug_mode = False
        self.f3_was_pressed = False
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
        circle_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
        # Check collision with fused groups first
        for group in self.fusion_groups:
            if len(group) > 1:
                fused_rect = self.fusion_algorithm.get_fused_outline_rect(group, self.walls)
                if fused_rect and circle_rect.colliderect(fused_rect):
                    return fused_rect
        # Then check individual walls not in any group
        grouped = set(idx for group in self.fusion_groups if len(group) > 1 for idx in group)
        for i, wall in enumerate(self.walls):
            if i not in grouped and circle_rect.colliderect(wall.rect):
                return wall.rect
        return None

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            return False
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

        red_speed = math.hypot(self.red_vel_x, self.red_vel_y)
        if red_speed > DOT_MAX_SPEED:
            scale_factor = DOT_MAX_SPEED / red_speed
            self.red_vel_x *= scale_factor
            self.red_vel_y *= scale_factor

        new_x = self.red_pos_x + self.red_vel_x
        new_y = self.red_pos_y + self.red_vel_y

        collision_wall = self.check_wall_collision(new_x, self.red_pos_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_x = -self.red_vel_x * 0.7
        else:
            self.red_pos_x = new_x

        collision_wall = self.check_wall_collision(self.red_pos_x, new_y, DOT_RADIUS)
        if collision_wall:
            self.red_vel_y = -self.red_vel_y * 0.7
        else:
            self.red_pos_y = new_y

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

    def update_wall_fusion(self):
        self.fusion_groups = self.fusion_algorithm.generate_fusion_groups(self.walls)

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
        drawn_walls = set()
        for group in self.fusion_groups:
            if len(group) > 1:
                fused_outline = self.fusion_algorithm.get_fused_outline_rect(group, self.walls)
                if fused_outline:
                    screen_x, screen_y = self.world_to_screen(fused_outline.x, fused_outline.y)
                    screen_width = int(fused_outline.width * self.scale)
                    screen_height = int(fused_outline.height * self.scale)
                    screen_rect = pygame.Rect(screen_x, screen_y, screen_width, screen_height)
                    pygame.draw.rect(self.screen, WALL_COLOR, screen_rect)
                    pygame.draw.rect(self.screen, FUSED_WALL_OUTLINE_COLOR, screen_rect, 
                                   max(1, int(WALL_OUTLINE_WIDTH * self.scale)))
                for wall_idx in group:
                    drawn_walls.add(wall_idx)
        for i, wall in enumerate(self.walls):
            if i not in drawn_walls:
                screen_x, screen_y = self.world_to_screen(wall.rect.x, wall.rect.y)
                screen_width = int(wall.rect.width * self.scale)
                screen_height = int(wall.rect.height * self.scale)
                screen_rect = pygame.Rect(screen_x, screen_y, screen_width, screen_height)
                pygame.draw.rect(self.screen, WALL_COLOR, screen_rect)
                pygame.draw.rect(self.screen, WALL_OUTLINE_COLOR, screen_rect, 
                               max(1, int(WALL_OUTLINE_WIDTH * self.scale)))

    def draw_dot(self, x, y, color):
        screen_x, screen_y = self.world_to_screen(x, y)
        scaled_radius = max(2, int(DOT_RADIUS * self.scale))
        glow_color = (color[0]//2, color[1]//2, color[2]//2)
        pygame.draw.circle(self.screen, glow_color, (screen_x, screen_y), scaled_radius + 3)
        pygame.draw.circle(self.screen, color, (screen_x, screen_y), scaled_radius)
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
            "=== WALL FUSION ALGORITHM DEBUG ===",
            f"FPS: {self.clock.get_fps():.1f}",
            f"Player: ({self.red_pos_x:.1f}, {self.red_pos_y:.1f})",
            f"Velocity: ({self.red_vel_x:.1f}, {self.red_vel_y:.1f})",
            "",
            "=== WALL STATUS ===",
        ]
        for idx, wall in enumerate(self.walls):
            debug_info.append(f"Wall {idx+1}: ({wall.rect.x}, {wall.rect.y}) Dragging: {wall.dragging}")
        debug_info.extend([
            "",
            "=== FUSION ALGORITHM ===",
            f"Fusion Groups: {len(self.fusion_groups)}",
            f"Walls Overlapping: {any(len(g) > 1 for g in self.fusion_groups)}",
        ])
        if self.fusion_groups:
            for i, group in enumerate(self.fusion_groups):
                if len(group) > 1:
                    debug_info.append(f"Group {i+1}: Walls {group}")
                    fused_rect = self.fusion_algorithm.get_fused_outline_rect(group, self.walls)
                    if fused_rect:
                        debug_info.append(f"  Bounds: ({fused_rect.x}, {fused_rect.y}, {fused_rect.width}x{fused_rect.height})")
        debug_info.extend([
            "",
            "=== CONTROLS ===",
            "WASD: Move Player",
            "Mouse: Drag Walls",
            "F3: Toggle Debug",
            "ESC: Exit"
        ])
        start_x = self.actual_width - 400
        start_y = 20
        line_idx = 0
        for text in debug_info:
            if text.startswith("==="):
                color = (255, 255, 0)
            elif text == "":
                continue
            else:
                color = (255, 255, 255)
            debug_surf = self.small_font.render(text, True, color)
            self.screen.blit(debug_surf, (start_x, start_y + line_idx * 20))
            line_idx += 1

    def draw_ui(self):
        title_text = "Wall Fusion Algorithm Demo"
        title_surf = self.score_font.render(title_text, True, (255, 255, 255))
        self.screen.blit(title_surf, (self.actual_width // 2 - title_surf.get_width() // 2, 20))
        instructions = [
            "WASD: Move Red Dot | Mouse: Drag Walls | F3: Debug Info | ESC: Exit",
            "Drag walls to test real-time fusion algorithm and collision detection"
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
            self.update_wall_fusion()
            self.draw()
            self.clock.tick(60)
        pygame.quit()

def main():
    try:
        print("🎮 Wall Fusion Algorithm Demo - Multi-Wall Version! ✨")
        print("")
        print("FOCUS: Real-time wall fusion algorithm with collision detection")
        print("")
        print("FEATURES:")
        print("- Multiple draggable 100x100 wall rectangles")
        print("- Real-time fusion detection when walls overlap")
        print("- Unified outline generation for fused walls")
        print("- Player collision with individual and fused walls")
        print("- Comprehensive debug information (F3)")
        print("")
        print("CONTROLS:")
        print("WASD: Move red dot | Mouse: Drag walls | F3: Debug | ESC: Exit")
        print("")
        print("TESTING:")
        print("- Drag walls together to test fusion algorithm")
        print("- Player bounces off walls (individual or fused)")
        print("- F3 shows algorithm details in top-right corner")
        print("")
        print("Starting wall fusion demo...")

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
