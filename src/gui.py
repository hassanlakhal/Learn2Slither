import pygame
import sys
import argparse
from agent import Agent
from environment import SnakeEnv, Direction
from interpreter import Interpreter

BG = (0,   0,   0)
GREEN = (0,   255, 100)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK = (20,  20,  20)
RED = (255, 60,  60)
W, H = 900, 600


def txt(surf, text, x, y, size=20, color=WHITE, bold=False, center=False):
    f = pygame.font.SysFont("monospace", size, bold=bold)
    s = f.render(str(text), True, color)
    r = (
        s.get_rect(center=(x, y)) if center
        else s.get_rect(topleft=(x, y))
    )
    surf.blit(s, r)


def btn(surf, text, x, y, w=200, h=40, color=GREEN):
    r = pygame.Rect(x - w // 2, y - h // 2, w, h)
    pygame.draw.rect(surf, DARK, r)
    pygame.draw.rect(surf, color, r, 2)
    txt(surf, text, x, y, size=18, color=color, center=True)
    return r


def lobby(surf):
    surf.fill(BG)
    txt(
        surf, "LEARN2SLITHER", W // 2, 130,
        size=40, color=GREEN, bold=True, center=True
    )
    txt(
        surf, "Reinforcement Learning", W // 2, 175,
        size=16, color=GRAY, center=True
    )
    pygame.draw.line(surf, GRAY, (150, 210), (450, 210), 1)
    r1 = btn(surf, "START", W // 2, 280)
    r2 = btn(surf, "QUIT", W // 2, 340, color=RED)
    return r1, r2


def config_screen(surf, cfg, idx):
    surf.fill(BG)
    txt(
        surf, "CONFIGURATION", W // 2, 50,
        size=28, color=GREEN, bold=True, center=True
    )
    pygame.draw.line(surf, GRAY, (50, 80), (550, 80), 1)
    arrows = []
    for i, (k, vals) in enumerate(cfg.items()):
        y = 130 + i * 60
        txt(surf, k, 80, y, size=16, color=GRAY)
        left_arrow = pygame.Rect(270, y - 14, 28, 28)
        right_arrow = pygame.Rect(370, y - 14, 28, 28)
        pygame.draw.rect(surf, DARK, left_arrow)
        pygame.draw.rect(surf, GRAY, left_arrow, 1)
        pygame.draw.rect(surf, DARK, right_arrow)
        pygame.draw.rect(surf, GRAY, right_arrow, 1)
        txt(
            surf, "<", left_arrow.centerx, left_arrow.centery,
            color=WHITE, center=True
        )
        txt(
            surf, ">", right_arrow.centerx, right_arrow.centery,
            color=WHITE, center=True
        )
        txt(
            surf, str(vals[idx[k]]), 330, y,
            size=18, color=GREEN, bold=True, center=True
        )
        arrows.append((left_arrow, right_arrow))
    back = btn(surf, "BACK",  W//2 - 120, 450, w=160, color=GRAY)
    start = btn(surf, "START", W//2 + 120, 450, w=160)
    return arrows, back, start


def results_screen(surf, scores, record):
    surf.fill(BG)
    txt(
        surf, "RESULTS", W//2, 50,
        size=32, color=GREEN, bold=True, center=True
    )
    pygame.draw.line(surf, GRAY, (50, 80), (550, 80), 1)
    total = len(scores)
    avg = int(sum(scores) / total) if total else 0
    mx = max(scores) if scores else 0
    for i, (l, v) in enumerate(
            [("GAMES", total), ("MAX", mx),
             ("AVG", avg),     ("RECORD", record)]):
        x = 80 + i * 130
        pygame.draw.rect(surf, DARK, (x, 100, 110, 70))
        pygame.draw.rect(surf, GRAY, (x, 100, 110, 70), 1)
        txt(surf, l, x + 55, 118, size=13, color=GRAY,  center=True)
        txt(surf, v, x + 55, 148, size=22, color=GREEN,
            bold=True, center=True)
    pygame.draw.rect(surf, DARK, (50, 200, 500, 180))
    pygame.draw.rect(surf, GRAY, (50, 200, 500, 180), 1)
    txt(surf, "SCORE PER GAME", 60, 208, size=13, color=GRAY)
    if len(scores) > 1:
        sample = scores[-80:]
        ms = max(sample) or 1
        pad = 20
        pts = []
        for j, s in enumerate(sample):
            px = 50 + pad + j * (500 - pad*2) // max(len(sample)-1, 1)
            py = 380 - pad - int((180 - pad*2) * s / ms)
            pts.append((px, py))
        pygame.draw.lines(surf, GREEN, False, pts, 2)
    r1 = btn(surf, "MENU",    W//2 - 110, 450, w=160, color=GRAY)
    r2 = btn(surf, "NEW RUN", W//2 + 110, 450, w=160)
    return r1, r2


def print_radar(env, action_name, reward):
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

    up = [get_char(head[0], head[1] - i) for i in range(1, 6)]
    down = [get_char(head[0], head[1] + i) for i in range(1, 3)]
    left = [get_char(head[0] - i, head[1]) for i in range(1, 11)]
    right = [get_char(head[0] + i, head[1]) for i in range(1, 2)]

    print(f"\n========== STEP {env.frame_iteration} ==========")
    for c in reversed(up):
        print(f"        {c}")
    print(f"{''.join(reversed(left))}H{''.join(right)}")
    for c in down:
        print(f"        {c}")
    print(f"\nACTION  : {action_name}")
    print(f"REWARD  : {reward:+.1f}")
    print(f"LENGTH  : {len(env.snake)}")
    print(f"SCORE   : {env.score}")
    print("==============================")


def run_training(surf, clock, cfg_vals, args):
    sessions = cfg_vals["sessions"]
    board_size = cfg_vals["board_size"]
    dontlearn = cfg_vals["dontlearn"]
    visual = args.visual
    step_mode = args.step_by_step if args else False

    surf = pygame.display.set_mode((900, 600))

    env = SnakeEnv(size=board_size, mode="OFF")
    env.screen = surf
    env.cell_size = 600 // board_size
    interpreter = Interpreter(env)
    agent = Agent()

    font_s = pygame.font.SysFont("monospace", 14)
    font_b = pygame.font.SysFont("monospace", 22, bold=True)

    def draw_sidebar(game_n, score, record, epsilon):
        pygame.draw.rect(surf, (10, 10, 15), (600, 0, 300, 600))
        pygame.draw.line(surf, GREEN, (600, 0), (600, 600), 2)
        stats = [
            ("GAME", game_n),
            ("SCORE", score),
            ("RECORD", record),
            ("EPSILON", f"{epsilon:.2f}")
        ]
        for i, (l, v) in enumerate(stats):
            y = 40 + i * 100
            s = font_s.render(l, True, GRAY)
            surf.blit(s, (620, y))
            v2 = font_b.render(str(v), True, GREEN)
            surf.blit(v2, (620, y + 25))

        pygame.draw.rect(surf, (5, 5, 10), (615, 450, 270, 120))
        if len(scores) > 1:
            ms = max(scores) or 1
            pts = []
            smp = scores[-50:]
            for j, s in enumerate(smp):
                px = 615 + j * 270 // max(len(smp)-1, 1)
                py = 570 - int(120 * s / ms)
                pts.append((px, py))
            pygame.draw.lines(surf, GREEN, False, pts, 2)

    def draw_centerbar(game_n, score, record, epsilon):

        screen_w, screen_h = surf.get_size()
        panel_w, panel_h = 350, 550

        start_x = (screen_w - panel_w) // 2
        start_y = (screen_h - panel_h) // 2

        pygame.draw.rect(
            surf, (15, 15, 25),
            (start_x, start_y, panel_w, panel_h),
            border_radius=15
        )
        pygame.draw.rect(
            surf, (30, 30, 50),
            (start_x, start_y, panel_w, panel_h),
            2, border_radius=15
        )

        stats = [
            ("GAME", game_n),
            ("SCORE", score),
            ("RECORD", record),
            ("EPSILON", f"{epsilon:.2f}")
        ]

        for i, (label, value) in enumerate(stats):
            section_y = start_y + 40 + (i * 90)

            lbl_surf = font_s.render(label, True, (150, 150, 150))
            surf.blit(
                lbl_surf,
                (start_x + (panel_w - lbl_surf.get_width()) // 2, section_y)
            )

            val_surf = font_b.render(str(value), True, (0, 255, 127))
            surf.blit(
                val_surf,
                (
                    start_x + (panel_w - val_surf.get_width()) // 2,
                    section_y + 30
                )
            )

        graph_w, graph_h = 280, 100
        graph_x = start_x + (panel_w - graph_w) // 2
        graph_y = start_y + 410

        pygame.draw.rect(surf, (5, 5, 5), (graph_x, graph_y, graph_w, graph_h))

        if 'scores' in globals() and len(scores) > 1:
            max_score = max(scores) if max(scores) > 0 else 1
            sample_scores = scores[-50:]
            points = []

            for j, score in enumerate(sample_scores):
                px = graph_x + (
                    j * graph_w // max(len(sample_scores) - 1, 1)
                )
                py = (graph_y + graph_h) - int(
                    (graph_h - 10) * score / max_score
                )
                points.append((px, py))

            pygame.draw.lines(surf, (0, 255, 127), False, points, 2)

    if args and args.load:
        print(f"Loading trained model from {args.load}")
        agent.model.load(args.load)

    if dontlearn:
        agent.epsilon = 0
        agent.exploring = False
        print("Non-learning mode enabled.")

    record = 0
    scores = []

    for game_num in range(1, sessions + 1):
        env.reset()
        done = False

        while not done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            state_old = interpreter.get_state()
            final_move = agent.get_action(state_old)
            action = [
                Direction.UP, Direction.DOWN,
                Direction.LEFT, Direction.RIGHT
            ][final_move.index(1)]
            reward, done = env.step(action)
            state_new = interpreter.get_state()

            if visual:
                env.render()
                draw_sidebar(
                    game_num, env.score, record, agent.epsilon
                )
                pygame.display.flip()
                clock.tick(10)
            else:
                draw_centerbar(
                    game_num, env.score, record, agent.epsilon
                )
                pygame.display.flip()
                clock.tick(1000)

            if step_mode:
                input("Press Enter for next step...")

            if not dontlearn:
                agent.train_short_memory(
                    state_old, final_move, reward, state_new, done)
                agent.remember(
                    state_old, final_move, reward, state_new, done)

        agent.n_games += 1
        if not dontlearn:
            agent.train_long_memory()

        score = env.score
        scores.append(score)

        if score > record:
            record = score
            if not dontlearn and args and args.save:
                print(f"New record: {record} at game {game_num}. Saving...")
                agent.model.save(args.save)

        print(f"Game: {game_num}, Score: {score}, "
              f"Record: {record}, Epsilon: {agent.epsilon}")
        print(f"Game over, max length = {env.max_length}, "
              f"max duration = {env.max_duration}")

    print(f"Training finished. Max length reached = {record}")
    return scores, record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-sessions',     type=int, default=None)
    parser.add_argument('-save',         type=str, default='models/model.pth')
    parser.add_argument('-load',         type=str, default=None)
    parser.add_argument('-visual',       type=str, choices=['on', 'off'],
                        default=None)
    parser.add_argument('-dontlearn',    action='store_true')
    parser.add_argument('-step-by-step', action='store_true',
                        dest='step_by_step')
    parser.add_argument('board_size',    type=int, nargs='?', default=None)
    args = parser.parse_args()

    if args.sessions or args.load or args.board_size:
        pygame.init()
        clock = pygame.time.Clock()
        cfg_vals = {
            "sessions":   args.sessions or 1000,
            "board_size": args.board_size or 10,
            "visual":     (args.visual == 'on') if args.visual else True,
            "dontlearn":  args.dontlearn,
        }
        scores, record = run_training(None, clock, cfg_vals, args)
        pygame.quit()
        return

    pygame.init()
    surf = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Learn2Slither")
    clock = pygame.time.Clock()

    import os
    model_files = ["None"] + [
        f for f in os.listdir("models") if f.endswith(".pth")
    ] if os.path.exists("models") else ["None"]

    cfg = {
        "Sessions": [1, 10, 100, 500, 1000, 5000],
        "Board":    [10, 15, 20],
        "Learn":    ["ON", "OFF"],
        "Load":     model_files,
        "Save":     ["model.pth", "best.pth", "custom.pth"],
    }
    idx = {k: 0 for k in cfg}
    screen = "lobby"
    scores, record = [], 0

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if e.type == pygame.MOUSEBUTTONDOWN:

                if screen == "lobby":
                    r1, r2 = lobby(surf)
                    if r1.collidepoint(e.pos):
                        screen = "config"
                    if r2.collidepoint(e.pos):
                        pygame.quit()
                        sys.exit()

                elif screen == "config":
                    arrows, back, start = config_screen(surf, cfg, idx)
                    if back.collidepoint(e.pos):
                        screen = "lobby"
                    if start.collidepoint(e.pos):
                        load_val = cfg["Load"][idx["Load"]]
                        save_val = cfg["Save"][idx["Save"]]
                        cfg_vals = {
                            "sessions": cfg["Sessions"][idx["Sessions"]],
                            "board_size": cfg["Board"][idx["Board"]],
                            "visual": True,
                            "dontlearn": (
                                cfg["Learn"][idx["Learn"]] == "OFF"
                            ),
                            "load": (
                                None if load_val == "None"
                                else f"{load_val}"
                            ),
                            "save": (
                                f"{cfg['Sessions'][idx['Sessions']]}"
                                f"{save_val}"
                            ),
                        }
                        args.dontlearn = cfg_vals["dontlearn"]
                        if not args.dontlearn:
                            args.save = cfg_vals["save"]
                            args.visual = False
                        else:
                            args.load = "./models/" + cfg_vals["load"]
                            args.visual = True
                        scores, record = run_training(
                            surf, clock, cfg_vals, args)
                        screen = "results"

                    for i, (l, r) in enumerate(arrows):
                        k = list(cfg.keys())[i]
                        if l.collidepoint(e.pos):
                            idx[k] = (idx[k] - 1) % len(cfg[k])
                        if r.collidepoint(e.pos):
                            idx[k] = (idx[k] + 1) % len(cfg[k])

                elif screen == "results":
                    r1, r2 = results_screen(surf, scores, record)
                    if r1.collidepoint(e.pos):
                        screen = "lobby"
                    if r2.collidepoint(e.pos):
                        screen = "config"

        if screen == "lobby":
            lobby(surf)
        elif screen == "config":
            config_screen(surf, cfg, idx)
        elif screen == "results":
            results_screen(surf, scores, record)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
