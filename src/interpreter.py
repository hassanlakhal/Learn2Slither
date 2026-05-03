class Interpreter:
    def __init__(self, env, vision_range=7):
        self.env = env
        self.vision_range = vision_range 

    def get_state(self):
        head_x, head_y = self.env.snake[0]
        state = (
            self._scan(head_x, head_y, 0, -1) +  
            self._scan(head_x, head_y, 0, 1)  +  
            self._scan(head_x, head_y, -1, 0) +  
            self._scan(head_x, head_y, 1, 0)
        )
        return state

    def _scan(self, x, y, dx, dy):
        line = ""
        for i in range(1, self.vision_range + 1):
            cur_x, cur_y = x + (dx * i), y + (dy * i)
            
           
            if not (0 <= cur_x < self.env.size and 0 <= cur_y < self.env.size):
                remaining = self.vision_range - len(line)
                line += "W" * remaining
                break
            
            pos = (cur_x, cur_y)
            if pos in self.env.green_apples:
                line += "G"
            elif pos == self.env.red_apple:
                line += "R"
            elif pos in self.env.snake:
                line += "S"
            else:
                line += "0"
        return line