"""Profit gain Delta and ceiling-adjusted Delta_c."""
import math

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
