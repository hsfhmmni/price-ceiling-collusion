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
    assert len(runs) == 8 and sorted(runs["seed"].unique()) == [CFG["experiment"]["base_seed"] + i for i in range(4)]
    setup = simulate.Setup.from_config(CFG)
    direct = simulate.run_one(setup, CFG["experiment"]["base_seed"] + 2, 11, 1)
    row = runs[(runs["ceiling"].astype(str) == "11") & (runs["run"] == 2)].iloc[0]
    assert row["rounds"] == direct.rounds
    assert row["market_price"] == pytest.approx(float(np.mean(direct.cycle_prices)), abs=1e-6)
    raw = np.load(out / "tiny" / "raw" / "c11_k1_b0001.npz")
    assert np.array_equal(raw["greedy"][0], direct.greedy)
    assert set(summary["ceiling"].astype(str)) == {"none", "11"}
    assert (out / "tiny" / "runs.csv").exists() and (out / "tiny" / "summary.csv").exists()


def test_summary_row_fields(done):
    out, _ = done
    runs = pd.read_csv(out / "tiny" / "runs.csv")
    assert list(runs.columns) == R.FIELDS
    capped = runs[runs["ceiling"].astype(str) == "11"]
    assert set(capped["below_ceiling"].dropna().astype(int)) <= {0, 1}
    assert (capped["market_price"] <= capped["ceiling_price"] + 1e-9).all()
