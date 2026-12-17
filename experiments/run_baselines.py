# Play many duels: every baseline agent against every opponent.

import sys
import os

sys.path.append("src")   

from environment import DuelEnv
from opponents import Aggressor, Defender, RandomFighter
from agents import RandomAgent, AlwaysAttackAgent, HeuristicAgent

N_DUELS = 300
RESULTS_FILE = "results/baselines.csv"

def play_one(env, agent, seed):
    # Play one duel from start to end
    # Returns "win", "loss" or "draw"
    obs = env.reset(seed=seed)
    done = False
    while not done:
        action = agent.act(obs)
        obs, reward, done, info = env.step(action)
    result = info["result"]
    return result


def evaluate(agent, opponent, n_duels):
    # Play many duels. Returns the percent of wins, draws and losses
    env = DuelEnv(opponent=opponent)

    wins = 0
    draws = 0
    losses = 0

    for i in range(n_duels):
        seed = 1000 + i                  # same seeds for every agent = fair
        result = play_one(env, agent, seed)
        if result == "win":
            wins = wins + 1
        elif result == "draw":
            draws = draws + 1
        else:
            losses = losses + 1

    percent_wins = 100 * wins / n_duels
    percent_draws = 100 * draws / n_duels
    percent_losses = 100 * losses / n_duels
    return {"win": percent_wins, "draw": percent_draws, "loss": percent_losses}

def save_results(rows, path):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)       

    with open(path, "w") as file:
        file.write("agent,opponent,win_percent,draw_percent,loss_percent\n")
        for row in rows:
            line = row["agent"] + "," + row["opponent"] + ","
            line = line + str(round(row["win"], 1)) + ","
            line = line + str(round(row["draw"], 1)) + ","
            line = line + str(round(row["loss"], 1))
            file.write(line + "\n")

if __name__ == "__main__":
    agents = [RandomAgent(), AlwaysAttackAgent(), HeuristicAgent()]
    opponents = [Aggressor(), Defender(), RandomFighter()]

    print(N_DUELS, "duels for each pair. Numbers: win / draw / loss in %")
    print()

    header = " " * 16
    for opponent in opponents:
        header = header + opponent.name.rjust(20)
    print(header)

    rows = []
    for agent in agents:
        line = agent.name.ljust(16)
        for opponent in opponents:
            result = evaluate(agent, opponent, N_DUELS)
            rows.append({"agent": type(agent).__name__, "opponent": opponent.name,
                         "win": result["win"], "draw": result["draw"],
                         "loss": result["loss"]})
            win = str(round(result["win"])).rjust(6)
            draw = str(round(result["draw"])).rjust(3)
            loss = str(round(result["loss"])).rjust(3)
            line = line + win + "/" + draw + "/" + loss + "     "
        print(line)

    save_results(rows, RESULTS_FILE)
    print()
    print("Results saved to", RESULTS_FILE)