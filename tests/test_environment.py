import sys

sys.path.append("src")  

from config import (ACTIONS, ARENA_LENGTH, MAX_STEPS, START_DISTANCE_RANGE,
                    REWARD_WIN, REWARD_LOSS, REWARD_STEP)
from environment import DuelEnv

STAY, FORWARD, BACK, ATTACK, BLOCK, DODGE = range(len(ACTIONS))


class FixedOpponent:
    def __init__(self, actions):
        self.actions = actions
        self.index = 0

    def act(self, env):
        if self.index < len(self.actions):
            action = self.actions[self.index]
        else:
            action = STAY
        self.index = self.index + 1
        return action


def make_env(left_position, right_position, opponent=None):
    env = DuelEnv(opponent=opponent)
    env.reset(seed=1)
    env.left.position = left_position
    env.right.position = right_position
    return env


# ---------- start of a duel ----------

def test_reset_places_fighters_correctly():
    low, high = START_DISTANCE_RANGE
    for seed in range(100):
        env = DuelEnv()
        env.reset(seed=seed)
        distance = env.right.position - env.left.position
        assert low <= distance <= high, "start distance is out of range"
        assert 0 <= env.left.position < ARENA_LENGTH, "left fighter is outside"
        assert 0 <= env.right.position < ARENA_LENGTH, "right fighter is outside"
        assert env.left.phase == "idle" and env.right.phase == "idle"


def test_reset_with_same_seed_gives_same_start():
    env = DuelEnv()
    env.reset(seed=5)
    first = (env.left.position, env.right.position)
    env.reset(seed=5)
    second = (env.left.position, env.right.position)
    assert first == second, "the same seed must give the same start"


def test_observation_has_five_values():
    env = make_env(4, 8)
    obs = env.view_for(env.left)
    assert len(obs) == 5, "observation should have 5 values"
    assert obs[0] == 4, "first value is the distance"


# ---------- moving ----------

def test_cannot_leave_arena_on_the_left():
    env = make_env(0, 5)
    env.step(BACK)
    assert env.left.position == 0, "fighter walked out of the arena"


def test_cannot_leave_arena_on_the_right():
    env = make_env(12, 15, opponent=FixedOpponent([BACK, BACK, BACK]))
    env.step(STAY)
    env.step(STAY)
    assert env.right.position == ARENA_LENGTH - 1, "fighter walked out of the arena"


def test_cannot_walk_through_the_opponent():
    env = make_env(4, 5)
    env.step(FORWARD)
    assert env.left.position == 4, "fighter walked into the opponent"


def test_busy_fighter_ignores_commands():
    env = make_env(4, 12)
    env.step(ATTACK)
    env.step(BLOCK)                     # must be ignored: the attack is not over
    assert env.left.phase == "startup", "a busy fighter must ignore new commands"


# ---------- hits ----------

def test_hit_in_reach_wins():
    env = make_env(4, 6)
    env.step(ATTACK)
    env.step(STAY)
    env.step(STAY)
    obs, reward, done, info = env.step(STAY)       # the 4th step: the hit
    assert done, "the duel should be over"
    assert info["result"] == "win", "the hit in reach should win"
    assert abs(reward - (REWARD_WIN + REWARD_STEP)) < 0.000001, "wrong reward"


def test_hit_out_of_reach_misses():
    env = make_env(4, 7)                # distance 3, the sword reaches only 2
    env.step(ATTACK)
    for i in range(12):
        obs, reward, done, info = env.step(STAY)
        assert not done, "a hit from too far must not kill"
    assert env.right.phase != "dead"


def test_blocked_hit_stuns_the_attacker():
    env = make_env(4, 6, opponent=FixedOpponent([ATTACK]))
    env.step(STAY)                      # enemy starts the attack
    env.step(BLOCK)                     # block at the right moment
    env.step(STAY)
    obs, reward, done, info = env.step(STAY)       # the enemy's hit lands on the block
    assert not done, "nobody should die"
    assert env.right.phase == "stun", "the attacker should be stunned"
    assert env.left.phase != "dead"


def test_block_too_early_does_not_save_us():
    opponent = FixedOpponent([STAY, STAY, STAY, ATTACK])
    env = make_env(4, 6, opponent=opponent)
    result = None
    reward = 0.0
    steps = 0
    while result is None and steps < 20:
        if steps == 3:
            action = BLOCK              # the block ends before the hit arrives
        else:
            action = STAY
        obs, reward, done, info = env.step(action)
        result = info["result"]
        steps = steps + 1
    assert result == "loss", "a too early block should not help"
    assert abs(reward - (REWARD_LOSS + REWARD_STEP)) < 0.000001, "wrong reward"


def test_dodge_makes_us_untouchable():
    env = make_env(0, 2, opponent=FixedOpponent([ATTACK]))   # at the edge we cannot hop back
    env.step(STAY)
    env.step(STAY)
    env.step(DODGE)                     # dodge exactly when the hit arrives
    for i in range(8):
        obs, reward, done, info = env.step(STAY)
        assert not done, "the dodge should save us"
    assert env.left.phase != "dead"


def test_two_hits_at_once_is_a_clash():
    env = make_env(4, 6, opponent=FixedOpponent([ATTACK]))
    env.step(ATTACK)
    env.step(STAY)
    env.step(STAY)
    obs, reward, done, info = env.step(STAY)       # both hit in the same step
    assert not done, "nobody should die in a clash"
    assert env.left.phase == "stun" and env.right.phase == "stun"


# ---------- end of the duel ----------

def test_draw_after_max_steps():
    env = make_env(2, 10)
    done = False
    info = {"result": None}
    while not done:
        obs, reward, done, info = env.step(STAY)
    assert env.steps == MAX_STEPS, "the draw should come after MAX_STEPS"
    assert info["result"] == "draw"


def test_quiet_step_costs_a_little():
    env = make_env(2, 10)
    obs, reward, done, info = env.step(STAY)
    assert abs(reward - REWARD_STEP) < 0.000001, "a quiet step should only cost REWARD_STEP"


# ---------- run all tests ----------

if __name__ == "__main__":
    tests = [
        test_reset_places_fighters_correctly,
        test_reset_with_same_seed_gives_same_start,
        test_observation_has_five_values,
        test_cannot_leave_arena_on_the_left,
        test_cannot_leave_arena_on_the_right,
        test_cannot_walk_through_the_opponent,
        test_busy_fighter_ignores_commands,
        test_hit_in_reach_wins,
        test_hit_out_of_reach_misses,
        test_blocked_hit_stuns_the_attacker,
        test_block_too_early_does_not_save_us,
        test_dodge_makes_us_untouchable,
        test_two_hits_at_once_is_a_clash,
        test_draw_after_max_steps,
        test_quiet_step_costs_a_little,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print("PASS", test.__name__)
            passed = passed + 1
        except AssertionError as error:
            print("FAIL", test.__name__, "-", error)
            failed = failed + 1

    print()
    print(passed, "passed,", failed, "failed")