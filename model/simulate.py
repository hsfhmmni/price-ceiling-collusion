"""One simulation run.

TODO (18-24 Nov, sped up with Numba 25 Nov-4 Dec):
- Learning loop for two agents from a random first state, using a recorded seed.
- Convergence: neither agent's best action in any state changes for 100,000
  consecutive rounds; hard cap of 1,000,000,000 rounds.
- After convergence, follow the greedy (no exploration) path and detect the
  repeating cycle of prices (length 1 if prices settle at one point).
- Return: rounds taken, converged flag, cycle prices, cycle profits, final Q-tables.
"""
