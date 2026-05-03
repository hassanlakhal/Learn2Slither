import random
from enum import Enum
import pygame
from interpreter import Interpreter

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4

class SnakeEnv:
    def __init__(self):
        self.size = 10
        pygame.init()
        self.cell_size = 40
        self.screen = pygame.display.set_mode((
                self.size * self.cell_size,
                self.size * self.cell_size
            )
            )
        pygame.display.set_caption("Snake Game")
        self.reset()

    def reset(self):
        head_x = random.randint(2, 7)
        head_y = random.randint(2, 7)

        self.snake = [
                    (head_x, head_y),
                    (head_x - 1, head_y),
                    (head_x - 2, head_y)
                    ]

        self.green_apples = []
        self.red_apple = None

        self._spawn_apples()

    def _spawn_apples(self):
        all_occupied = set(self.snake)

        while len(self.green_apples) < 2:
            pos = (random.randint(0, 9), random.randint(0, 9))
            if pos not in all_occupied and pos not in self.green_apples:
                self.green_apples.append(pos)

        while self.red_apple is None:
            pos = (random.randint(0, 9), random.randint(0, 9))
            if pos not in all_occupied and pos not in self.green_apples:
                self.red_apple = pos

    def _check_collisions(self, new_head):

        head_x, head_y = new_head
        all_occupied = set(self.snake)

        if head_x < 0 or head_x > 9 or head_y < 0 or head_y > 9:
            print("Game Over: Wall Collision")
            return True
        
        if new_head in all_occupied:
            print("Game Over: Self Collision")
            return True
        
        return False

    def step(self, action):
        head_x, head_y = self.snake[0]
        
        if action == Direction.RIGHT: head_x += 1
        elif action == Direction.LEFT: head_x -= 1
        elif action == Direction.UP: head_y -= 1
        elif action == Direction.DOWN: head_y += 1
        
        new_head = (head_x, head_y)
        
        # 2. Check Collisions
        if self._check_collisions(new_head):
            return -100, True 

        self.snake.insert(0, new_head)
        
        if new_head in self.green_apples:
            self.green_apples.remove(new_head)
            self._spawn_apples() 
            return 10, False
            
        elif new_head == self.red_apple:
            self.red_apple = None
            self.snake.pop() # Pop 1 (Standard move)
            self.snake.pop() # Pop 2 (Shrinkage)
            
            if len(self.snake) == 0:
                return -100, True
                
            self._spawn_apples() 
            return -10, False
            
        else:
            self.snake.pop()
            return -1, False
    
    def render_gui(self):
        self.screen.fill((235, 235, 235))

        for i in range(self.size + 1):
            pygame.draw.line(self.screen, (150, 150, 150), (i * self.cell_size, 0), (i * self.cell_size, 400))
            pygame.draw.line(self.screen, (150, 150, 150), (0, i * self.cell_size), (400, i * self.cell_size))

        for x, y in self.green_apples:
            pygame.draw.rect(self.screen, (0, 255, 0), (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size))
        
        if self.red_apple:
            rx, ry = self.red_apple
            pygame.draw.rect(self.screen, (255, 0, 0), (rx * self.cell_size, ry * self.cell_size, self.cell_size, self.cell_size))

        for x, y in self.snake:
            pygame.draw.rect(self.screen, (20, 50, 255), (x * self.cell_size, y * self.cell_size, self.cell_size, self.cell_size))

        pygame.display.flip()

    def render(self):
        grid = [["0" for _ in range(self.size)] for _ in range(self.size)]
        
        for x, y in self.green_apples:
            grid[y][x] = "G"
            
        if self.red_apple:
            rx, ry = self.red_apple
            grid[ry][rx] = "R"
            
        for i, (x, y) in enumerate(self.snake):
            if i == 0:
                grid[y][x] = "H"
            else:
                grid[y][x] = "S"
                
        print("\n" + "="*20)
        for row in grid:
            print(" ".join(row))
        print("="*20)

env = SnakeEnv()
running = True
clock = pygame.time.Clock()

interpreter = Interpreter(env)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            action = None
            if event.key == pygame.K_RIGHT: action = Direction.RIGHT
            elif event.key == pygame.K_LEFT: action = Direction.LEFT
            elif event.key == pygame.K_UP: action = Direction.UP
            elif event.key == pygame.K_DOWN: action = Direction.DOWN
        
            if action:
                reward, done = env.step(action)
                current_state = interpreter.get_state() 
                print(f"Snake Vision: {current_state}")
                
                if done:
                    env.reset()
    env.render_gui()
    # env.render()
    clock.tick(10) 

pygame.quit()
