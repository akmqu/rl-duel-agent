# The duel: arena, two fighters and the rules of one step.

import random

from config import (ARENA_LENGTH, REACH, MAX_STEPS, START_DISTANCE_RANGE,
                    REWARD_WIN, REWARD_LOSS, REWARD_STEP, ACTIONS, SEED)
from fighter import Fighter


class DuelEnv:
    def __init__(self, opponent=None, seed=SEED):
        self.opponent = opponent    # object with act(env) -> action number
        self.rng = random.Random(seed)
        self.left = None            # the agent's fighter
        self.right = None           # the opponent's fighter
        self.steps = 0

    # ---------- start a new duel ----------
    def reset(self, seed=None):
        if seed is not None:
            self.rng.seed(seed)
        low, high = START_DISTANCE_RANGE
        distance = self.rng.randint(low, high)
        left_pos = self.rng.randint(0, ARENA_LENGTH - 1 - distance)
        self.left = Fighter(left_pos, +1)
        self.right = Fighter(left_pos + distance, -1)
        self.steps = 0
        return self.view_for(self.left)

    # ---------- what a fighter can see ----------
    def distance(self):
        return abs(self.right.position - self.left.position)

    def view_for(self, me):
        # (distance, my phase, my timer, enemy phase, enemy timer)
        other = self.right if me is self.left else self.left
        return (self.distance(), me.phase, me.timer, other.phase, other.timer)

    # ---------- one step of the game ----------
    def step(self, action):
        # 1. both fighters choose before anything moves
        enemy_action = self.opponent.act(self) if self.opponent else 0

        # 2. apply the actions (random order, so nobody is favoured)
        pairs = [(self.left, self.right, action),
                 (self.right, self.left, enemy_action)]
        if self.rng.random() < 0.5:
            pairs.reverse()
        for me, other, a in pairs:
            self._apply_action(me, other, a)

        # 3. check who got hit
        winner = self._resolve_hits()

        # 4. time passes
        self.left.tick()
        self.right.tick()
        self.steps += 1

        # 5. reward and end of the duel
        reward = REWARD_STEP
        result = None
        if winner == "left":
            reward += REWARD_WIN
            result = "win"
        elif winner == "right":
            reward += REWARD_LOSS
            result = "loss"
        elif self.steps >= MAX_STEPS:
            result = "draw"
        done = result is not None
        return self.view_for(self.left), reward, done, {"result": result}

    # ---------- helpers ----------
    def _apply_action(self, me, other, action):
        if not me.can_act():
            return                          # busy: the command is ignored
        name = ACTIONS[action]
        if name == "forward":
            self._move(me, other, me.facing)
        elif name == "back":
            self._move(me, other, -me.facing)
        elif name == "attack":
            me.start("startup")
        elif name == "block":
            me.start("block")
        elif name == "dodge":
            me.start("dodge")
            self._move(me, other, -me.facing)   # hop one cell back

    def _move(self, me, other, direction):
        new_pos = me.position + direction
        inside = 0 <= new_pos < ARENA_LENGTH
        if inside and new_pos != other.position:
            me.position = new_pos

    def _resolve_hits(self):
        # Returns "left", "right" or None (nobody died).
        close = self.distance() <= REACH
        left_hits = self.left.phase == "active" and not self.left.hit_done and close
        right_hits = self.right.phase == "active" and not self.right.hit_done and close

        if left_hits and right_hits:        # both hit at once: clash
            self.left.start("stun")
            self.right.start("stun")
            return None

        for attacker, target, name in ((self.left, self.right, "left"),
                                       (self.right, self.left, "right")):
            hits = left_hits if attacker is self.left else right_hits
            if not hits:
                continue
            attacker.hit_done = True
            if target.phase == "dodge":
                return None                 # target dodged: miss
            if target.phase == "block":
                attacker.start("stun")      # blocked: attacker is stunned
                return None
            target.die()
            return name
        return None

    # ---------- text picture of the game ----------
    def render_text(self):
        cells = ["."] * ARENA_LENGTH
        cells[self.left.position] = "x" if self.left.phase == "dead" else "L"
        cells[self.right.position] = "x" if self.right.phase == "dead" else "R"
        return (f"{''.join(cells)}  L:{self.left.phase}({self.left.timer})"
                f"  R:{self.right.phase}({self.right.timer})")