class Interpreter:
    def __init__(self, env):
        self.env = env

    def get_state(self):
        head_x, head_y = self.env.snake[0]
        
        state = (
            self._scan(head_x, head_y, 0, -1) +  # UP
            self._scan(head_x, head_y, 0, 1)  +  # DOWN
            self._scan(head_x, head_y, -1, 0) +  # LEFT
            self._scan(head_x, head_y, 1, 0)     # RIGHT
        )
        return state

    def _scan(self, x, y, dx, dy):
        line = ""
        cur_x, cur_y = x + dx, y + dy
        
        while 0 <= cur_x < 10 and 0 <= cur_y < 10:
            pos = (cur_x, cur_y)
            
            if pos in self.env.green_apples:
                line += "G"
            elif pos == self.env.red_apple:
                line += "R"
            elif pos in self.env.snake:
                line += "S"
            else:
                line += "0"
            
            cur_x += dx
            cur_y += dy
            
        return line + "W"