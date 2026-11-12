"""Measures of collusion.

* Profit gain (Calvano et al.):        Delta   = (pi_bar - pi_N) / (pi_M - pi_N)
* Ceiling-adjusted profit gain:        Delta_c = (pi_bar - pi_N) / (pi_M(c) - pi_N)

0 means competitive, 1 means the best collusive outcome (with no ceiling, or the best the
ceiling allows). pi_bar is the average per-firm profit over the repeating price cycle.
"""
from __future__ import annotations

import math

import numpy as np


def profit_gain(pi_bar: float, pi_n: float, pi_m: float) -> float:
    return (pi_bar - pi_n) / (pi_m - pi_n)


def profit_gain_ceiling(pi_bar: float, pi_n: float, pi_m_c: float) -> float:
    """Delta_c, or NaN when the ceiling leaves no room above competition (pi_M(c) <= pi_N)."""
    if pi_m_c <= pi_n:
        return math.nan
    return (pi_bar - pi_n) / (pi_m_c - pi_n)


def mean_ci95(values) -> tuple[float, float, float]:
    """Mean and a 95% confidence interval (normal approximation; fine for 100+ runs)."""
    x = np.asarray(values, dtype=float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return math.nan, math.nan, math.nan
    mean = float(x.mean())
    if len(x) < 2:
        return mean, math.nan, math.nan
    half = 1.96 * float(x.std(ddof=1)) / math.sqrt(len(x))
    return mean, mean - half, mean + half
