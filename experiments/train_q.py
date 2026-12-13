import random
import sys

sys.path.append("src")          
sys.path.append("experiments")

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


def train(agent, n_episodes):
    env = DuelEnv()
    picker = random.Random(0)     
    wins_in_block = 0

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
            wins_in_block = 0


def print_comparison(players, opponents):
    # Play the test duels and print one line for every player.
    header = " " * 14
    for opponent in opponents:
        header = header + opponent.name.rjust(20)
    print(header)

    for player in players:
        line = player.name.ljust(14)
        for opponent in opponents:
            result = evaluate(player, opponent, N_TEST_DUELS)
            win = str(round(result["win"])).rjust(6)
            draw = str(round(result["draw"])).rjust(3)
            loss = str(round(result["loss"])).rjust(3)
            line = line + win + "/" + draw + "/" + loss + "   "
        print(line)


if __name__ == "__main__":
    agent = QAgent()
    train(agent, N_EPISODES)
    agent.learning = False          

    opponents = [Aggressor(), Defender(), RandomFighter()]
    players = [HeuristicAgent(), agent]

    print()
    print("win / draw / loss in %  (random = never seen in training)")
    print_comparison(players, opponents)