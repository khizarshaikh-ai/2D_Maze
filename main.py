import pygame
import random
import sys

# --- CONFIGURATION & CONSTANTS ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
MAZE_WIDTH = 600
MAZE_HEIGHT = 600
UI_HEIGHT = 100

# Grid dimensions (Must be odd numbers for the wall-carving generation logic)
GRID_COLS = 21
GRID_ROWS = 21

CELL_WIDTH = MAZE_WIDTH // GRID_COLS
CELL_HEIGHT = MAZE_HEIGHT // GRID_ROWS

# Colors (RGB)
COLOR_BG = (10, 15, 30)  # Deep space dark blue
COLOR_WALL = (25, 42, 86)  # Neon dark blue walls
COLOR_PATH = (5, 5, 10)  # Black path
COLOR_PLAYER = (0, 210, 255)  # Cyan player
COLOR_GOAL = (255, 71, 87)  # Coral red goal
COLOR_TEXT = (245, 246, 250)  # Off-white text
COLOR_PANEL = (15, 25, 45)  # UI Banner background


class MazeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Gexton Internship - 2D Maze Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24, bold=True)
        self.reset_game()

    def reset_game(self):
        """Initializes or resets the game state."""
        # 1 = Wall, 0 = Empty Path
        self.grid = [[1 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        self.generate_maze(1, 1)

        # Define Player Starting Position
        self.player_x = 1
        self.player_y = 1

        # Define Goal Position (Bottom Right Open Cell)
        self.goal_x = GRID_COLS - 2
        self.goal_y = GRID_ROWS - 2
        self.grid[self.goal_y][self.goal_x] = 0

        self.moves_count = 0
        self.game_over = False

    def generate_maze(self, cx, cy):
        """Generates a guaranteed solvable maze using Recursive Backtracking Algorithm."""
        self.grid[cy][cx] = 0

        # Define 4 directions: (dx, dy) moving 2 cells at a time
        directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
        random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = cx + dx, cy + dy

            # Check boundaries
            if 0 < nx < GRID_COLS - 1 and 0 < ny < GRID_ROWS - 1:
                if self.grid[ny][nx] == 1:
                    # Carve out the wall between current and next cell
                    self.grid[cy + dy // 2][cx + dx // 2] = 0
                    self.grid[ny][nx] = 0
                    self.generate_maze(nx, ny)

    def handle_input(self):
        """Processes movement keyboard events and collision rules."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                    return

                # Normal gameplay controls
                dx, dy = 0, 0
                if event.key in (pygame.K_UP, pygame.K_w):
                    dy = -1
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    dy = 1
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    dx = 1

                if dx != 0 or dy != 0:
                    new_x = self.player_x + dx
                    new_y = self.player_y + dy

                    # Collision Detection: Ensure target cell inside grid boundaries and is a path (0)
                    if 0 <= new_x < GRID_COLS and 0 <= new_y < GRID_ROWS:
                        if self.grid[new_y][new_x] == 0:
                            self.player_x = new_x
                            self.player_y = new_y
                            self.moves_count += 1

                # Check Win Condition
                if self.player_x == self.goal_x and self.player_y == self.goal_y:
                    self.game_over = True

    def draw(self):
        """Renders everything onto the screen."""
        self.screen.fill(COLOR_BG)

        # Offsets to center the maze on the screen horizontally
        offset_x = (SCREEN_WIDTH - MAZE_WIDTH) // 2
        offset_y = UI_HEIGHT

        # Draw Maze Grid
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                rect = pygame.Rect(offset_x + c * CELL_WIDTH, offset_y + r * CELL_HEIGHT, CELL_WIDTH, CELL_HEIGHT)
                if self.grid[r][c] == 1:
                    pygame.draw.rect(self.screen, COLOR_WALL, rect)
                else:
                    pygame.draw.rect(self.screen, COLOR_PATH, rect)

        # Draw Goal (Red Circle)
        goal_center = (offset_x + self.goal_x * CELL_WIDTH + CELL_WIDTH // 2,
                       offset_y + self.goal_y * CELL_HEIGHT + CELL_HEIGHT // 2)
        pygame.draw.circle(self.screen, COLOR_GOAL, goal_center, min(CELL_WIDTH, CELL_HEIGHT) // 3)

        # Draw Player (Cyan Circle)
        player_center = (offset_x + self.player_x * CELL_WIDTH + CELL_WIDTH // 2,
                         offset_y + self.player_y * CELL_HEIGHT + CELL_HEIGHT // 2)
        pygame.draw.circle(self.screen, COLOR_PLAYER, player_center, min(CELL_WIDTH, CELL_HEIGHT) // 2.5)

        # Draw UI Control Panel Banner
        pygame.draw.rect(self.screen, COLOR_PANEL, (0, 0, SCREEN_WIDTH, UI_HEIGHT))

        # Performance/Feedback text
        text_moves = self.font.render(f"Moves: {self.moves_count}", True, COLOR_TEXT)
        self.screen.blit(text_moves, (30, 35))

        text_controls = self.font.render("Controls: Arrow Keys or WASD", True, COLOR_TEXT)
        self.screen.blit(text_controls, (SCREEN_WIDTH - text_controls.get_width() - 30, 35))

        # Overlay Menu if Game Over / Won
        if self.game_over:
            # Semi-transparent overlay box
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))  # Dim look
            self.screen.blit(overlay, (0, 0))

            win_msg = self.font.render(f"🎉 SUCCESS! Completed in {self.moves_count} moves! 🎉", True, (0, 255, 128))
            restart_msg = self.font.render("Press 'R' to Generate New Maze  |  Press 'Q' to Quit", True, COLOR_TEXT)

            self.screen.blit(win_msg, (SCREEN_WIDTH // 2 - win_msg.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(restart_msg, (SCREEN_WIDTH // 2 - restart_msg.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        pygame.display.flip()

    def run(self):
        while True:
            self.handle_input()
            self.draw()
            self.clock.tick(60)  # Frame-rate capping


if __name__ == "__main__":
    game = MazeGame()
    game.run()