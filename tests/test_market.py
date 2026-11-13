"""Benchmarks for the market model, checked against Calvano et al. (2020).

Paper values: p_N ~ 1.47, p_M ~ 1.92, price grid ~ 1.43 to 1.97 in steps of ~0.04.
"""
import copy

import numpy as np
import pytest

from model import market

CFG = market.load_config()
B = market.benchmarks(CFG)


# ---------------------------------------------------------------- benchmark prices
def test_nash_price_matches_paper():
    assert B.p_n == pytest.approx(1.4729, abs=1e-3)
    assert round(B.p_n, 2) == 1.47


def test_monopoly_price_matches_paper():
    assert B.p_m == pytest.approx(1.9250, abs=1e-3)
    assert B.p_m > B.p_n


def test_benchmark_profits():
    assert B.pi_n == pytest.approx(0.2229, abs=1e-3)
    assert B.pi_m == pytest.approx(0.3375, abs=1e-3)
    assert B.pi_m > B.pi_n


# ---------------------------------------------------------------- price grid
def test_grid_matches_paper():
    g = B.grid
    assert len(g) == 15
    assert g[0] == pytest.approx(1.43, abs=0.005)
    assert g[-1] == pytest.approx(1.97, abs=0.005)
    steps = np.diff(g)
    assert np.allclose(steps, steps[0])          # equally spaced
    assert steps[0] == pytest.approx(0.04, abs=0.002)


def test_grid_extends_by_xi_beyond_benchmarks():
    span = B.p_m - B.p_n
    assert B.grid[0] == pytest.approx(B.p_n - 0.1 * span)
    assert B.grid[-1] == pytest.approx(B.p_m + 0.1 * span)


def test_only_points_2_to_12_lie_strictly_between_p_n_and_p_m():
    inside = [i for i, p in enumerate(B.grid) if B.p_n < p < B.p_m]
    assert inside == list(range(2, 13))


# ---------------------------------------------------------------- demand sanity
def test_shares_are_valid():
    q = market.demand([1.6, 1.8], CFG)
    assert np.all((q > 0) & (q < 1))
    assert q.sum() < 1                           # some customers buy nothing
    assert q[0] > q[1]                           # cheaper firm sells more


def test_symmetric_prices_give_equal_shares():
    q = market.demand([1.7, 1.7], CFG)
    assert q[0] == pytest.approx(q[1])


# ---------------------------------------------------------------- definitions hold
@pytest.mark.parametrize("h", [-0.05, -0.01, -0.001, 0.001, 0.01, 0.05])
def test_no_profitable_unilateral_deviation_at_nash(h):
    """Nash: one firm changing its own price alone cannot earn more."""
    base = market.profit([B.p_n, B.p_n], CFG)[0]
    deviate = market.profit([B.p_n + h, B.p_n], CFG)[0]
    assert deviate <= base + 1e-12


def test_best_response_to_nash_is_nash():
    assert market.best_response(B.p_n, CFG) == pytest.approx(B.p_n, abs=1e-6)


@pytest.mark.parametrize("h1,h2", [(0.02, 0.02), (-0.02, -0.02), (0.03, -0.03), (0.05, 0.0)])
def test_monopoly_maximises_joint_profit(h1, h2):
    best = market.profit([B.p_m, B.p_m], CFG).sum()
    other = market.profit([B.p_m + h1, B.p_m + h2], CFG).sum()
    assert other <= best + 1e-12


def test_profit_matrix_matches_profit_function():
    pm = market.profit_matrix(CFG, B.grid)
    assert pm.shape == (15, 15, 2)
    i, j = 3, 11
    assert np.allclose(pm[i, j], market.profit([B.grid[i], B.grid[j]], CFG))
    assert np.allclose(pm[i, j, 0], pm[j, i, 1])     # symmetric firms


# ---------------------------------------------------------------- ceilings
def test_ceiling_profit_rises_with_ceiling_up_to_monopoly():
    vals = [market.ceiling_profit(CFG, i, B) for i in range(1, 13)]
    assert all(a < b for a, b in zip(vals, vals[1:]))


def test_no_ceiling_profit_is_best_grid_profit():
    assert market.ceiling_profit(CFG, None, B) <= B.pi_m
    assert market.ceiling_profit(CFG, None, B) == pytest.approx(
        max(market.profit([p, p], CFG)[0] for p in B.grid))


def test_delta_c_status_rules():
    """docs/analysis-plan.md: 1 not applicable, 2 not meaningful, 3 unreliable, 4-13 ok."""
    status = {i: market.delta_c_status(CFG, i, B) for i in CFG["ceiling"]["levels"]}
    assert status[1] == "not applicable"
    assert status[2] == "not meaningful"
    assert status[3] == "unreliable"
    assert all(status[i] == "ok" for i in range(4, 14))
    assert market.delta_c_status(CFG, None, B) == "ok"


def test_grid_competitive_outcomes():
    """On the 15-price grid, both firms at grid point 1 or at grid point 2 are one-shot Nash."""
    assert market.grid_nash_indices(CFG, None, B) == [1, 2]
    pm = market.profit_matrix(CFG, B.grid)
    assert market.grid_best_response(pm, 9, 15) == 5      # undercutting pays one round


def test_q_table_sizes():
    m = len(B.grid)
    assert market.q_entries(None, m) == 3375
    assert market.q_entries(7, m) == 512
    assert market.q_entries(3, m) == 64
    assert market.q_entries(None, m, memory_k=0) == 15


def test_ceiling_table_has_14_settings():
    rows = market.ceiling_table(CFG)
    assert len(rows) == 14
    assert rows[-1]["index"] is None


def test_is_binding():
    assert market.is_binding(1.70, no_ceiling_price=1.80)
    assert not market.is_binding(1.85, no_ceiling_price=1.80)


# ---------------------------------------------------------------- nothing hard-coded
def test_results_follow_the_config():
    cfg = copy.deepcopy(CFG)
    cfg["market"]["mu"] = 0.5            # customers less willing to switch
    assert market.nash_price(cfg) > B.p_n
    cfg["market"]["marginal_cost"] = 1.2
    assert market.nash_price(cfg) > market.nash_price(copy.deepcopy(CFG))
