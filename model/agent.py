"""Q-learning agent, written for Numba (fast compiled Python loops).

TODO (18-24 Nov):
- Q-table of shape (n_states, m): n_states = m**(2k), so 225 for k = 1 and 1 for k = 0.
- Initialise Q(s, a) to the discounted payoff against a rival pricing uniformly at random.
- Choose action: explore with probability exp(-beta * t); otherwise the best allowed action,
  ties broken by choosing the lowest price.
- Update: Q(s,a) <- (1 - alpha) Q(s,a) + alpha [pi + delta * max_a' Q(s',a')],
  where the max is taken only over prices allowed under the ceiling.
"""
