# Baseline agents. They control the left fighter.
# Each one has act(obs) and returns an action number.
# obs = (distance, my phase, my timer, enemy phase, enemy timer)

import random

from config import ACTIONS, REACH, SEED

STAY, FORWARD, BACK, ATTACK, BLOCK, DODGE = range(len(ACTIONS))#6 
# 0      1      2      3       4      5

class RandomAgent:
    # Picks any action by luck.
    name = "random agent"

    def __init__(self, seed=SEED):
        self.rng = random.Random(seed)

    def act(self, obs):
        return self.rng.randrange(len(ACTIONS))


class AlwaysAttackAgent:
    # Walks up and attacks, nothing else.
    name = "always attack"

    def act(self, obs):
        distance, my_phase, my_timer, en_phase, en_timer = obs
        if distance > REACH:
            return FORWARD
        return ATTACK


class HeuristicAgent:
    # Simple human-made rules: keep distance, block, punish.
    name = "heuristic"

    def act(self, obs):
        distance, my_phase, my_timer, en_phase, en_timer = obs
        if en_phase in ("recovery", "stun") and distance <= REACH:
            return ATTACK                   # punish the enemy's mistake
        if en_phase == "startup" and distance <= 3:
            return BLOCK if en_timer >= 1 else STAY
        if distance > 3:
            return FORWARD
        if distance <= 1:
            return BACK
        return STAY                         # distance 2 or 3: wait