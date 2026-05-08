import pygame
import sys
import argparse
from agent import Agent
from environment import SnakeEnv, Direction 
from interpreter import Interpreter

def main():
    parser = argparse.ArgumentParser(description="Learn2Slither Reinforcement Learning")
    parser.add_argument('-sessions', type=int, default=1000, help='Number of games to play')
    parser.add_argument('-save', type=str, default='models/model.pth', help='Path to save the model')
    parser.add_argument('-load', type=str, help='Path to load a pre-trained model')
    parser.add_argument('-visual', type=str, choices=['on', 'off'], default='on', help='Display graphics or not')
    parser.add_argument('-dontlearn', action='store_true', help='Disable the learning process (Exploitation only)')
    parser.add_argument('-step-by-step', action='store_true', help='Enable step-by-step mode')
    parser.add_argument('board_size', type=int, nargs='?', default=10, help='Size of the board (Bonus)')
    
    args = parser.parse_args()

    env = SnakeEnv(size=args.board_size, mode=args.visual.upper())
    interpreter = Interpreter(env, vision_range=9)
    agent = Agent()
    clock = pygame.time.Clock()
    if args.load:
        print(f"Loading trained model from {args.load}")
        agent.model.load(args.load)

    if args.dontlearn:
        agent.epsilon = 0 # 100% Exploitation
        agent.exploring = False
        print("Non-learning mode enabled.")

    record = 0
    
    for game_num in range(1, args.sessions + 1):
        env.reset()
        done = False
        
        while not done:
            if args.visual == 'on':
                env.render()
                clock.tick(5)
                if args.step_by_step:
                    input("Press Enter for next step...")

            state_old = interpreter.get_state()

            final_move = agent.get_action(state_old)
            actions_list = [Direction.UP, Direction.DOWN, Direction.LEFT, Direction.RIGHT]
            action = actions_list[final_move.index(1)]

            reward, done = env.step(action)
            score = env.score 
            state_new = interpreter.get_state()

            if not args.dontlearn:
                agent.train_short_memory(state_old, final_move, reward, state_new, done)
                agent.remember(state_old, final_move, reward, state_new, done)
            if args.visual == 'on':
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

        agent.n_games += 1
        if not args.dontlearn:
            # print("used memory")
            agent.train_long_memory() 

        if score > record:
            record = score
            if not args.dontlearn:
                print(f"New record: {record} at game {game_num}.  Saving model... in {args.save}")
                agent.model.save(args.save)

        print(f'Game: {game_num}, Score: {score}, Record: {record}, Epsilon: {agent.epsilon}')

    print(f"Training finished. Max length reached = {record}")
    pygame.quit()

if __name__ == "__main__":
    main()