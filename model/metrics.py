"""Measures of collusion, outcome definitions and the statistics for the main test.

Profit gains
------------
* Profit gain (Calvano et al.):        Delta   = (pi_bar - pi_N) / (pi_M - pi_N)
* Ceiling-adjusted profit gain:        Delta_c = (pi_bar - pi_N) / (pi_M(c) - pi_N)
0 means competitive, 1 means the best collusive outcome (with no ceiling, or the best the
ceiling allows). pi_bar is the average per-firm profit over the repeating price cycle.

Outcome definitions (docs/analysis-plan.md, fixed 13 Nov 2026)
----------------------------------------------------------------
* market price   = both firms' prices averaged over the cycle
* below X        = market price strictly below the price X
* at the ceiling = both firms charge the ceiling price in every step of the cycle

Main test (H1, focal point)
---------------------------
Under a ceiling at price X, does a SMALLER share of runs settle below X than with no
ceiling? Each ceiling is compared with the no-ceiling runs by a one-sided two-proportion
z-test, and the 13 p-values are adjusted with the Holm correction. Runs at different
ceilings are independent samples: every setting has its own block of random seeds.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm


# ---------------------------------------------------------------- profit gains
def profit_gain(pi_bar: float, pi_n: float, pi_m: float) -> float:
    return (pi_bar - pi_n) / (pi_m - pi_n)


def profit_gain_ceiling(pi_bar: float, pi_n: float, pi_m_c: float) -> float:
    """Delta_c, or NaN when the ceiling leaves no room above competition (pi_M(c) <= pi_N)."""
    if pi_m_c <= pi_n:
        return math.nan
    return (pi_bar - pi_n) / (pi_m_c - pi_n)


# ---------------------------------------------------------------- outcome definitions
def market_price(cycle_prices: np.ndarray) -> float:
    """Both firms' prices averaged over the cycle (cycle_prices has shape (L, 2))."""
    return float(np.mean(cycle_prices))


def is_below(cycle_prices: np.ndarray, price: float) -> bool:
    return market_price(cycle_prices) < price - 1e-12


def is_at_ceiling(cycle: np.ndarray, ceiling_index: int | None) -> bool:
    """Both firms at the ceiling price in every step of the cycle (cycle = grid indices)."""
    if ceiling_index is None:
        return False
    return bool(np.all(cycle == ceiling_index))


def uses_price_above(cycle: np.ndarray, ceiling_index: int) -> bool:
    """True if the run's cycle uses any price above the ceiling, i.e. a ceiling there binds."""
    return bool(np.any(cycle > ceiling_index))


def binding_share(no_ceiling_cycles, ceiling_index: int) -> float:
    """Share of NO-ceiling runs whose settled cycle uses a price above this ceiling.

    Replaces a yes/no "binding" label (review item S2): 0 = the ceiling removes nothing any
    run was using; 1 = it removes a price every run was using.
    """
    flags = [uses_price_above(c, ceiling_index) for c in no_ceiling_cycles]
    return float(np.mean(flags)) if flags else math.nan


# ---------------------------------------------------------------- statistics
def pooled_share_ci95(successes, trials) -> tuple[float, float, float]:
    """Share of all trials that succeeded, pooled over groups, with a 95% interval.

    Used for the punishment test: each run contributes several tests (one per point of its
    cycle), so the pooled share is total successes / total tests. Tests from the same run are not
    independent, so the interval treats each run as one unit (a run-clustered, ratio-estimator
    standard error). Groups with no trials are ignored.
    """
    k = np.asarray(successes, dtype=float)
    n = np.asarray(trials, dtype=float)
    keep = n > 0
    k, n = k[keep], n[keep]
    if n.sum() == 0:
        return math.nan, math.nan, math.nan
    p = float(k.sum() / n.sum())
    g = len(n)
    if g < 2:
        return p, math.nan, math.nan
    resid = k - p * n
    se = math.sqrt(g / (g - 1) * float(np.sum(resid ** 2))) / float(n.sum())
    return p, max(0.0, p - 1.96 * se), min(1.0, p + 1.96 * se)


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


def two_proportion_test(k1: int, n1: int, k2: int, n2: int,
                        alternative: str = "less") -> tuple[float, float]:
    """z-test comparing two shares, k1/n1 against k2/n2 (independent samples).

    alternative='less' tests whether share 1 is SMALLER than share 2.
    Returns (z, p-value). If both shares are 0 or both are 1, returns (0, 1).
    """
    p1, p2 = k1 / n1, k2 / n2
    pooled = (k1 + k2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    if alternative == "less":
        p = norm.cdf(z)
    elif alternative == "greater":
        p = norm.sf(z)
    elif alternative == "two-sided":
        p = 2 * norm.sf(abs(z))
    else:
        raise ValueError(alternative)
    return float(z), float(p)


def holm(p_values) -> np.ndarray:
    """Holm-adjusted p-values: controls the chance of ANY false finding across all tests."""
    p = np.asarray(p_values, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted


def detectable_difference(p0: float, n: int, alpha: float = 0.05, power: float = 0.8,
                          n_tests: int = 1) -> float:
    """Rough smallest difference in shares a one-sided test can detect with n runs per group.

    Uses the Bonferroni level alpha / n_tests as a conservative stand-in for Holm.
    """
    z_a = norm.isf(alpha / n_tests)
    z_b = norm.isf(1 - power)
    return float((z_a + z_b) * math.sqrt(2 * p0 * (1 - p0) / n))
