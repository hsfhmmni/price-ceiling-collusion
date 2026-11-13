"""Q-learning agent and one simulation run. Each run takes well under a second."""
import numpy as np
import pytest

from model import agent, simulate

SETUP = simulate.Setup.from_config()
DELTA = SETUP.cfg["agents"]["delta"]


@pytest.fixture(scope="module")
def baseline_run():
    return simulate.run_one(SETUP, seed=1)


def test_same_seed_gives_identical_run(baseline_run):
    """Numba is seeded inside the compiled code, so results repeat exactly."""
    again = simulate.run_one(SETUP, seed=1)
    assert again.rounds == baseline_run.rounds
    assert np.array_equal(again.greedy, baseline_run.greedy)
    assert np.array_equal(again.cycle, baseline_run.cycle)


def test_recording_the_path_does_not_change_the_run(baseline_run):
    rec = simulate.run_one(SETUP, seed=1, record_every=1000)
    assert rec.rounds == baseline_run.rounds
    assert np.array_equal(rec.greedy, baseline_run.greedy)
    assert rec.path.shape == (baseline_run.rounds // 1000, 2)
    g = SETUP.bench.grid
    assert g[0] <= rec.path.min() and rec.path.max() <= g[-1]


def test_different_seeds_differ(baseline_run):
    other = simulate.run_one(SETUP, seed=2)
    assert other.rounds != baseline_run.rounds


def test_run_converges_and_keeps_everything(baseline_run):
    r = baseline_run
    assert r.converged
    assert r.rounds < SETUP.cfg["convergence"]["max_rounds"]
    assert r.greedy.shape == (2, 225)
    assert 1 <= r.cycle_length <= 225
    assert r.cycle_prices.shape == r.cycle.shape


def test_greedy_play_from_cycle_stays_in_cycle(baseline_run):
    """The cycle really repeats: following saved greedy prices returns to its start."""
    r = baseline_run
    a1, a2 = r.cycle[0]
    for _ in range(r.cycle_length):
        s = a1 * SETUP.m + a2
        a1, a2 = r.greedy[0, s], r.greedy[1, s]
    assert (a1, a2) == tuple(r.cycle[0])


@pytest.mark.parametrize("c", [3, 8])
def test_ceiling_is_respected(c):
    r = simulate.run_one(SETUP, seed=3, ceiling_index=c)
    assert r.converged
    assert r.cycle.max() <= c
    s_visited = r.cycle[:, 0] * SETUP.m + r.cycle[:, 1]
    assert r.greedy[:, s_visited].max() <= c


def test_memoryless_cycle_has_length_one():
    r = simulate.run_one(SETUP, seed=4, memory_k=0)
    assert r.converged
    assert r.greedy.shape == (2, 1)
    assert r.cycle_length == 1


def test_initial_q_averages_over_allowed_rival_prices():
    q = agent.initial_q(SETUP.profits, 5, 1, DELTA)
    expected = SETUP.profits[2, :5, 0].mean() / (1 - DELTA)
    assert q[0, 0, 2] == pytest.approx(expected)
    assert q[0, 0, 7] == 0      # removed prices are never given a value


def test_find_cycle_detects_two_step_cycle():
    m = 3
    greedy = np.zeros((2, 9), dtype=np.int64)
    # state (0,0) -> play (1,1); state (1,1) -> play (2,2); state (2,2) -> play (1,1)
    greedy[:, 0] = 1
    greedy[:, 4] = 2
    greedy[:, 8] = 1
    cyc = simulate.find_cycle(greedy, 0, m, 1)
    assert cyc.tolist() == [[1, 1], [2, 2]] or cyc.tolist() == [[2, 2], [1, 1]]
