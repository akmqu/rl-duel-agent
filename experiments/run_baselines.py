# Play many duels: every baseline agent against every opponent.

import sys

sys.path.append("src")  

from environment import DuelEnv
from opponents import Aggressor, Defender, RandomFighter
from agents import RandomAgent, AlwaysAttackAgent, HeuristicAgent

N_DUELS = 300


def play_one(env, agent, seed):
    # Plays one duel and returns "win", "loss" or "draw".
    obs = env.reset(seed=seed)
    done = False
    while not done:
        action = agent.act(obs)
        obs, reward, done, info = env.step(action)
    return info["result"]


def evaluate(agent, opponent, n_duels):
    # Returns the percent of wins, draws and losses.
    env = DuelEnv(opponent=opponent)
    counts = {"win": 0, "draw": 0, "loss": 0}
    for i in range(n_duels):
        counts[play_one(env, agent, seed=1000 + i)] += 1
    return {k: 100 * v / n_duels for k, v in counts.items()}


if __name__ == "__main__":
    agents = [RandomAgent(), AlwaysAttackAgent(), HeuristicAgent()]
    opponents = [Aggressor(), Defender(), RandomFighter()]

    print(f"{N_DUELS} duels for each pair. Numbers: win / draw / loss in %\n")
    print(f"{'':16s}" + "".join(f"{o.name:>20s}" for o in opponents))
    for agent in agents:
        row = f"{agent.name:16s}"
        for opponent in opponents:
            r = evaluate(agent, opponent, N_DUELS)
            row += f"{r['win']:6.0f}/{r['draw']:3.0f}/{r['loss']:3.0f}     "
        print(row)