"""Profit gains, outcome definitions and the statistics for the main test."""
import math

import numpy as np
import pytest

from model import metrics


def test_profit_gain_endpoints():
    assert metrics.profit_gain(0.2, 0.2, 0.3) == 0
    assert metrics.profit_gain(0.3, 0.2, 0.3) == pytest.approx(1)
    assert metrics.profit_gain(0.25, 0.2, 0.3) == pytest.approx(0.5)


def test_ceiling_gain_not_applicable_when_no_room_above_competition():
    assert math.isnan(metrics.profit_gain_ceiling(0.21, 0.2229, 0.2202))


def test_ceiling_gain_uses_ceiling_benchmark():
    assert metrics.profit_gain_ceiling(0.28, 0.2, 0.28) == pytest.approx(1)


def test_mean_ci95_ignores_nan_and_brackets_mean():
    mean, lo, hi = metrics.mean_ci95([0.8, 0.9, math.nan, 0.85])
    assert mean == pytest.approx(0.85)
    assert lo < mean < hi


# ---------------------------------------------------------------- outcome definitions (S3)
def test_market_price_averages_both_firms_over_the_cycle():
    assert metrics.market_price(np.array([[1.6, 1.8], [1.7, 1.9]])) == pytest.approx(1.75)


def test_below_is_strict():
    cyc = np.array([[1.8, 1.8]])
    assert not metrics.is_below(cyc, 1.8)
    assert metrics.is_below(cyc, 1.81)


def test_at_ceiling_needs_both_firms_every_step():
    assert metrics.is_at_ceiling(np.array([[9, 9], [9, 9]]), 9)
    assert not metrics.is_at_ceiling(np.array([[9, 9], [9, 8]]), 9)
    assert not metrics.is_at_ceiling(np.array([[9, 9]]), None)


def test_binding_share():
    cycles = [np.array([[10, 10]]), np.array([[8, 9]]), np.array([[7, 11], [9, 9]])]
    assert metrics.binding_share(cycles, 9) == pytest.approx(2 / 3)
    assert metrics.binding_share(cycles, 13) == 0


# ---------------------------------------------------------------- statistics (S1, S7)
def test_two_proportion_test_direction():
    z, p = metrics.two_proportion_test(30, 100, 60, 100, "less")
    assert z < 0 and p < 0.001
    _, p_other = metrics.two_proportion_test(60, 100, 30, 100, "less")
    assert p_other > 0.99


def test_two_proportion_test_known_value():
    # 40/100 vs 50/100: pooled 0.45, se = sqrt(.45*.55*.02) = 0.07036, z = -1.421
    z, p = metrics.two_proportion_test(40, 100, 50, 100, "two-sided")
    assert z == pytest.approx(-1.4213, abs=1e-3)
    assert p == pytest.approx(0.1552, abs=1e-3)


def test_two_proportion_test_degenerate():
    assert metrics.two_proportion_test(0, 50, 0, 50) == (0.0, 1.0)


def test_holm_adjustment():
    adj = metrics.holm([0.01, 0.04, 0.03, 0.20])
    # sorted 0.01, 0.03, 0.04, 0.20 -> x4, x3, x2, x1 with running max
    assert adj.tolist() == pytest.approx([0.04, 0.09, 0.09, 0.20])


def test_detectable_difference_matches_review():
    """Analysis plan, section 3 (13 tests, shares near 50%): about 5.5 points with 2,000 runs,
    about 8 with 1,000, about 15 with 200."""
    assert metrics.detectable_difference(0.5, 2000, n_tests=13) == pytest.approx(0.055, abs=0.003)
    assert metrics.detectable_difference(0.5, 1000, n_tests=13) == pytest.approx(0.078, abs=0.003)
    assert metrics.detectable_difference(0.5, 200, n_tests=13) == pytest.approx(0.15, abs=0.03)


def test_pooled_share_counts_every_test():
    """The pooled share is total successes / total tests, not the average of per-run shares."""
    share, lo, hi = metrics.pooled_share_ci95([1, 0, 3], [1, 1, 4])
    assert share == pytest.approx(4 / 6)
    assert lo < share < hi
    assert metrics.pooled_share_ci95([0], [0])[0] != metrics.pooled_share_ci95([0], [0])[0]   # nan


def test_one_paid_off_measure_everywhere():
    """Table A, Figure S4 and summary.csv all use the pooled share (no second definition)."""
    import pandas as pd
    from pathlib import Path
    from analysis import load_results as L, supporting as P
    from model import simulate
    root = Path(__file__).resolve().parents[1] / "results"
    if not (root / "baseline" / "summary.csv").exists():
        pytest.skip("no saved results")
    grid = simulate.Setup.from_config().bench.grid
    runs = L.load_experiment(root, "baseline", grid)
    summary = pd.read_csv(root / "baseline" / "summary.csv")
    assert P.paid_off(runs[(None, 1)])[0] == pytest.approx(summary["punish_paid_off_share"].iloc[0], abs=1e-4)
