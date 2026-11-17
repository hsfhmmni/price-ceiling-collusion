"""Results saved by the runner can be loaded back and drawn (analysis/load_results, make_figures)."""
import numpy as np
import pandas as pd
import pytest

from analysis import load_results as L
from analysis import make_figures
from experiments import run as R
from model import market, simulate

CFG = market.load_config()
SETUP = simulate.Setup.from_config(CFG)
N = 6


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    out = tmp_path_factory.mktemp("results")
    for exp in ({"name": "baseline", "memory": [1], "ceilings": ["none"]},
                {"name": "ceiling_sweep", "memory": [1], "ceilings": [9, 11, 13]},
                {"name": "memoryless", "memory": [0], "ceilings": ["none", 9]}):
        R.run_experiment(exp, out, n_runs=N, batch_size=3, workers=1, cfg=CFG, quiet=True)
        R.combine(exp, out, quiet=True)
    return out


def test_parse_helpers():
    assert L.parse_cycle("11-11;10-12").tolist() == [[11, 11], [10, 12]]
    assert L.parse_ceiling("none") is None and L.parse_ceiling("7") == 7 and L.parse_ceiling(7.0) == 7


def test_loaded_runs_match_direct_runs(results):
    runs, found = L.load(results, SETUP.bench.grid)
    assert found == ["baseline", "ceiling_sweep", "memoryless"]
    assert set(runs) == {(None, 1), (9, 1), (11, 1), (13, 1), (None, 0), (9, 0)}
    for c in (None, 11):
        seed = R.seed_for(CFG, c, 1, None, 2)
        direct = simulate.run_one(SETUP, seed, c)
        loaded = next(r for r in runs[(c, 1)] if r.seed == seed)
        assert np.array_equal(loaded.cycle, direct.cycle)
        assert np.array_equal(loaded.greedy, direct.greedy)
        assert np.allclose(loaded.cycle_prices, direct.cycle_prices)
        assert loaded.avg_profit == pytest.approx(direct.avg_profit, abs=1e-6)
        assert loaded.delta == pytest.approx(direct.delta, abs=1e-6)
    assert L.has_greedy(runs, [(None, 1), (9, 1)])


def test_focal_table(results):
    runs, _ = L.load(results, SETUP.bench.grid)
    t = make_figures.focal_table(SETUP.bench, runs, [9, 11, 13])
    assert list(t["ceiling"]) == [9, 11, 13]
    assert ((t["p_holm"] >= t["p"]) & (t["p_holm"] <= 1)).all()
    assert t["below_share_with_ceiling"].between(0, 1).all()


def test_figures_are_drawn_from_saved_results(results, tmp_path):
    made = make_figures.main(["--results", str(results), "--out", str(tmp_path)])
    for name in ("fig2_price_line", "fig3_one_run", "fig4_main_result", "fig5_focal_test", "fig6_where_settle",
                 "figS1_rounds", "figS2_memory_change", "figS3_cycle_shares", "figS4_punish_payoff"):
        assert name in made and (tmp_path / f"{name}.png").exists()
    for name in ("focal_test", "main_results", "checkpoint"):
        assert (results / "tables" / f"{name}.csv").exists()
    main = pd.read_csv(results / "tables" / "main_results.csv")
    assert len(main) == 6 and set(main["memory"]) == {0, 1}
    assert main["converged_share"].between(0, 1).all()
