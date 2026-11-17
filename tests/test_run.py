"""Resumable batch runner (experiments/run.py). Uses a tiny experiment in a temporary folder."""
import json

import numpy as np
import pandas as pd
import pytest

from experiments import run as R
from model import market, simulate

CFG = market.load_config()
TINY = {"name": "tiny", "memory": [1], "ceilings": ["none", 11]}


@pytest.fixture(scope="module")
def done(tmp_path_factory):
    out = tmp_path_factory.mktemp("results")
    first = R.run_experiment(TINY, out, n_runs=4, batch_size=2, workers=1, cfg=CFG, quiet=True)
    return out, first


def test_settings_from_config():
    assert R.settings(R.load_experiment("ceiling_sweep"), CFG) == [(c, 1) for c in range(1, 14)]
    assert R.settings(R.load_experiment("memoryless"), CFG)[-1] == (None, 0)
    assert len(R.settings(R.load_experiment("memoryless"), CFG)) == 14
    assert R.settings(R.load_experiment("baseline"), CFG) == [(None, 1)]
    assert R.settings(R.load_experiment("punishment"), CFG) == []


def test_training_check_uses_equal_practice_beta():
    exp = R.load_experiment("training_check")
    assert R.settings(exp, CFG) == [(7, 1), (11, 1), (13, 1)]
    beta = CFG["agents"]["beta"]
    # entries: 3375 with no ceiling; 512 at 7; 1728 at 11; 2744 at 13
    assert R.beta_for(exp, CFG, 7, 1) == pytest.approx(beta * 3375 / 512)
    assert R.beta_for(exp, CFG, 11, 1) == pytest.approx(beta * 3375 / 1728)
    assert R.beta_for(exp, CFG, 13, 1) == pytest.approx(beta * 3375 / 2744)
    assert R.tag(7, 1, exp) == "c07_k1_eqp"
    # ordinary experiments keep the config's beta and plain tags
    sweep = R.load_experiment("ceiling_sweep")
    assert R.beta_for(sweep, CFG, 7, 1) == beta and R.tag(7, 1, sweep) == "c07_k1"


def test_faster_decay_means_shorter_runs(tmp_path):
    exp = {"name": "eqp", "memory": [1], "ceilings": [7], "beta": "equal_practice"}
    R.run_experiment(exp, tmp_path, n_runs=2, batch_size=2, workers=1, cfg=CFG, quiet=True)
    runs, _ = R.combine(exp, tmp_path, quiet=True)
    plain = R.run_experiment({"name": "plain", "memory": [1], "ceilings": [7]}, tmp_path,
                             n_runs=2, batch_size=2, workers=1, cfg=CFG, quiet=True)
    plain_runs, _ = R.combine({"name": "plain"}, tmp_path, quiet=True)
    assert (runs["beta"] > plain_runs["beta"]).all()
    assert runs["rounds"].mean() < plain_runs["rounds"].mean()


def test_every_setting_has_its_own_seeds():
    """No seed is used twice anywhere in the four experiments (decision 17 Nov 2026)."""
    n = CFG["experiment"]["n_runs"]
    firsts = []
    for name in ("baseline", "ceiling_sweep", "memoryless", "training_check"):
        exp = R.load_experiment(name)
        firsts += [R.seed_for(CFG, c, k, exp, 0) for c, k in R.settings(exp, CFG)]
    assert len(firsts) == 31 and len(set(firsts)) == 31
    firsts.sort()
    assert min(b - a for a, b in zip(firsts, firsts[1:])) >= n      # blocks never overlap
    base = CFG["experiment"]["base_seed"]
    assert R.seed_for(CFG, None, 1, R.load_experiment("baseline"), 7) == base + 7   # baseline unchanged
    with pytest.raises(ValueError):
        R.seed_for(CFG, None, 1, None, CFG["experiment"]["seed_block"])


def test_batches_cover_every_run_once():
    b = R.batches(1000, 50)
    assert len(b) == 20 and b[0] == (0, 0, 50) and b[-1] == (19, 950, 1000)
    assert R.batches(5, 2) == [(0, 0, 2), (1, 2, 4), (2, 4, 5)]


def test_files_written(done):
    out, first = done
    d = out / "tiny"
    assert first["batches_run"] == 4                       # 2 settings x 2 batches
    assert len(list((d / "batches").glob("*.csv"))) == 4
    assert len(list((d / "raw").glob("*.npz"))) == 4
    assert not list(d.rglob("*.tmp*"))                      # no half-written files left
    assert json.loads((d / "manifest.json").read_text())["n_runs"] == 4


def test_resume_skips_finished_batches(done):
    out, _ = done
    again = R.run_experiment(TINY, out, n_runs=4, batch_size=2, workers=1, cfg=CFG, quiet=True)
    assert again == {"batches_run": 0, "batches_skipped": 4, "seconds": 0.0}


def test_resume_after_a_lost_batch(done):
    out, _ = done
    (out / "tiny" / "batches" / "c11_k1_b0001.csv").unlink()     # as if the session stopped
    again = R.run_experiment(TINY, out, n_runs=4, batch_size=2, workers=1, cfg=CFG, quiet=True)
    assert again["batches_run"] == 1 and again["batches_skipped"] == 3


def test_changed_plan_is_refused(done):
    out, _ = done
    with pytest.raises(SystemExit):
        R.run_experiment(TINY, out, n_runs=6, batch_size=2, workers=1, cfg=CFG, quiet=True)


def test_results_match_a_direct_run(done):
    out, _ = done
    runs, summary = R.combine(TINY, out, quiet=True)
    base = CFG["experiment"]["base_seed"]
    assert len(runs) == 8 and runs["seed"].is_unique
    assert sorted(runs[runs["ceiling"].astype(str) == "none"]["seed"]) == [base + i for i in range(4)]
    setup = simulate.Setup.from_config(CFG)
    direct = simulate.run_one(setup, R.seed_for(CFG, 11, 1, TINY, 2), 11, 1)
    row = runs[(runs["ceiling"].astype(str) == "11") & (runs["run"] == 2)].iloc[0]
    assert row["rounds"] == direct.rounds
    assert row["market_price"] == pytest.approx(float(np.mean(direct.cycle_prices)), abs=1e-6)
    raw = np.load(out / "tiny" / "raw" / "c11_k1_b0001.npz")
    assert np.array_equal(raw["greedy"][0], direct.greedy)
    assert set(summary["ceiling"].astype(str)) == {"none", "11"}
    assert (out / "tiny" / "runs.csv").exists() and (out / "tiny" / "summary.csv").exists()


def test_summary_reports_change_from_own_no_ceiling(done):
    out, _ = done
    s = pd.read_csv(out / "tiny" / "summary.csv")
    none = s[s["ceiling"].astype(str) == "none"].iloc[0]
    capped = s[s["ceiling"].astype(str) == "11"].iloc[0]
    assert none["market_price_change"] == 0
    assert capped["market_price_change"] == pytest.approx(capped["market_price_mean"] - none["market_price_mean"], abs=1e-5)
    assert capped["profit_mean_change"] == pytest.approx(capped["profit_mean_mean"] - none["profit_mean_mean"], abs=1e-5)


def test_summary_row_fields(done):
    out, _ = done
    runs = pd.read_csv(out / "tiny" / "runs.csv")
    assert list(runs.columns) == R.FIELDS
    capped = runs[runs["ceiling"].astype(str) == "11"]
    assert set(capped["below_ceiling"].dropna().astype(int)) <= {0, 1}
    assert (capped["market_price"] <= capped["ceiling_price"] + 1e-9).all()
