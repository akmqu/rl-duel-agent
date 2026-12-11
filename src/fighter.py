# A fighter: knows where it stands and what it is doing right now.

from config import PHASE_DURATION

NEXT_PHASE = {
    "startup": "active",
    "active": "recovery",
    "recovery": "idle",
    "block": "block_rest",
    "block_rest": "idle",
    "dodge": "dodge_rest",
    "dodge_rest": "idle",
    "stun": "idle",
}


class Fighter:
    def __init__(self, position, facing):
        self.position = position   # cell on the arena (0, 1, 2, ...)
        self.facing = facing       # +1 looks right, -1 looks left
        self.phase = "idle"        # what the fighter is doing now
        self.timer = 0             # steps spent in this phase so far
        self.hit_done = False      # has this attack already been checked?

    def can_act(self):
        # Only a free fighter can start something new.
        return self.phase == "idle"

    def start(self, phase):
        # Begin a new phase from zero.
        self.phase = phase
        self.timer = 0
        self.hit_done = False

    def tick(self):
        # One step of time passes.
        if self.phase in ("idle", "dead"):
            return
        self.timer += 1
        if self.timer >= PHASE_DURATION[self.phase]:
            self.start(NEXT_PHASE[self.phase])

    def die(self):
        self.phase = "dead"