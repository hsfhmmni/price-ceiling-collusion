"""Ceiling by removal: the grid never changes and no price is ever clipped onto the ceiling."""
import numpy as np
import pytest

from model import ceiling, market

CFG = market.load_config()
GRID = market.benchmarks(CFG).grid


def test_removal_keeps_the_grid_unchanged():
    before = GRID.copy()
    for c in range(15):
        ceiling.allowed_prices(GRID, c)
    assert np.array_equal(GRID, before)


@pytest.mark.parametrize("c", range(15))
def test_allowed_prices_are_exactly_those_at_or_below_the_ceiling(c):
    allowed = ceiling.allowed_prices(GRID, c)
    assert np.array_equal(allowed, GRID[GRID <= GRID[c]])
    assert ceiling.n_allowed(c, 15) == len(allowed) == c + 1


def test_no_clipping_each_price_appears_once():
    allowed = ceiling.allowed_prices(GRID, 7)
    assert len(np.unique(allowed)) == len(allowed)
    assert (allowed == GRID[7]).sum() == 1


def test_no_ceiling_allows_everything():
    assert ceiling.n_allowed(None, 15) == 15
    assert ceiling.allowed_mask(GRID, None).all()


def test_invalid_ceiling_rejected():
    with pytest.raises(ValueError):
        ceiling.n_allowed(15, 15)


def test_ceiling_levels_from_config():
    levels = ceiling.ceiling_levels(CFG)
    assert levels == list(range(1, 14)) + [None]
