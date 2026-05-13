import torch
import random
import numpy as np
from collections import deque
from interface import Linear_QNet, QTrainer

MAX_MEMORY = 100_000
BATCH_SIZE = 1024
LR = 0.001 # Learning Rate

class Agent:
    def __init__(self):
        self.n_games = 0
        self.epsilon = 1 # randomness
        self.gamma = 0.99 # discount rate (Bellman)
        self.memory = deque(maxlen=MAX_MEMORY) 
        
        # Input: 28 (Vision), Hidden: 512, Output: 4 (Actions)
        self.model = Linear_QNet(16, 256, 4)
        self.trainer = QTrainer(self.model, lr=LR, gamma=self.gamma)

    def remember(self, state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def train_long_memory(self):
        if len(self.memory) > BATCH_SIZE:
            mini_sample = random.sample(self.memory, BATCH_SIZE)
        else:
            mini_sample = self.memory

        states, actions, rewards, next_states, dones = zip(*mini_sample)
        self.trainer.train_step(states, actions, rewards, next_states, dones)

    def train_short_memory(self, state, action, reward, next_state, done):
        self.trainer.train_step(state, action, reward, next_state, done)

    def get_action(self, state):
        # Only decay epsilon if agent is still meant to be exploring
        if hasattr(self, 'exploring') and not self.exploring:
            self.epsilon = 0
        else:
            self.epsilon = max(0, 80 - self.n_games * 0.8)
            
        final_move = [0, 0, 0, 0] # [UP, DOWN, LEFT, RIGHT]
        
        if random.randint(0, 200) < self.epsilon:
            move = random.randint(0, 3)
            final_move[move] = 1
        else:
            state0 = torch.tensor(state, dtype=torch.float)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()
            final_move[move] = 1

        return final_move