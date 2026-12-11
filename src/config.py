# All game settings live here, in one place.

# --- Arena ---
ARENA_LENGTH = 16            # number of cells in the arena
REACH = 2                    # how far the sword can hit (in cells)
MAX_STEPS = 200              # after this many steps the duel is a draw
START_DISTANCE_RANGE = (6, 9)  # fighters start this far apart (random)

# --- How long each phase lasts (in steps) ---
PHASE_DURATION = {
    "startup": 3,      # getting ready to hit
    "active": 2,       # the hit itself
    "recovery": 5,     # can't defend after a hit
    "block": 3,        # blocking
    "block_rest": 2,   # short pause after a block
    "dodge": 2,        # dodging (can't be hit)
    "dodge_rest": 3,   # short pause after a dodge
    "stun": 4,         # stunned after a blocked hit
}

# --- Rewards ---
REWARD_WIN = 1.0
REWARD_LOSS = -1.0
REWARD_STEP = -0.001

# --- Actions the agent can choose ---
ACTIONS = ["stay", "forward", "back", "attack", "block", "dodge"]

# --- Randomness ---
SEED = 42                    # same seed = same results every run