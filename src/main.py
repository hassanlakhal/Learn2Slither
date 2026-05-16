import pygame
import sys
import argparse
from agent import Agent
from environment import SnakeEnv, Direction
from interpreter import Interpreter


def print_radar(env, action_name, reward):
    """Prints the radar view in the terminal exactly as requested."""
    head = env.snake[0]
    size = env.size

    def get_char(x, y):
        pos = (x, y)
        if x < 0 or x >= size or y < 0 or y >= size:
            return 'W'
        if pos in env.green_apples:
            return 'G'
        if pos == env.red_apple:
            return 'R'
        if pos in env.snake:
            return 'S'
        return '0'

    up_stream = [get_char(head[0], head[1] - i) for i in range(1, 6)]
    down_stream = [get_char(head[0], head[1] + i) for i in range(1, 3)]
    left_stream = [get_char(head[0] - i, head[1]) for i in range(1, 11)]
    right_stream = [get_char(head[0] + i, head[1]) for i in range(1, 2)]

    print(f"\n========== STEP {env.frame_iteration} ==========")

    for char in reversed(up_stream):
        print(f"        {char}")

    l_str = "".join(reversed(left_stream))
    r_str = "".join(right_stream)
    print(f"{l_str}H{r_str}")

    for char in down_stream:
        print(f"        {char}")

    print(f"\nACTION  : {action_name}")
    print(f"REWARD  : {reward:+.1f}")
    print(f"LENGTH  : {len(env.snake)}")
    print(f"SCORE   : {env.score}")
    print("==============================")


def main():
    parser = argparse.ArgumentParser(
        description="Learn2Slither Reinforcement Learning"
    )
    parser.add_argument(
        '-sessions', type=int, default=1000,
        help='Number of games to play'
    )
    parser.add_argument(
        '-save', type=str, default='models/model.pth',
        help='Path to save the model'
    )
    parser.add_argument(
        '-load', type=str,
        help='Path to load a pre-trained model'
    )
    parser.add_argument(
        '-visual', type=str, choices=['on', 'off'], default='on',
        help='Display graphics or not'
    )
    parser.add_argument(
        '-dontlearn', action='store_true',
        help='Disable the learning process'
    )
    parser.add_argument(
        '-step-by-step', action='store_true',
        help='Enable step-by-step mode'
    )
    parser.add_argument(
        'board_size', type=int, nargs='?', default=10,
        help='Size of the board'
    )

    args = parser.parse_args()

    env = SnakeEnv(size=args.board_size, mode=args.visual.upper())
    interpreter = Interpreter(env)
    agent = Agent()
    clock = pygame.time.Clock()

    if args.load:
        print(f"Loading trained model from {args.load}")
        agent.model.load(args.load)

    if args.dontlearn:
        agent.epsilon = 0
        agent.exploring = False
        print("Non-learning mode enabled.")

    record = 0

    for game_num in range(1, args.sessions + 1):
        env.reset()
        done = False

        while not done:
            if args.visual == 'on':
                env.render()
                clock.tick(10)
            if args.visual == 'on':
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

            state_old = interpreter.get_state()

            final_move = agent.get_action(state_old)
            actions_list = [
                Direction.UP, Direction.DOWN,
                Direction.LEFT, Direction.RIGHT
            ]
            action = actions_list[final_move.index(1)]

            reward, done = env.step(action)
            score = env.score
            state_new = interpreter.get_state()

            if args.visual == 'on' or args.step_by_step:
                print_radar(env, action.name, reward)

            if args.step_by_step:
                input("Press Enter for next step...")

            if not args.dontlearn:
                agent.train_short_memory(
                    state_old, final_move, reward, state_new, done
                )
                agent.remember(
                    state_old, final_move, reward, state_new, done
                )

        agent.n_games += 1
        if not args.dontlearn:
            agent.train_long_memory()

        if score > record:
            record = score
            if not args.dontlearn:
                print(
                    f"New record: {record} at game {game_num}."
                    " Saving model..."
                )
                agent.model.save(args.save)

        print(
            f'Game: {game_num}, Score: {score}, '
            f'Record: {record}, Epsilon: {agent.epsilon}'
        )
        print(
            f"Game over, max length = {env.max_length}, "
            f"max duration = {env.max_duration}"
        )

    print(f"Training finished. Max length reached = {record}")
    pygame.quit()


if __name__ == "__main__":
    main()
