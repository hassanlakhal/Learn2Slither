import random
from enum import Enum

class Direction(Enum):
    RIGHT = 1
    LEFT = 2
    UP = 3
    DOWN = 4

class SnakeEnv:
    def __init__(self):
        self.size = 10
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


    def step(self, action):
        head_x, head_y = self.snake[0]
        
        if action == Direction.RIGHT:
            head_x += 1
        elif action == Direction.LEFT:
            head_x -= 1
        elif action == Direction.UP:
            head_y -= 1  
        elif action == Direction.DOWN:
            head_y += 1

        new_head = (head_x, head_y)
        
        self.snake.insert(0, new_head)
        self.snake.pop()

env = SnakeEnv()
env.step(Direction.RIGHT)
# env.reset()
