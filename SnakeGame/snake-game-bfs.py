import pygame
import random
import sys
from collections import deque


pygame.init()


WIDTH, HEIGHT = 600, 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE


EASY_SPEED = 5
MEDIUM_SPEED = 10
HARD_SPEED = 15


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRID_COLOR = (40, 40, 40)


UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


auto_mode = False
difficulty = "MEDIUM"


screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game with BFS")
clock = pygame.time.Clock()

class Snake:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.length = 1
        self.positions = [((GRID_WIDTH // 2), (GRID_HEIGHT // 2))]
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.color = GREEN
        self.score = 0
        self.alive = True
    
    def get_head_position(self):
        return self.positions[0]
    
    def turn(self, point):
        if self.length > 1 and (point[0] * -1, point[1] * -1) == self.direction:
            return
        else:
            self.direction = point
    
    def move(self):
        if not self.alive:
            return
        
        head = self.get_head_position()
        x, y = self.direction
        new_x = (head[0] + x) % GRID_WIDTH
        new_y = (head[1] + y) % GRID_HEIGHT
        new_head = (new_x, new_y)
        
        if new_head in self.positions[1:]:
            self.alive = False
            return
        
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.positions.pop()
    
    def draw(self, surface):
        for i, p in enumerate(self.positions):
            color = GREEN if i == 0 else self.color
            rect = pygame.Rect((p[0] * GRID_SIZE, p[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, WHITE, rect, 1)
    
    def handle_keys(self):
        global auto_mode, difficulty
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.turn(UP)
                elif event.key == pygame.K_DOWN:
                    self.turn(DOWN)
                elif event.key == pygame.K_LEFT:
                    self.turn(LEFT)
                elif event.key == pygame.K_RIGHT:
                    self.turn(RIGHT)
                elif event.key == pygame.K_r:
                    self.reset()
                elif event.key == pygame.K_a:
                    # Toggle auto mode
                    auto_mode = not auto_mode
                elif event.key == pygame.K_1:
                    # Easy mode
                    difficulty = "EASY"
                elif event.key == pygame.K_2:
                    # Medium mode
                    difficulty = "MEDIUM"
                elif event.key == pygame.K_3:
                    # Hard mode
                    difficulty = "HARD"
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.color = RED
        self.randomize_position()
    
    def randomize_position(self):
        self.position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
    
    def draw(self, surface):
        rect = pygame.Rect((self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, WHITE, rect, 1)

def draw_grid(surface):
    for y in range(0, HEIGHT, GRID_SIZE):
        for x in range(0, WIDTH, GRID_SIZE):
            rect = pygame.Rect((x, y), (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(surface, GRID_COLOR, rect, 1)

def get_neighbors(pos):
    x, y = pos
    neighbors = [
        ((x + 1) % GRID_WIDTH, y),
        (x, (y + 1) % GRID_HEIGHT),
        ((x - 1) % GRID_WIDTH, y),
        (x, (y - 1) % GRID_HEIGHT)
    ]
    return neighbors

def bfs(snake, food):
    """BFS algorithm to find shortest path to food"""
    head = snake.get_head_position()
    queue = deque([(head, [])])
    visited = set([head])
    snake_positions = set(snake.positions)
    
    while queue:
        pos, path = queue.popleft()
        
        if pos == food.position:
            return path
        
        for neighbor in get_neighbors(pos):
            if neighbor not in visited and neighbor not in snake_positions:
                queue.append((neighbor, path + [neighbor]))
                visited.add(neighbor)
    

    for direction in [RIGHT, DOWN, LEFT, UP]:
        x, y = head
        dx, dy = direction
        new_pos = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
        if new_pos not in snake_positions:
            return [new_pos]
    
    return []

def get_direction(from_pos, to_pos):
    x1, y1 = from_pos
    x2, y2 = to_pos
    

    dx = (x2 - x1) % GRID_WIDTH
    if dx > GRID_WIDTH // 2:
        dx = dx - GRID_WIDTH
    
    dy = (y2 - y1) % GRID_HEIGHT
    if dy > GRID_HEIGHT // 2:
        dy = dy - GRID_HEIGHT
    
    if abs(dx) > abs(dy):
        return (1 if dx > 0 else -1, 0)
    else:
        return (0, 1 if dy > 0 else -1)

def get_difficulty_color(difficulty):
    if difficulty == "EASY":
        return GREEN
    elif difficulty == "MEDIUM":
        return YELLOW
    elif difficulty == "HARD":
        return ORANGE
    return WHITE

def get_difficulty_speed(difficulty):
    if difficulty == "EASY":
        return EASY_SPEED
    elif difficulty == "MEDIUM":
        return MEDIUM_SPEED
    elif difficulty == "HARD":
        return HARD_SPEED
    return MEDIUM_SPEED

def show_menu():
    global auto_mode, difficulty
    
    menu_font = pygame.font.SysFont('Courier New', 30)
    title_font = pygame.font.SysFont('Courier New', 50)
    
    title_text = title_font.render('SNAKE GAME', True, GREEN)
    start_text = menu_font.render('Select Difficulty:', True, WHITE)
    easy_text = menu_font.render('1 - EASY', True, GREEN)
    medium_text = menu_font.render('2 - MEDIUM', True, YELLOW)
    hard_text = menu_font.render('3 - HARD', True, ORANGE)
    auto_text = menu_font.render('A - Toggle Auto Mode', True, BLUE)
    auto_status = menu_font.render(f'Auto Mode: {"ON" if auto_mode else "OFF"}', True, BLUE)
    
    screen.fill(BLACK)
    
    screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//4))
    screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2 - 60))
    screen.blit(easy_text, (WIDTH//2 - easy_text.get_width()//2, HEIGHT//2))
    screen.blit(medium_text, (WIDTH//2 - medium_text.get_width()//2, HEIGHT//2 + 40))
    screen.blit(hard_text, (WIDTH//2 - hard_text.get_width()//2, HEIGHT//2 + 80))
    screen.blit(auto_text, (WIDTH//2 - auto_text.get_width()//2, HEIGHT//2 + 140))
    screen.blit(auto_status, (WIDTH//2 - auto_status.get_width()//2, HEIGHT//2 + 180))
    
    pygame.display.update()
    

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    difficulty = "EASY"
                    return
                elif event.key == pygame.K_2:
                    difficulty = "MEDIUM"
                    return
                elif event.key == pygame.K_3:
                    difficulty = "HARD"
                    return
                elif event.key == pygame.K_a:
                    auto_mode = not auto_mode
                    # Update auto status text
                    auto_status = menu_font.render(f'Auto Mode: {"ON" if auto_mode else "OFF"}', True, BLUE)
                    screen.blit(auto_status, (WIDTH//2 - auto_status.get_width()//2, HEIGHT//2 + 180))
                    pygame.display.update()
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

def main():
    global auto_mode, difficulty
    

    show_menu()
    
    snake = Snake()
    food = Food()
    show_path = False
    path = []
    
    while True:
        snake.handle_keys()
        
        if auto_mode and snake.alive:

            if not path:
                path = bfs(snake, food)
            
            if path:
                next_pos = path[0]
                direction = get_direction(snake.get_head_position(), next_pos)
                snake.turn(direction)
                path.pop(0)
        
        snake.move()
        
        if snake.get_head_position() == food.position:
            snake.length += 1
            snake.score += 1
            food.randomize_position()
            path = []
            

            while food.position in snake.positions:
                food.randomize_position()
        
        screen.fill(BLACK)
        draw_grid(screen)
        

        if auto_mode and show_path and path:
            for pos in path:
                rect = pygame.Rect((pos[0] * GRID_SIZE, pos[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
                pygame.draw.rect(screen, BLUE, rect, 1)
        
        snake.draw(screen)
        food.draw(screen)
        

        font = pygame.font.SysFont('Courier New', 20)
        score_text = font.render(f'Score: {snake.score}', True, WHITE)
        mode_text = font.render(f'Mode: {"AUTO" if auto_mode else "MANUAL"}', True, WHITE)
        difficulty_text = font.render(f'Difficulty: {difficulty}', True, get_difficulty_color(difficulty))
        help_text = font.render('1-3: Change difficulty, A: Toggle Auto', True, WHITE)
        
        screen.blit(score_text, (10, 10))
        screen.blit(mode_text, (10, 30))
        screen.blit(difficulty_text, (10, 50))
        screen.blit(help_text, (10, HEIGHT - 30))
        
        if not snake.alive:
            game_over_text = font.render('GAME OVER! Press R to restart', True, WHITE)
            text_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(game_over_text, text_rect)
        
        pygame.display.update()
        clock.tick(get_difficulty_speed(difficulty))

if __name__ == "__main__":
    main()
