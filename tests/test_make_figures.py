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
    for name in ("fig1_learning_loop", "fig2_price_line", "fig3a_one_run_no_ceiling", "fig3b_one_run_ceiling_11", "fig4a_price",
                 "fig4b_profit", "fig5_focal_test", "fig6_where_settle",
                 "figS1_rounds", "figS2_memory_change", "figS3_cycle_shares", "figS4_punish_payoff"):
        assert name in made and (tmp_path / f"{name}.png").exists()
    for name in ("focal_test", "main_results", "checkpoint"):
        assert (results / "tables" / f"{name}.csv").exists()
    main = pd.read_csv(results / "tables" / "main_results.csv")
    assert len(main) == 6 and set(main["memory"]) == {0, 1}
    assert main["converged_share"].between(0, 1).all()


def test_figures_pass_the_layout_check(results, tmp_path):
    """No colons, no overlapping text and no text on a plotted line (analysis/figure_check.py)."""
    from analysis import style as S
    made = make_figures.main(["--results", str(results), "--out", str(tmp_path)])
    bad = {name: S.PROBLEMS[name] for name in made if S.PROBLEMS.get(name)}
    assert not bad, bad


def test_layout_check_catches_problems():
    import matplotlib.pyplot as plt
    from analysis import figure_check as C
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    ax.text(0.5, 0.5, "on the line")
    ax.text(0.1, 0.9, "first text")
    ax.text(0.12, 0.9, "second text")
    ax.set_title("A title: with a colon")
    found = " | ".join(C.problems(fig))
    plt.close(fig)
    assert "colon" in found and "overlaps" in found and "on a line" in found


def test_every_figure_is_a_single_chart(results, tmp_path):
    """No picture combines several charts: each saved figure has exactly one set of axes."""
    import matplotlib.pyplot as plt
    from analysis import style as S
    seen = {}
    real_save = S.save

    def counting_save(fig, name, folder=None):
        seen[name] = len([ax for ax in fig.axes if ax.get_visible()])
        return real_save(fig, name, folder)

    S.save = counting_save
    try:
        make_figures.main(["--results", str(results), "--out", str(tmp_path)])
    finally:
        S.save = real_save
    plt.close("all")
    assert seen and all(n == 1 for n in seen.values()), seen


def test_focal_test_covers_every_ceiling_level(results):
    """H1 is tested at every ceiling level that was run, with Holm over all of them (plan, section 3)."""
    runs, _ = L.load(results, SETUP.bench.grid)
    levels = [c for c in CFG["ceiling"]["levels"] if (c, 1) in runs]
    t = make_figures.focal_table(SETUP.bench, runs, levels)
    assert list(t["ceiling"]) == levels
    assert list(t["clean_test"]) == [c >= 11 for c in levels]


def test_h2_table(results):
    from analysis import supporting as P
    runs, _ = L.load(results, SETUP.bench.grid)
    t = P.table_h2(CFG, SETUP.bench, runs)
    ok = [c for c in (9, 11, 13) if market.delta_c_status(CFG, c, SETUP.bench) == "ok"]
    assert list(t["ceiling"]) == ok
    assert (t["difference_ci_low"] <= t["difference"]).all() and (t["difference"] <= t["difference_ci_high"]).all()
    assert (t["lower_than_no_ceiling"] == (t["difference_ci_high"] < 0)).all()


def test_training_table(results):
    """Table D compares the equal-practice runs with the same ceiling in the sweep."""
    from analysis import supporting as P
    exp = {"name": "training_check", "memory": [1], "ceilings": [11], "beta": "equal_practice"}
    R.run_experiment(exp, results, n_runs=N, batch_size=3, workers=1, cfg=CFG, quiet=True)
    R.combine(exp, results, quiet=True)
    train = L.load_experiment(results, "training_check", SETUP.bench.grid)
    runs, _ = L.load(results, SETUP.bench.grid)
    t = P.table_training(SETUP.bench, train, runs)
    assert set(t["ceiling"]) == {11} and len(t) == 4
    assert (t["beta_check"] > t["beta_sweep"]).all()          # exploration fades faster
    assert ((t["check"] - t["sweep"]).round(4) - t["difference"]).abs().max() < 1e-3
