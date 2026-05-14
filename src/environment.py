import random
import sys
from enum import Enum
import pygame
from collections import deque
import numpy as np

BG        = (10, 10, 20)
BG2       = (18, 18, 35)
PANEL     = (25, 25, 45)
CELL_A    = (20, 20, 38)
CELL_B    = (15, 15, 30)
HEAD_COL  = (0,  220, 80)
BODY_COL  = (0,  160, 60)
BODY_DIM  = (0,  100, 40)
GREEN_APP = (50, 255, 50)
RED_APP   = (255, 60,  60)
BORDER    = (50,  50,  90)


class Direction(Enum):
    UP    = 0
    DOWN  = 1
    LEFT  = 2
    RIGHT = 3


class SnakeEnv:
    def __init__(self, size=10, mode="OFF"):
        self.size      = size
        self.cell_size = 400 // self.size
        self.mode      = mode
        self.max_length   = 0
        self.max_duration = 0
        self.pos_history = deque(maxlen=50)
        if self.mode == "ON":
            pygame.init()
            self.screen = pygame.display.set_mode(
                (self.size * self.cell_size, self.size * self.cell_size))
        self.reset()

    def reset(self):
        hx = random.randint(2, self.size - 3)
        hy = random.randint(2, self.size - 3)
        self.snake        = [(hx, hy), (hx - 1, hy), (hx - 2, hy)]
        self.green_apples = []
        self.red_apple    = None
        self.score        = 0
        self.frame_iteration = 0
        self._spawn_apples()
        self.pos_history = deque(maxlen=50)
        self.direction = Direction.RIGHT

    def _spawn_apples(self):
        occupied = set(self.snake)
        while len(self.green_apples) < 2:
            pos = (random.randint(0, self.size - 1),
                   random.randint(0, self.size - 1))
            if pos not in occupied and pos not in self.green_apples:
                self.green_apples.append(pos)
        while self.red_apple is None:
            pos = (random.randint(0, self.size - 1),
                   random.randint(0, self.size - 1))
            if pos not in occupied and pos not in self.green_apples:
                self.red_apple = pos

    def _check_collisions(self, new_head):
        x, y = new_head
        if x < 0 or x >= self.size or y < 0 or y >= self.size:
            return -100, True
        if new_head in self.snake[:-1]:
            return -150, True
        return 0, False

    def step(self, action):
        self.frame_iteration += 1
        hx, hy = self.snake[0]
        self.direction = action
      
        dist_before = self._get_dist_to_nearest_apple()

        if   action == Direction.RIGHT: hx += 1
        elif action == Direction.LEFT:  hx -= 1
        elif action == Direction.UP:    hy -= 1
        elif action == Direction.DOWN:  hy += 1

        new_head = (hx, hy)
        
        reward, done = self._check_collisions(new_head)

        if self.frame_iteration > self.max_duration:
            self.max_duration = self.frame_iteration
        if len(self.snake) > self.max_length:
            self.max_length = len(self.snake)

        if done:
            return reward, done

        if self.frame_iteration > 100 * self.size: 
            return -10, True

     
        self.snake.insert(0, new_head)

        
        if new_head in self.green_apples:
            self.green_apples.remove(new_head)
            self._spawn_apples()
            self.score += 5
            self.frame_iteration = 0
            return 25, False

        elif new_head == self.red_apple:
            self.red_apple = None
            if len(self.snake) > 2:
                self.snake.pop()
                self.snake.pop()
                self._spawn_apples()
                return -10, False
            else:
                return -100, True

        else:
            self.snake.pop()
            
            dist_after = self._get_dist_to_nearest_apple()
            if dist_after < dist_before:
                r = 0.1  
            else:
                r = -0.2
            self.pos_history.append(self.snake[0])
            std = self._calc_std()
            
            loop_penalty = -0.5 / (std**3 + 1e-6)
            loop_penalty = max(loop_penalty, -2.0) 
            
            final_reward = r + loop_penalty
            return final_reward, False

    def _get_dist_to_nearest_apple(self):
        if not self.green_apples:
            return 0
        hx, hy = self.snake[0]
        distances = [abs(hx - ax) + abs(hy - ay) for ax, ay in self.green_apples]
        return min(distances)

    def _calc_std(self):
        if len(self.pos_history) < 2:
            return 1.0
        xs    = [p[0] for p in self.pos_history]
        ys    = [p[1] for p in self.pos_history]
        std   = np.mean([(np.std(xs) + np.std(ys))]) / self.cell_size
        return std
    
    def is_dangerous(self, x, y):
        if x < 0 or x >= self.size or y < 0 or y >= self.size:
            return True
        if (x, y) in self.snake:
            return True
        return False
    
    @staticmethod
    def _draw_glow(surf, color, cx, cy, radius, alpha=60):
        glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        r, g, b = color
        for i in range(radius, 0, -6):
            a = int(alpha * (1 - i / radius))
            pygame.draw.circle(glow, (r, g, b, a), (radius, radius), i)
        surf.blit(glow, (cx - radius, cy - radius))

    @staticmethod
    def _draw_rounded(surf, color, rect, radius=6):
        pygame.draw.rect(surf, color, rect, border_radius=radius)


    def render(self):
        cs = self.cell_size
        self.screen.fill(BG)

        for row in range(self.size):
            for col in range(self.size):
                c = CELL_A if (row + col) % 2 == 0 else CELL_B
                pygame.draw.rect(self.screen, c,
                                 (col * cs, row * cs, cs, cs))

        pygame.draw.rect(self.screen, BORDER,
                         pygame.Rect(0, 0, self.size * cs, self.size * cs),
                         2, border_radius=4)

        for i in range(self.size + 1):
            pygame.draw.line(self.screen, BORDER,
                             (i * cs, 0), (i * cs, self.size * cs), 1)
            pygame.draw.line(self.screen, BORDER,
                             (0, i * cs), (self.size * cs, i * cs), 1)

        for ax, ay in self.green_apples:
            cx = ax * cs + cs // 2
            cy = ay * cs + cs // 2
            r  = cs // 2 - 4
            self._draw_glow(self.screen, GREEN_APP, cx, cy, cs, 50)
            pygame.draw.circle(self.screen, GREEN_APP, (cx, cy), r)
            pygame.draw.circle(self.screen, (180, 255, 180),
                               (cx - r // 3, cy - r // 3), r // 4)

        if self.red_apple:
            ax, ay = self.red_apple
            cx = ax * cs + cs // 2
            cy = ay * cs + cs // 2
            r  = cs // 2 - 4
            self._draw_glow(self.screen, RED_APP, cx, cy, cs, 50)
            pygame.draw.circle(self.screen, RED_APP, (cx, cy), r)
            pygame.draw.circle(self.screen, (255, 180, 180),
                               (cx - r // 3, cy - r // 3), r // 4)

        total = len(self.snake)
        for i, (sx, sy) in enumerate(self.snake):
            pad  = 3 if i == 0 else 4
            rect = pygame.Rect(sx * cs + pad, sy * cs + pad,
                               cs - pad * 2, cs - pad * 2)
            if i == 0:
                self._draw_glow(self.screen, HEAD_COL,          
                                sx * cs + cs // 2,
                                sy * cs + cs // 2, cs, 40)
                self._draw_rounded(self.screen, HEAD_COL, rect, 7)
                ex = sx * cs + cs // 2
                ey = sy * cs + cs // 2
                pygame.draw.circle(self.screen, (255, 255, 255),
                                   (ex - 4, ey - 3), 3)
                pygame.draw.circle(self.screen, (255, 255, 255),
                                   (ex + 4, ey - 3), 3)
                pygame.draw.circle(self.screen, (0, 0, 0),
                                   (ex - 4, ey - 3), 1)
                pygame.draw.circle(self.screen, (0, 0, 0),
                                   (ex + 4, ey - 3), 1)
            else:
                t   = i / max(total - 1, 1)
                col = tuple(int(BODY_COL[j] + (BODY_DIM[j] - BODY_COL[j]) * t)
                            for j in range(3))
                self._draw_rounded(self.screen, col, rect, 5)
                inner = pygame.Rect(rect.x + 3, rect.y + 3,
                                    rect.w // 2, rect.h // 2)
                shine = tuple(min(255, c + 40) for c in col)
                self._draw_rounded(self.screen, shine, inner, 3)

        pygame.display.flip()