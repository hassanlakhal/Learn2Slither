import numpy as np
from environment import Direction

class Interpreter:
    def __init__(self, env):
        self.env = env

    def get_state(self):
        head_x, head_y = self.env.snake[0]
        
        radar_data = []
        directions = [
            (0, -1), # UP
            (0, 1),  # DOWN
            (-1, 0), # LEFT
            (1, 0)   # RIGHT
        ]
        
        for dx, dy in directions:
            radar_data.extend(self._scan(head_x, head_y, dx, dy))
        
        dir_u = 1.0 if self.env.direction == Direction.UP else 0.0
        dir_d = 1.0 if self.env.direction == Direction.DOWN else 0.0
        dir_l = 1.0 if self.env.direction == Direction.LEFT else 0.0
        dir_r = 1.0 if self.env.direction == Direction.RIGHT else 0.0
        compass_data = [dir_u, dir_d, dir_l, dir_r]

        
        danger_data = [
            1.0 if self.env.is_dangerous(head_x, head_y - 1) else 0.0,
            1.0 if self.env.is_dangerous(head_x, head_y + 1) else 0.0,
            1.0 if self.env.is_dangerous(head_x - 1, head_y) else 0.0,
            1.0 if self.env.is_dangerous(head_x + 1, head_y) else 0.0
        ]

        return np.array(radar_data + compass_data + danger_data, dtype=float)

    def _scan(self, x, y, dx, dy):
        apple_found = 0.0
        wall_dist = 0.0
        body_dist = 0.0

        for i in range(1, self.env.size + 1):
            cur_x, cur_y = x + (dx * i), y + (dy * i)
            
            if not (0 <= cur_x < self.env.size and 0 <= cur_y < self.env.size):
                wall_dist = 1.0 / i
                break
            
            if (cur_x, cur_y) in self.env.snake[1:] and body_dist == 0:
                body_dist = 1.0 / i
            
            if (cur_x, cur_y) in self.env.green_apples:
                apple_found = 1.0
        
        return [apple_found, wall_dist, body_dist]