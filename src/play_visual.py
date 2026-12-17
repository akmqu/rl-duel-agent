import os
import random
import sys
import time
from collections import deque

import pygame

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "experiments"))

from config import ARENA_LENGTH, REACH, MAX_STEPS
from environment import DuelEnv
from opponents import Aggressor, Defender, RandomFighter
from qlearning import QAgent
from train_q import N_EPISODES, EPS_START, EPS_END

TRAIN_OPPONENTS = [Aggressor(), Defender()]

CELL_SIZE = 55
MARGIN_X = 60
WIDTH = MARGIN_X * 2 + ARENA_LENGTH * CELL_SIZE
HEIGHT = 440
FLOOR_Y = 260
RENDER_FPS = 60
DEFAULT_STEP_FRAMES = 14
TURBO_BUDGET = 0.015
WINDOW = 300
POINT_EVERY = 100

PHASE_LABELS = {
    "idle": "",
    "startup": "ZAMACH!",
    "active": "CIOS!",
    "recovery": "odnowa...",
    "block": "BLOK",
    "block_rest": "po bloku",
    "dodge": "UNIK",
    "dodge_rest": "po uniku",
    "stun": "OGŁUSZENIE!",
    "dead": "PORAŻKA",
}

BANNERS = {
    "win": ("WYGRANA AGENTA", (110, 200, 255)),
    "loss": ("PORAŻKA AGENTA", (255, 120, 120)),
    "draw": ("REMIS", (230, 230, 150)),
}


def draw_fighter(screen, fighter, visual_pos, base_color, bold_font):
    center_x = int(MARGIN_X + visual_pos * CELL_SIZE + CELL_SIZE // 2)
    w = 38
    x = center_x - w // 2

    if fighter.phase == "dead":
        pygame.draw.rect(screen, (75, 78, 85), (x - 10, FLOOR_Y - 18, w + 20, 18))
        label = bold_font.render("PORAŻKA", True, (180, 180, 180))
        screen.blit(label, (center_x - label.get_width() // 2, FLOOR_Y - 42))
        return

    h = 75
    y = FLOOR_Y - h

    if fighter.phase in ("recovery", "block_rest", "dodge_rest", "stun"):
        color = tuple(int(c * 0.55) for c in base_color)
    else:
        color = base_color

    if fighter.phase == "active":
        hit_surface = pygame.Surface((REACH * CELL_SIZE, h), pygame.SRCALPHA)
        hit_surface.fill((255, 255, 255, 35))
        hit_x = center_x if fighter.facing == 1 else center_x - REACH * CELL_SIZE
        screen.blit(hit_surface, (hit_x, y))

    pygame.draw.rect(screen, color, (x, y, w, h))

    dir_x = (x + w - 8) if fighter.facing == 1 else (x + 2)
    pygame.draw.rect(screen, (255, 255, 255), (dir_x, y + 10, 6, 6))

    text = PHASE_LABELS.get(fighter.phase, "")
    if text:
        text_color = (255, 235, 110) if fighter.phase in ("startup", "active") else (210, 215, 225)
        label = bold_font.render(text, True, text_color)
        screen.blit(label, (center_x - label.get_width() // 2, y - 26))

    hand_y = y + 32
    if fighter.phase == "startup":
        bar_x = center_x - fighter.facing * 12 - 3
        pygame.draw.rect(screen, (255, 230, 100), (bar_x, hand_y - 38, 6, 38))
    elif fighter.phase == "active":
        sword_len = REACH * CELL_SIZE
        bar_x = center_x if fighter.facing == 1 else center_x - sword_len
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, hand_y - 4, sword_len, 8))
    elif fighter.phase == "block":
        shield_x = (x + w + 4) if fighter.facing == 1 else (x - 11)
        pygame.draw.rect(screen, (140, 220, 255), (shield_x, y + 5, 7, h - 10))
    else:
        bar_x = (x + w) if fighter.facing == 1 else (x - 16)
        pygame.draw.rect(screen, (200, 205, 215), (bar_x, hand_y - 3, 16, 6))


def draw_centered(screen, surface, y):
    screen.blit(surface, (WIDTH // 2 - surface.get_width() // 2, y))


def draw_chart(screen, font, history):
    rect = pygame.Rect(MARGIN_X, 315, ARENA_LENGTH * CELL_SIZE, 65)
    pygame.draw.rect(screen, (30, 33, 41), rect)

    for pct in (0, 50, 100):
        y = rect.bottom - int(pct / 100 * rect.height)
        pygame.draw.line(screen, (50, 55, 66), (rect.x, y), (rect.right, y), 1)
        label = font.render(f"{pct}%", True, (115, 120, 130))
        screen.blit(label, (rect.x - 38, y - 8))

    title = font.render(f"Postęp treningu (ostatnie {WINDOW} epizodów)", True, (140, 145, 155))
    screen.blit(title, (rect.x + 8, rect.y + 5))

    points = history[-WINDOW:]
    if len(points) >= 2:
        step_x = rect.width / (WINDOW - 1)
        coords = [(rect.x + i * step_x, rect.bottom - p / 100 * rect.height)
                  for i, p in enumerate(points)]
        pygame.draw.lines(screen, (110, 200, 255), False, coords, 2)

    pygame.draw.rect(screen, (60, 65, 76), rect, 1)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Duel RL - Wizualizacja")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 14)
    bold_font = pygame.font.SysFont("arial", 16, bold=True)
    score_font = pygame.font.SysFont("arial", 26, bold=True)

    agent = QAgent()
    picker = random.Random(0)
    env = DuelEnv(opponent=Aggressor())
    obs = env.reset()
    left_vis = float(env.left.position)
    right_vis = float(env.right.position)

    is_training = False
    opponent_cls = Aggressor
    episode = 0
    recent = deque(maxlen=WINDOW)
    history = []
    stats = {"win": 0, "loss": 0, "draw": 0}

    pause_frames = 0
    manual_pause = False
    frame_counter = 0
    step_frames = DEFAULT_STEP_FRAMES
    banner = None
    running = True

    def start_round():
        nonlocal obs, left_vis, right_vis, pause_frames, banner
        if is_training:
            progress = min(1.0, episode / N_EPISODES)
            agent.epsilon = EPS_START + (EPS_END - EPS_START) * progress
            agent.learning = True
            env.opponent = picker.choice(TRAIN_OPPONENTS)
        else:
            agent.epsilon = 0.0
            agent.learning = False
            env.opponent = opponent_cls()

        obs = env.reset()
        left_vis = float(env.left.position)
        right_vis = float(env.right.position)
        pause_frames = 0
        banner = None

    def play_step():
        nonlocal obs
        action = agent.act(obs)
        next_obs, reward, done, info = env.step(action)
        if is_training:
            agent.learn(obs, action, reward, next_obs, done)
        obs = next_obs
        return done, info["result"]

    def finish_round(result):
        nonlocal episode, banner, pause_frames
        stats[result] += 1
        if is_training:
            episode += 1
            recent.append(1 if result == "win" else 0)
            if episode % POINT_EVERY == 0:
                history.append(100 * sum(recent) / len(recent))
        if step_frames > 0:
            banner = BANNERS[result]
            pause_frames = 8

    start_round()

    while running:
        single_step = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_ESCAPE:
                    running = False
                elif key == pygame.K_SPACE:
                    manual_pause = not manual_pause
                elif key == pygame.K_RIGHT and manual_pause:
                    single_step = True
                elif key == pygame.K_UP:
                    if step_frames > 3:
                        step_frames -= 3
                    else:
                        step_frames = 0
                elif key == pygame.K_DOWN:
                    if step_frames == 0:
                        step_frames = 2
                        start_round()
                    else:
                        step_frames = min(45, step_frames + 3)
                elif key == pygame.K_t:
                    is_training = True
                    stats.update(win=0, loss=0, draw=0)
                    start_round()
                elif key == pygame.K_g:
                    is_training = False
                    if step_frames == 0:
                        step_frames = DEFAULT_STEP_FRAMES
                    stats.update(win=0, loss=0, draw=0)
                    start_round()
                elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    opponent_cls = {
                        pygame.K_1: Aggressor,
                        pygame.K_2: Defender,
                        pygame.K_3: RandomFighter,
                    }[key]
                    is_training = False
                    if step_frames == 0:
                        step_frames = DEFAULT_STEP_FRAMES
                    stats.update(win=0, loss=0, draw=0)
                    start_round()
                elif key == pygame.K_n:
                    agent = QAgent()
                    episode = 0
                    recent.clear()
                    history.clear()
                    stats.update(win=0, loss=0, draw=0)
                    is_training = False
                    step_frames = DEFAULT_STEP_FRAMES
                    start_round()

        if step_frames == 0 and not manual_pause:
            t0 = time.perf_counter()
            while time.perf_counter() - t0 < TURBO_BUDGET:
                start_round()
                done = False
                while not done:
                    done, result = play_step()
                finish_round(result)
        else:
            step_now = single_step
            if not manual_pause:
                frame_counter += 1
                if frame_counter >= step_frames:
                    frame_counter = 0
                    step_now = True
            if step_now:
                if pause_frames > 0:
                    pause_frames -= 1
                    if pause_frames == 0:
                        start_round()
                else:
                    done, result = play_step()
                    if done:
                        finish_round(result)

        left_vis += (env.left.position - left_vis) * 0.25
        right_vis += (env.right.position - right_vis) * 0.25

        screen.fill((24, 26, 32))

        score = score_font.render(
            f"NIEBIESKI (Agent)   {stats['win']} : {stats['loss']}   CZERWONY ({env.opponent.name})",
            True, (240, 240, 245)
        )
        draw_centered(screen, score, 16)

        mode_name = "TRENING" if is_training else "GRA"
        speed_name = "MAX (Turbo)" if step_frames == 0 else f"{RENDER_FPS / step_frames:.1f} kroków/s"
        status = font.render(
            f"TRYB: {mode_name}   |   Wygrane: {stats['win']}   Porażki: {stats['loss']}   Remisy: {stats['draw']}   |   "
            f"Epizody: {episode}   |   Tempo: {speed_name}",
            True, (185, 190, 200)
        )
        draw_centered(screen, status, 54)

        if step_frames == 0:
            draw_centered(screen, bold_font.render("MAKSYMALNA PRĘDKOŚĆ ([↓] zwolnij)", True, (255, 220, 90)), 88)
        elif manual_pause:
            draw_centered(screen, bold_font.render("PAUZA ([SPACJA] wznów, [→] krok)", True, (255, 220, 90)), 88)
        elif banner:
            text, color = banner
            draw_centered(screen, bold_font.render(text, True, color), 88)

        pygame.draw.rect(screen, (38, 42, 52), (MARGIN_X, FLOOR_Y, ARENA_LENGTH * CELL_SIZE, 16))
        for i in range(ARENA_LENGTH):
            cell_x = MARGIN_X + i * CELL_SIZE
            pygame.draw.rect(screen, (65, 70, 82), (cell_x, FLOOR_Y, CELL_SIZE, 16), 1)

        draw_fighter(screen, env.left, left_vis, (70, 130, 240), bold_font)
        draw_fighter(screen, env.right, right_vis, (220, 80, 80), bold_font)

        draw_chart(screen, font, history)

        controls = font.render(
            "[T] Trening   [G] Gra   [↑/↓] Szybciej/Wolniej   [1/2/3] Przeciwnik   [N] Reset   [SPACJA] Pauza",
            True, (140, 145, 155)
        )
        draw_centered(screen, controls, 402)

        pygame.display.flip()
        clock.tick(RENDER_FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()