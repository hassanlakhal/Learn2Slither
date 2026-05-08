class Interpreter:
    def __init__(self, env, vision_range=7):
        self.env = env
        self.vision_range = vision_range 

        self.mapping = {"0": 0.0, "W": -1.0, "S": -1.0, "G": 1.0, "R": -0.5}

    def get_state(self):
        head_x, head_y = self.env.snake[0]
        state = (
            self._scan(head_x, head_y, 0, -1) +  # UP
            self._scan(head_x, head_y, 0, 1)  +  # DOWN
            self._scan(head_x, head_y, -1, 0) +  # LEFT
            self._scan(head_x, head_y, 1, 0)  +  # RIGHT
            
            self._scan(head_x, head_y, -1, -1) + # UP-LEFT
            self._scan(head_x, head_y, 1, -1)  + # UP-RIGHT
            self._scan(head_x, head_y, -1, 1)  + # DOWN-LEFT
            self._scan(head_x, head_y, 1, 1)     # DOWN-RIGHT
        )
        return state

    def _scan(self, x, y, dx, dy):
        line_data = []
        for i in range(1, self.vision_range + 1):
            cur_x, cur_y = x + (dx * i), y + (dy * i)
            
            if not (0 <= cur_x < self.env.size and 0 <= cur_y < self.env.size):
                remaining = self.vision_range - len(line_data)
                for _ in range(remaining):
                    line_data.append(self.mapping["W"]) 
                break
            
            pos = (cur_x, cur_y)
            if pos in self.env.green_apples:
                line_data.append(self.mapping["G"])
            elif pos == self.env.red_apple:
                line_data.append(self.mapping["R"])
            elif pos in self.env.snake:
                line_data.append(self.mapping["S"]) 
            else:
                line_data.append(self.mapping["0"]) 
        return line_data