
import random

from config import ACTIONS, SEED


class QAgent:
    name = "Q-learning"

    def __init__(self, alpha=0.1, gamma=0.95, epsilon=1.0, seed=SEED):
        self.alpha = alpha        # how fast new experience overwrites old knowledge
        self.gamma = gamma        # how much the future matters (0 to 1)
        self.epsilon = epsilon    # chance of trying a random action
        self.learning = True      # False = just play, no exploring
        self.q = {}               # the table: situation -> value of every action
        self.rng = random.Random(seed)

    def values(self, state):
        # Get the list of action values for one situation
        # A new situation starts with zeros
        if state not in self.q:
            self.q[state] = [0.0] * len(ACTIONS)
        return self.q[state]

    def act(self, obs):
        # Step 1: while learning, sometimes try a random action (explore)
        if self.learning:
            chance = self.rng.random()
            if chance < self.epsilon:
                return self.rng.randrange(len(ACTIONS))

        # Step 2: otherwise take the best known action
        values = self.values(obs)
        best_value = max(values)

        # Step 3: if several actions are equally good, pick one of them
        best_actions = []
        for action in range(len(ACTIONS)):
            if values[action] == best_value:
                best_actions.append(action)
        return self.rng.choice(best_actions)

    def learn(self, state, action, reward, next_state, done):
        values = self.values(state)
        old_value = values[action]

        if done:
            target = reward
        else:
            next_values = self.values(next_state)
            best_next = max(next_values)
            target = reward + self.gamma * best_next

        error = target - old_value
        values[action] = old_value + self.alpha * error