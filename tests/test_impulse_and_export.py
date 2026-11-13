"""Punishment test (S6) and the website data export (S10)."""
import json

import numpy as np
import pytest

from model import export_web, impulse, simulate

SETUP = simulate.Setup.from_config()
DELTA = SETUP.cfg["agents"]["delta"]


@pytest.fixture(scope="module")
def run():
    return simulate.run_one(SETUP, seed=1)


def test_one_test_per_cycle_point(run):
    res = impulse.impulse_response(run.greedy, run.cycle, SETUP.profits, None, 1, DELTA)
    assert len(res) == run.cycle_length
    for r in res:
        assert r.with_cheat.shape == (16, 2)
        assert np.array_equal(r.without_cheat[0], run.cycle[r.start_step])


def test_without_cheat_stays_on_the_cycle(run):
    res = impulse.impulse_response(run.greedy, run.cycle, SETUP.profits, None, 1, DELTA)
    L = run.cycle_length
    for r in res:
        for t in range(16):
            assert tuple(r.without_cheat[t]) == tuple(run.cycle[(r.start_step + t) % L])


def test_cheat_is_static_best_response(run):
    res = impulse.impulse_response(run.greedy, run.cycle, SETUP.profits, None, 1, DELTA)
    for r in res:
        if r.skipped:
            continue
        rival = r.with_cheat[0, 1]
        assert r.with_cheat[0, 0] == int(np.argmax(SETUP.profits[:, rival, 0]))
        assert r.with_cheat[0, 0] < r.without_cheat[0, 0]       # a price cut


def test_cheat_respects_the_ceiling():
    r = simulate.run_one(SETUP, seed=3, ceiling_index=8)
    res = impulse.impulse_response(r.greedy, r.cycle, SETUP.profits, 8, 1, DELTA)
    assert all(x.with_cheat.max() <= 8 for x in res)


def test_skipped_when_cheat_equals_current_price():
    """Both firms at grid point 2 is a one-shot equilibrium: there is no profitable cut."""
    greedy = np.full((2, 225), 2, dtype=np.int64)
    res = impulse.impulse_response(greedy, np.array([[2, 2]]), SETUP.profits, 2, 1, DELTA)
    assert res[0].skipped and res[0].payoff_change == 0


def test_web_export_is_up_to_date():
    """web/data/market.json must match the Python model. If this fails: python -m model.export_web"""
    on_disk = json.loads(export_web.OUT.read_text(encoding="utf-8"))
    assert on_disk == json.loads(json.dumps(export_web.build()))


def test_web_export_contents():
    data = export_web.build()
    assert len(data["grid"]) == 15
    assert data["benchmarks"]["p_n"] == pytest.approx(1.4729, abs=1e-3)
    assert len(data["profit"]) == 15 and len(data["profit"][0]) == 15
    assert [c["delta_c"] for c in data["ceilings"][:3]] == ["not applicable", "not meaningful", "unreliable"]
