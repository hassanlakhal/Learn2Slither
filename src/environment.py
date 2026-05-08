import random
import sys
from enum import Enum
import pygame
from interpreter import Interpreter

class Direction(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3


class SnakeEnv:
    def __init__(self, size=10, mode="OFF"):
        self.size = size
        self.cell_size = 600 // self.size
        self.score = 0
        self.mode = mode
        if self.mode == "ON":
            pygame.init()
            self.screen = pygame.display.set_mode((self.size * self.cell_size, self.size * self.cell_size))
            pygame.display.set_caption("Snake AI - Bonus Ready")
        self.reset()

    def reset(self):
        head_x, head_y = random.randint(2, self.size-3), random.randint(2, self.size-3)
        self.snake = [(head_x, head_y), (head_x - 1, head_y), (head_x - 2, head_y)]
        self.green_apples, self.red_apple = [], None
        self.score = 0
        self._spawn_apples()

    def _spawn_apples(self):
        all_occupied = set(self.snake)
        while len(self.green_apples) < 2:
            pos = (random.randint(0, self.size-1), random.randint(0, self.size-1))
            if pos not in all_occupied and pos not in self.green_apples:
                self.green_apples.append(pos)
        while self.red_apple is None:
            pos = (random.randint(0, self.size-1), random.randint(0, self.size-1))
            if pos not in all_occupied and pos not in self.green_apples:
                self.red_apple = pos

    def _check_collisions(self, new_head):
        x, y = new_head
        if x < 0 or x >= self.size or y < 0 or y >= self.size:
            return -100, True
        # Exclude the very last tail segment, as it moves out of the way
        if new_head in self.snake[:-1]:
            return -150, True
        return -0.01, False

    def step(self, action):
        head_x, head_y = self.snake[0]

        if action == Direction.RIGHT: head_x += 1
        elif action == Direction.LEFT: head_x -= 1
        elif action == Direction.UP: head_y -= 1
        elif action == Direction.DOWN: head_y += 1
        
        new_head = (head_x, head_y)
        reward, done = self._check_collisions(new_head)
        if done:
            return reward, done 

        self.snake.insert(0, new_head)
        if new_head in self.green_apples:
            self.green_apples.remove(new_head)
            self._spawn_apples()
            self.score += 5
            return 20, False 
    
        elif new_head == self.red_apple:
            self.red_apple = None
            if len(self.snake) > 2: 
                self.snake.pop()
                self.snake.pop()
                self._spawn_apples()
                return -15, False 
            else:
                self._spawn_apples() 
                return -100, True
        else:
            self.snake.pop()
            self._spawn_apples()
            return reward, False

    def render(self):
        self.screen.fill((240, 240, 240))
        for i in range(self.size + 1):
            pygame.draw.line(self.screen, (200, 200, 200), (i * self.cell_size, 0), (i * self.cell_size, self.size * self.cell_size))
            pygame.draw.line(self.screen, (200, 200, 200), (0, i * self.cell_size), (self.size * self.cell_size, i * self.cell_size))

        for x, y in self.green_apples:
            pygame.draw.rect(self.screen, (46, 204, 113), (x * self.cell_size + 1, y * self.cell_size + 1, self.cell_size - 2, self.cell_size - 2))
        if self.red_apple:
            rx, ry = self.red_apple
            pygame.draw.rect(self.screen, (231, 76, 60), (rx * self.cell_size + 1, ry * self.cell_size + 1, self.cell_size - 2, self.cell_size - 2))
        for i, (x, y) in enumerate(self.snake):
            color = (41, 128, 185) if i == 0 else (52, 152, 219)
            pygame.draw.rect(self.screen, color, (x * self.cell_size + 1, y * self.cell_size + 1, self.cell_size - 2, self.cell_size - 2))
        pygame.display.flip()

# if __name__ == "__main__":
#     size = int(sys.argv[1]) if len(sys.argv) > 1 else 10
#     env = SnakeEnv(size=size)
#     interpreter = Interpreter(env, vision_range=7)
#     running, clock = True, pygame.time.Clock()

#     while running:
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT: running = False
#             if event.type == pygame.KEYDOWN:
#                 action = None
#                 if event.key == pygame.K_RIGHT: action = Direction.RIGHT
#                 elif event.key == pygame.K_LEFT: action = Direction.LEFT
#                 elif event.key == pygame.K_UP: action = Direction.UP
#                 elif event.key == pygame.K_DOWN: action = Direction.DOWN
#                 if action:
#                     reward, done = env.step(action)
#                     print(f"Vision : {interpreter.get_state()} reward: {reward}")
#                     if done: env.reset()
#         env.render_gui()
#         clock.tick(15)
#     pygame.quit()