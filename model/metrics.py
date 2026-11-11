"""Measures of collusion.

TODO (Stage 3 onwards):
- profit_gain(pi_bar, pi_N, pi_M): Delta = (pi_bar - pi_N) / (pi_M - pi_N)
- profit_gain_ceiling(pi_bar, pi_N, pi_M_c): Delta_c = (pi_bar - pi_N) / (pi_M(c) - pi_N)
  Returns "not applicable" when pi_M(c) <= pi_N and flags values just above p_N as unreliable.
- pi_bar is averaged over the repeating cycle when prices cycle.
- 95% confidence intervals across runs.
"""
