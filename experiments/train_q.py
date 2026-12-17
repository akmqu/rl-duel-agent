import csv
import os
import random
import sys

sys.path.append("src")          
sys.path.append("experiments")

from config import SEED
from environment import DuelEnv
from opponents import Aggressor, Defender, RandomFighter
from agents import HeuristicAgent
from qlearning import QAgent
from run_baselines import evaluate   

N_EPISODES = 30000          
REPORT_EVERY = 3000        
N_TEST_DUELS = 300         
EPS_START = 1.0            
EPS_END = 0.05             
TRAIN_OPPONENTS = [Aggressor(), Defender()]  
OPPONENT_PICKER_SEED = 0
TRAINING_RESULTS_FILE = "results/q_training.csv"
COMPARISON_RESULTS_FILE = "results/q_comparison.csv"


def train(agent, n_episodes):
    env = DuelEnv(seed=SEED)
    picker = random.Random(OPPONENT_PICKER_SEED)
    wins_in_block = 0
    training_rows = []

    for episode in range(n_episodes):
        
        progress = episode / n_episodes
        epsilon_change = EPS_END - EPS_START
        agent.epsilon = EPS_START + epsilon_change * progress

        env.opponent = picker.choice(TRAIN_OPPONENTS)
        obs = env.reset()
        done = False

        # Play the duel and learn after every step
        while not done:
            action = agent.act(obs)
            next_obs, reward, done, info = env.step(action)
            agent.learn(obs, action, reward, next_obs, done)
            obs = next_obs

        if info["result"] == "win":
            wins_in_block = wins_in_block + 1

        # print how it goes
        episodes_done = episode + 1
        if episodes_done % REPORT_EVERY == 0:
            win_rate = 100 * wins_in_block / REPORT_EVERY
            print("episode", str(episodes_done).rjust(6),
                  "| wins in this block:", str(round(win_rate, 1)).rjust(5), "%",
                  "| epsilon:", round(agent.epsilon, 2),
                  "| situations known:", len(agent.q))
            training_rows.append({
                "episodes": episodes_done,
                "win_percent": round(win_rate, 1),
                "epsilon": round(agent.epsilon, 4),
                "known_states": len(agent.q),
                "agent_seed": SEED,
                "environment_seed": SEED,
                "opponent_picker_seed": OPPONENT_PICKER_SEED,
            })
            wins_in_block = 0

    return training_rows


def print_comparison(players, opponents):
    # Play the test duels and print one line for every player.
    header = " " * 14
    for opponent in opponents:
        header = header + opponent.name.rjust(20)
    print(header)

    result_rows = []
    for player in players:
        line = player.name.ljust(14)
        for opponent in opponents:
            result = evaluate(player, opponent, N_TEST_DUELS)
            agent_name = "Q-learning" if isinstance(player, QAgent) else type(player).__name__
            result_rows.append({
                "agent": agent_name,
                "opponent": opponent.name,
                "win_percent": round(result["win"], 1),
                "draw_percent": round(result["draw"], 1),
                "loss_percent": round(result["loss"], 1),
            })
            win = str(round(result["win"])).rjust(6)
            draw = str(round(result["draw"])).rjust(3)
            loss = str(round(result["loss"])).rjust(3)
            line = line + win + "/" + draw + "/" + loss + "   "
        print(line)
    return result_rows


def save_rows(rows, path, fieldnames):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    agent = QAgent()
    training_rows = train(agent, N_EPISODES)
    save_rows(
        training_rows,
        TRAINING_RESULTS_FILE,
        ["episodes", "win_percent", "epsilon", "known_states",
         "agent_seed", "environment_seed", "opponent_picker_seed"],
    )
    agent.learning = False          

    opponents = [Aggressor(), Defender(), RandomFighter()]
    players = [HeuristicAgent(), agent]

    print()
    print("win / draw / loss in %  (random = never seen in training)")
    comparison_rows = print_comparison(players, opponents)
    save_rows(
        comparison_rows,
        COMPARISON_RESULTS_FILE,
        ["agent", "opponent", "win_percent", "draw_percent", "loss_percent"],
    )
    print()
    print("Training results saved to", TRAINING_RESULTS_FILE)
    print("Comparison results saved to", COMPARISON_RESULTS_FILE)