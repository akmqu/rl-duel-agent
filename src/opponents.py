# Scripted opponents. They control the right fighter.
# Each one has act(env) and returns an action number (index in ACTIONS).

from config import ACTIONS, REACH

STAY, FORWARD, BACK, ATTACK, BLOCK, DODGE = range(len(ACTIONS))


class Aggressor:
    # Walks up and attacks all the time.
    name = "aggressive"

    def act(self, env):
        distance, my_phase, my_timer, en_phase, en_timer = env.view_for(env.right)
        if distance > 3:
            return FORWARD
        return ATTACK


class Defender:
    # Blocks incoming hits and punishes the enemy's mistakes.
    name = "defensive"

    def act(self, env):
        distance, my_phase, my_timer, en_phase, en_timer = env.view_for(env.right)
        if en_phase == "startup" and en_timer >= 1 and distance <= 3:
            return BLOCK                    # enemy is about to hit
        if en_phase in ("recovery", "stun") and distance <= REACH:
            return ATTACK                   # enemy cannot defend now
        if distance > 3 and env.rng.random() < 0.5:
            return FORWARD
        return STAY


class RandomFighter:
    # Close up: attacks 70% of the time, backs off 30%.
    name = "random"

    def act(self, env):
        distance, my_phase, my_timer, en_phase, en_timer = env.view_for(env.right)
        if distance > 3:
            return FORWARD
        if env.rng.random() < 0.7:
            return ATTACK
        return BACK