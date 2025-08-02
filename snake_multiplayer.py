import pygame
import random
import sys
from enum import Enum
from typing import List, Tuple

# Initialize pygame
pygame.init()

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Debug configuration
DEBUG_MODE = False  # Change to True to see debug messages

# Game configuration
COUNTDOWN_SECONDS = 3  # Countdown seconds
INITIAL_SPEED = 5  # Initial FPS (slower)
NORMAL_SPEED = 10  # Normal FPS
SPEED_INCREASE_AFTER = 30  # Seconds to increase speed
GAME_TIME_LIMIT = 300  # Time limit in seconds (5 minutes)

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 100, 0)
DARK_BLUE = (0, 0, 100)

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class Snake:
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], controls: dict, name: str):
        self.body = [(x, y)]
        self.direction = Direction.RIGHT
        self.color = color
        self.controls = controls
        self.score = 0
        self.alive = True
        self.growing = False
        self.name = name
        self.previous_head = None
    
    def move(self):
        if not self.alive:
            return
        
        # Save previous head position
        self.previous_head = self.body[0] if self.body else None
            
        dx, dy = self.direction.value
        new_head = (self.body[0][0] + dx, self.body[0][1] + dy)
        
        # Check borders
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or 
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            if DEBUG_MODE:
                print(f"DEBUG: {self.name} hit the border at position {new_head}")
            self.alive = False
            return
        
        # Check collision with own body (excluding the moving tail)
        if new_head in self.body[:-1]:
            if DEBUG_MODE:
                print(f"DEBUG: {self.name} hit its own body at position {new_head}")
            self.alive = False
            return
        
        self.body.insert(0, new_head)
        if not self.growing:
            self.body.pop()
        else:
            self.growing = False
    
    def grow(self):
        self.growing = True
        self.score += 10
        if DEBUG_MODE:
            print(f"DEBUG: {self.name} grew. Score: {self.score}")
    
    def change_direction(self, new_direction: Direction):
        # Avoid moving in opposite direction
        if (self.direction == Direction.UP and new_direction == Direction.DOWN or
            self.direction == Direction.DOWN and new_direction == Direction.UP or
            self.direction == Direction.LEFT and new_direction == Direction.RIGHT or
            self.direction == Direction.RIGHT and new_direction == Direction.LEFT):
            return
        self.direction = new_direction
        if DEBUG_MODE:
            print(f"DEBUG: {self.name} changed direction to {new_direction.name}")
    
    def draw(self, screen):
        for i, segment in enumerate(self.body):
            x, y = segment
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            
            # Darker head
            if i == 0:
                darker_color = tuple(max(0, c - 50) for c in self.color)
                pygame.draw.rect(screen, darker_color, rect)
            else:
                pygame.draw.rect(screen, self.color, rect)
            
            # Border
            pygame.draw.rect(screen, BLACK, rect, 1)

class Food:
    def __init__(self):
        self.position = self.generate_position()
    
    def generate_position(self):
        return (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
    
    def respawn(self, snake1_body, snake2_body):
        attempts = 0
        while attempts < 100:  # Avoid infinite loop
            self.position = self.generate_position()
            if self.position not in snake1_body and self.position not in snake2_body:
                break
            attempts += 1
        
        if DEBUG_MODE and attempts >= 100:
            print("DEBUG: Warning - Many attempts to generate food")
    
    def draw(self, screen):
        x, y = self.position
        rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, RED, rect)
        pygame.draw.rect(screen, BLACK, rect, 1)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Multiplayer - Snake Game (Enhanced Version)")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 72)
        
        # Create snakes
        self.snake1 = Snake(5, GRID_HEIGHT // 2, GREEN, {
            pygame.K_w: Direction.UP,
            pygame.K_s: Direction.DOWN,
            pygame.K_a: Direction.LEFT,
            pygame.K_d: Direction.RIGHT
        }, "Player 1 (Green)")
        
        self.snake2 = Snake(GRID_WIDTH - 6, GRID_HEIGHT // 2, BLUE, {
            pygame.K_UP: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT
        }, "Player 2 (Blue)")
        
        self.food = Food()
        self.game_over = False
        self.winner = None
        self.frame_count = 0
        self.game_started = False
        self.countdown_timer = COUNTDOWN_SECONDS
        self.last_countdown_update = pygame.time.get_ticks()
        self.game_start_time = 0
        self.current_speed = INITIAL_SPEED
        self.game_time = 0  # Initialize game_time
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_F1:  # Toggle debug
                    global DEBUG_MODE
                    DEBUG_MODE = not DEBUG_MODE
                    print(f"DEBUG_MODE: {'ON' if DEBUG_MODE else 'OFF'}")
                else:
                    self.handle_player_input(event.key)
        return True
    
    def handle_player_input(self, key):
        # Controls for Snake 1 (WASD)
        if key in self.snake1.controls and self.snake1.alive:
            self.snake1.change_direction(self.snake1.controls[key])
        
        # Controls for Snake 2 (Arrow keys)
        if key in self.snake2.controls and self.snake2.alive:
            self.snake2.change_direction(self.snake2.controls[key])
    
    def check_collision_between_snakes(self):
        """Check collisions between snakes more precisely"""
        if not self.snake1.alive or not self.snake2.alive:
            return
        
        snake1_head = self.snake1.body[0]
        snake2_head = self.snake2.body[0]
        
        # Check if heads collide with each other
        if snake1_head == snake2_head:
            if DEBUG_MODE:
                print(f"DEBUG: Head collision at position {snake1_head}")
            # Both snakes die in head collision
            self.snake1.alive = False
            self.snake2.alive = False
            return
        
        # Check if one snake hits the other's body
        # Exclude the moving tail to avoid false collisions
        snake1_body_without_tail = self.snake1.body[1:] if not self.snake1.growing else self.snake1.body[1:-1]
        snake2_body_without_tail = self.snake2.body[1:] if not self.snake2.growing else self.snake2.body[1:-1]
        
        if snake1_head in snake2_body_without_tail:
            if DEBUG_MODE:
                print(f"DEBUG: {self.snake1.name} hit {self.snake2.name}'s body at position {snake1_head}")
            self.snake1.alive = False
        
        if snake2_head in snake1_body_without_tail:
            if DEBUG_MODE:
                print(f"DEBUG: {self.snake2.name} hit {self.snake1.name}'s body at position {snake2_head}")
            self.snake2.alive = False
    
    def update(self):
        if self.game_over:
            return
        
        # Handle countdown
        if not self.game_started:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_countdown_update >= 1000:  # 1 second
                self.countdown_timer -= 1
                self.last_countdown_update = current_time
                
                if self.countdown_timer <= 0:
                    self.game_started = True
                    self.game_start_time = pygame.time.get_ticks()
                    if DEBUG_MODE:
                        print("DEBUG: Game started!")
            return
        
        self.frame_count += 1
        
        # Adjust game speed and check time limit
        if self.game_started:
            self.game_time = (pygame.time.get_ticks() - self.game_start_time) / 1000  # in seconds
            
            # Check time limit
            if self.game_time >= GAME_TIME_LIMIT:
                self.game_over = True
                if self.snake1.score > self.snake2.score:
                    self.winner = "Player 1 (Green)"
                elif self.snake2.score > self.snake1.score:
                    self.winner = "Player 2 (Blue)"
                else:
                    self.winner = "Tie"
                if DEBUG_MODE:
                    print(f"DEBUG: Time limit reached ({GAME_TIME_LIMIT}s). Final score - Green: {self.snake1.score}, Blue: {self.snake2.score}")
                return
            
            # Increase speed after certain time
            if self.game_time >= SPEED_INCREASE_AFTER and self.current_speed == INITIAL_SPEED:
                self.current_speed = NORMAL_SPEED
                if DEBUG_MODE:
                    print(f"DEBUG: Speed increased to {NORMAL_SPEED} FPS")
        
        # Move snakes
        self.snake1.move()
        self.snake2.move()
        
        # Check food collisions
        if self.snake1.alive and self.snake1.body[0] == self.food.position:
            self.snake1.grow()
            self.food.respawn(self.snake1.body, self.snake2.body)
        
        if self.snake2.alive and self.snake2.body[0] == self.food.position:
            self.snake2.grow()
            self.food.respawn(self.snake1.body, self.snake2.body)
        
        # Check collisions between snakes
        self.check_collision_between_snakes()
        
        # Check game over
        if not self.snake1.alive and not self.snake2.alive:
            self.game_over = True
            if self.snake1.score > self.snake2.score:
                self.winner = "Player 1 (Green)"
            elif self.snake2.score > self.snake1.score:
                self.winner = "Player 2 (Blue)"
            else:
                self.winner = "Tie"
            if DEBUG_MODE:
                print(f"DEBUG: Both snakes died. Final score - Green: {self.snake1.score}, Blue: {self.snake2.score}")
        elif not self.snake1.alive:
            self.game_over = True
            self.winner = "Player 2 (Blue)"
            if DEBUG_MODE:
                print(f"DEBUG: Only green snake died. Final score - Green: {self.snake1.score}, Blue: {self.snake2.score}")
        elif not self.snake2.alive:
            self.game_over = True
            self.winner = "Player 1 (Green)"
            if DEBUG_MODE:
                print(f"DEBUG: Only blue snake died. Final score - Green: {self.snake1.score}, Blue: {self.snake2.score}")
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y), 1)
        
        # Draw snakes
        self.snake1.draw(self.screen)
        self.snake2.draw(self.screen)
        
        # Draw food
        self.food.draw(self.screen)
        
        # Draw scores
        score1_text = self.font.render(f"Player 1: {self.snake1.score}", True, GREEN)
        score2_text = self.font.render(f"Player 2: {self.snake2.score}", True, BLUE)
        
        self.screen.blit(score1_text, (10, 10))
        self.screen.blit(score2_text, (SCREEN_WIDTH - score2_text.get_width() - 10, 10))
        
        # Draw instructions
        instructions = [
            "Player 1 (Green): WASD",
            "Player 2 (Blue): Arrow Keys",
            "R: Restart | ESC: Exit | F1: Debug"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.small_font.render(instruction, True, WHITE)
            self.screen.blit(text, (10, SCREEN_HEIGHT - 80 + i * 20))
        
        # Show debug status
        if DEBUG_MODE:
            debug_text = self.small_font.render("DEBUG: ON", True, YELLOW)
            self.screen.blit(debug_text, (SCREEN_WIDTH - 100, SCREEN_HEIGHT - 30))
        
        # Draw countdown
        if not self.game_started:
            countdown_text = self.large_font.render(str(self.countdown_timer), True, YELLOW)
            countdown_rect = countdown_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(countdown_text, countdown_rect)
            
            # Draw preparation message
            prep_text = self.font.render("Get Ready!", True, WHITE)
            prep_rect = prep_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(prep_text, prep_rect)
        else:
            # Show current speed
            if self.current_speed == INITIAL_SPEED:
                speed_text = self.small_font.render("Speed: Slow", True, GREEN)
            else:
                speed_text = self.small_font.render("Speed: Normal", True, YELLOW)
            self.screen.blit(speed_text, (10, 50))
            
            # Show game time
            minutes = int(self.game_time) // 60
            seconds = int(self.game_time) % 60
            time_text = self.small_font.render(f"Time: {minutes:02d}:{seconds:02d}", True, WHITE)
            self.screen.blit(time_text, (SCREEN_WIDTH - 150, 50))
        
        # Draw game over screen
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font.render("GAME OVER!", True, WHITE)
            winner_text = self.font.render(f"Winner: {self.winner}", True, YELLOW)
            restart_text = self.small_font.render("Press R to restart", True, WHITE)
            
            self.screen.blit(game_over_text, 
                           (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 - 60))
            self.screen.blit(winner_text, 
                           (SCREEN_WIDTH // 2 - winner_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 - 20))
            self.screen.blit(restart_text, 
                           (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 + 20))
        
        pygame.display.flip()
    
    def reset_game(self):
        self.snake1 = Snake(5, GRID_HEIGHT // 2, GREEN, {
            pygame.K_w: Direction.UP,
            pygame.K_s: Direction.DOWN,
            pygame.K_a: Direction.LEFT,
            pygame.K_d: Direction.RIGHT
        }, "Player 1 (Green)")
        
        self.snake2 = Snake(GRID_WIDTH - 6, GRID_HEIGHT // 2, BLUE, {
            pygame.K_UP: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT
        }, "Player 2 (Blue)")
        
        self.food = Food()
        self.game_over = False
        self.winner = None
        self.frame_count = 0
        self.game_started = False
        self.countdown_timer = COUNTDOWN_SECONDS
        self.last_countdown_update = pygame.time.get_ticks()
        self.game_start_time = 0
        self.current_speed = INITIAL_SPEED
        self.game_time = 0
        
        if DEBUG_MODE:
            print("DEBUG: Game restarted")
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.current_speed)  # Dynamic speed
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    print("🐍 Snake Multiplayer - Snake Game (Enhanced Version) 🐍")
    print("Features:")
    print("- 3-second countdown")
    print("- Initial slow speed (5 FPS)")
    print("- Normal speed after 30 seconds (10 FPS)")
    print(f"- Time limit: {GAME_TIME_LIMIT // 60} minutes")
    print("\nControls:")
    print("Player 1 (Green): WASD")
    print("Player 2 (Blue): Arrow Keys")
    print("R: Restart | ESC: Exit | F1: Debug")
    print("\nGet ready to play!")
    
    game = Game()
    game.run() 