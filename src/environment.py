import random


class SnakeEnv:
    def __init__(self):
        self.size = 10
        self.reset()

    def reset(self):
        head_x = random.randint(2, 7)
        head_y = random.randint(2, 7)

        gp_x_1 = random.randint(2, 7)
        gp_y_1 = random.randint(2, 7)

        gp_x_2 = random.randint(2, 7)
        gp_y_2 = random.randint(2, 7)

        rp_x = random.randint(2, 7)
        rp_y = random.randint(2, 7)
        self.snake = [
                    (head_x, head_y),
                    (head_x - 1, head_y),
                    (head_x - 2, head_y)
                    ]
        self.green_apples = [(gp_x_1, gp_y_1), (gp_x_2, gp_y_2)]
        self.red_apple = [(rp_x, rp_y)]
        # self._spawn_apples()
    def step(self):
        pass


env = SnakeEnv()

# env.reset()