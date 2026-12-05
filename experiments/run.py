"""Run an experiment in resumable batches, then combine the results.

Usage
-----
    python -m experiments.run baseline                     # Experiment 1 (2,000 runs)
    python -m experiments.run ceiling_sweep --workers 4    # Experiment 2 (13 ceilings x 2,000)
    python -m experiments.run memoryless                   # Experiment 3
    python -m experiments.run training_check               # training-effect check (3 ceilings)
    python -m experiments.run baseline --runs 200          # smaller pilot
    python -m experiments.run status baseline              # how many batches are finished
    python -m experiments.run combine baseline             # merge batches into runs.csv + summary.csv
    python -m experiments.run baseline --out /content/drive/MyDrive/price-ceiling-collusion/results   # on Colab

How resuming works (decision 11 Nov 2026)
-----------------------------------------
Runs are split into batches of ``experiment.batch_size`` (50). Each batch is written to its own
files the moment it finishes, using a temporary name that is renamed at the end, so a batch file
either exists complete or not at all. Starting the same command again skips every batch whose
file exists (on Colab the files go to Google Drive, so they survive a disconnect). A small manifest records the plan (runs, batch size, settings, seed, model settings);
if it does not match, the runner stops instead of mixing incompatible results.

Seeds (decision 17 Nov 2026): every setting has its own block of seeds, so no two settings ever
share a seed and their runs are independent. Run i of a setting uses
``base_seed + seed_block * setting_number + i`` (see ``seed_for``). The baseline is setting 0,
so its seeds are simply ``base_seed + i``.

Files written under ``<out>/<experiment>/``
-------------------------------------------
    manifest.json          the plan
    batches/*.csv          one summary row per run, per batch      (ignored by Git)
    raw/*.npz              seeds, rounds and both agents' final greedy choices (ignored by Git)
    runs.csv               all summary rows, after `combine`       (committed)
    summary.csv            one row per setting, after `combine`    (committed)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import yaml

from model import impulse, market, metrics, simulate

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "experiments" / "configs"
DEFAULT_OUT = ROOT / "results"

FIELDS = [
    "experiment", "ceiling", "ceiling_price", "memory", "beta", "run", "seed", "rounds", "converged",
    "cycle_length", "cycle", "market_price", "profit_a", "profit_b", "profit_mean",
    "delta", "delta_c", "delta_c_status", "at_ceiling", "below_ceiling",
    "punish_tests", "punish_skipped", "punish_paid_off",
]


# --------------------------------------------------------------------------- plan
def load_experiment(name_or_path: str) -> dict:
    p = Path(name_or_path)
    if not p.suffix:
        p = CONFIG_DIR / f"{name_or_path}.yaml"
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


def settings(exp: dict, cfg: dict) -> list[tuple[int | None, int]]:
    """(ceiling index or None, memory) pairs for this experiment."""
    spec = exp.get("ceilings", [])
    levels = list(cfg["ceiling"]["levels"])
    if spec == "levels":
        ceilings: list = levels
    elif spec == "levels_and_none":
        ceilings = levels + [None]
    else:
        ceilings = [None if c in (None, "none") else int(c) for c in spec]
    return [(c, int(k)) for k in exp.get("memory", []) for c in ceilings]


def equal_practice_beta(cfg: dict, c: int | None, k: int) -> float:
    """Exploration decay giving each Q-table entry the same practice as with no ceiling.

    Exploration lasts about 1/beta rounds, spread over the agent's table entries. A ceiling
    shrinks the table, so to keep practice per entry equal, exploration must fade FASTER:
        beta_c = beta * (entries with no ceiling) / (entries under the ceiling).
    """
    m = cfg["price_grid"]["m"]
    return cfg["agents"]["beta"] * market.q_entries(None, m, k) / market.q_entries(c, m, k)


def beta_for(exp: dict, cfg: dict, c: int | None, k: int) -> float:
    if exp.get("beta") == "equal_practice":
        return equal_practice_beta(cfg, c, k)
    return float(cfg["agents"]["beta"])


def tag(c: int | None, k: int, exp: dict | None = None) -> str:
    base = f"c{'none' if c is None else f'{c:02d}'}_k{k}"
    return base + ("_eqp" if exp and exp.get("beta") == "equal_practice" else "")


def setting_number(c: int | None, k: int, exp: dict | None = None) -> int:
    """A fixed number for each setting, used to give it its own block of seeds.

    0 = no ceiling, 1-15 = ceiling at grid point 0-14; +16 for memoryless agents;
    +32 for the training-effect check. It depends only on the setting, never on which
    experiment file lists it or in what order.
    """
    n = 0 if c is None else c + 1
    n += 16 if k == 0 else 0
    n += 32 if exp and exp.get("beta") == "equal_practice" else 0
    return n


def seed_for(cfg: dict, c: int | None, k: int, exp: dict | None, i: int) -> int:
    """Seed of run i at this setting: each setting has its own block, so none are shared."""
    e = cfg["experiment"]
    if not 0 <= i < e["seed_block"]:
        raise ValueError(f"run number {i} does not fit in a seed block of {e['seed_block']}")
    return e["base_seed"] + e["seed_block"] * setting_number(c, k, exp) + i


def batches(n_runs: int, batch_size: int) -> list[tuple[int, int, int]]:
    return [(b, s, min(s + batch_size, n_runs)) for b, s in enumerate(range(0, n_runs, batch_size))]


def _plan(exp: dict, cfg: dict, n_runs: int, batch_size: int) -> dict:
    # every setting that changes a saved number is part of the fingerprint
    model_part = {k: cfg[k] for k in ("market", "price_grid", "agents", "convergence",
                                      "ceiling", "impulse_response")}
    digest = hashlib.sha256(json.dumps(model_part, sort_keys=True).encode()).hexdigest()[:12]
    return {
        "experiment": exp["name"], "n_runs": n_runs, "batch_size": batch_size,
        "base_seed": cfg["experiment"]["base_seed"],
        "seed_block": cfg["experiment"]["seed_block"],
        "first_seeds": [seed_for(cfg, c, k, exp, 0) for c, k in settings(exp, cfg)],
        "settings": [tag(c, k, exp) for c, k in settings(exp, cfg)],
        "beta": [beta_for(exp, cfg, c, k) for c, k in settings(exp, cfg)],
        "model_settings_hash": digest,
    }


# --------------------------------------------------------------------------- one batch
_SETUP: simulate.Setup | None = None


def _init_worker(cfg: dict) -> None:
    global _SETUP
    _SETUP = simulate.Setup.from_config(cfg)


def summarise(run: simulate.RunResult, setup: simulate.Setup, experiment: str, run_index: int,
              beta: float | None = None) -> dict:
    cfg, b, g = setup.cfg, setup.bench, setup.bench.grid
    c = run.ceiling_index
    pi = run.avg_profit
    tests = impulse.impulse_response(run.greedy, run.cycle, setup.profits, c, run.memory_k,
                                     cfg["agents"]["delta"], cfg["impulse_response"]["rounds_after"])
    done = [t for t in tests if not t.skipped]
    return {
        "experiment": experiment,
        "ceiling": "none" if c is None else c,
        "ceiling_price": "" if c is None else round(float(g[c]), 6),
        "memory": run.memory_k,
        "beta": float(cfg["agents"]["beta"] if beta is None else beta),
        "run": run_index,
        "seed": run.seed,
        "rounds": run.rounds,
        "converged": int(run.converged),
        "cycle_length": run.cycle_length,
        "cycle": ";".join(f"{a1}-{a2}" for a1, a2 in run.cycle),
        "market_price": round(metrics.market_price(run.cycle_prices), 6),
        "profit_a": round(float(pi[0]), 6),
        "profit_b": round(float(pi[1]), 6),
        "profit_mean": round(float(pi.mean()), 6),
        "delta": round(run.delta, 6),
        "delta_c": "" if math.isnan(run.delta_c) else round(run.delta_c, 6),
        "delta_c_status": market.delta_c_status(cfg, c, b),
        "at_ceiling": int(metrics.is_at_ceiling(run.cycle, c)),
        "below_ceiling": "" if c is None else int(metrics.is_below(run.cycle_prices, g[c])),
        "punish_tests": len(tests),
        "punish_skipped": len(tests) - len(done),
        "punish_paid_off": "" if not done else round(float(np.mean([t.paid_off for t in done])), 6),
    }


def _atomic_write_csv(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def _atomic_write_npz(path: Path, **arrays) -> None:
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def run_batch(job: tuple) -> tuple[str, int, int, float]:
    """Run one batch and write its two files. Returns (setting tag, batch, runs, seconds)."""
    experiment, c, k, beta, name_tag, first_seed, b, start, stop, out_dir = job
    setup = _SETUP
    t0 = time.perf_counter()
    rows, greedy, seeds, rounds = [], [], [], []
    for i in range(start, stop):
        r = simulate.run_one(setup, first_seed + i, c, k, beta=beta)
        rows.append(summarise(r, setup, experiment, i, beta))
        greedy.append(r.greedy)
        seeds.append(r.seed)
        rounds.append(r.rounds)
    name = f"{name_tag}_b{b:04d}"
    out = Path(out_dir)
    _atomic_write_npz(out / "raw" / f"{name}.npz", seeds=np.array(seeds), rounds=np.array(rounds),
                      greedy=np.stack(greedy).astype(np.int8))
    _atomic_write_csv(out / "batches" / f"{name}.csv", rows)     # written last: marks the batch done
    return name_tag, b, stop - start, time.perf_counter() - t0


# --------------------------------------------------------------------------- whole experiment
def run_experiment(exp: dict, out_root: Path = DEFAULT_OUT, n_runs: int | None = None,
                   batch_size: int | None = None, workers: int | None = None,
                   cfg: dict | None = None, quiet: bool = False) -> dict:
    cfg = market.load_config() if cfg is None else cfg
    n_runs = n_runs or cfg["experiment"]["n_runs"]
    batch_size = batch_size or cfg["experiment"]["batch_size"]
    workers = workers or os.cpu_count() or 1
    out = Path(out_root) / exp["name"]
    (out / "batches").mkdir(parents=True, exist_ok=True)
    (out / "raw").mkdir(parents=True, exist_ok=True)

    plan = _plan(exp, cfg, n_runs, batch_size)
    manifest = out / "manifest.json"
    if manifest.exists():
        old = json.loads(manifest.read_text(encoding="utf-8"))
        if {k: old.get(k) for k in plan} != plan:
            raise SystemExit(f"{manifest} describes a different plan:\n  saved: {old}\n  now:   {plan}\n"
                             "Use a different --out folder, or delete the old results first.")
    else:
        manifest.write_text(json.dumps(plan, indent=1), encoding="utf-8")

    jobs, skipped = [], 0
    for c, k in settings(exp, cfg):
        t, beta, first_seed = tag(c, k, exp), beta_for(exp, cfg, c, k), seed_for(cfg, c, k, exp, 0)
        for b, s, e in batches(n_runs, batch_size):
            if (out / "batches" / f"{t}_b{b:04d}.csv").exists():
                skipped += 1
            else:
                jobs.append((exp["name"], c, k, beta, t, first_seed, b, s, e, str(out)))
    total = len(jobs) + skipped
    if not quiet:
        print(f"{exp['name']}: {total} batches planned, {skipped} already done, "
              f"{len(jobs)} to run on {workers} worker(s)")
    if not jobs:
        return {"batches_run": 0, "batches_skipped": skipped, "seconds": 0.0}

    t0 = time.perf_counter()
    done = 0

    def report(res):
        nonlocal done
        done += 1
        if not quiet:
            el = time.perf_counter() - t0
            eta = el / done * (len(jobs) - done)
            print(f"  {res[0]} batch {res[1]:>3}: {res[2]} runs in {res[3]:.1f} s   "
                  f"[{done + skipped}/{total}]  elapsed {el / 60:.1f} min, about {eta / 60:.1f} min left",
                  flush=True)

    if workers == 1:
        _init_worker(cfg)
        for j in jobs:
            report(run_batch(j))
    else:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(cfg,)) as pool:
            for fut in as_completed([pool.submit(run_batch, j) for j in jobs]):
                report(fut.result())
    return {"batches_run": len(jobs), "batches_skipped": skipped, "seconds": time.perf_counter() - t0}


def status(exp: dict, out_root: Path = DEFAULT_OUT) -> dict:
    out = Path(out_root) / exp["name"]
    manifest = out / "manifest.json"
    if not manifest.exists():
        return {"started": False}
    plan = json.loads(manifest.read_text(encoding="utf-8"))
    n_b = len(batches(plan["n_runs"], plan["batch_size"])) * len(plan["settings"])
    have = len(list((out / "batches").glob("*.csv")))
    return {"started": True, "batches_done": have, "batches_planned": n_b, "complete": have == n_b}


# --------------------------------------------------------------------------- combine
def combine(exp: dict, out_root: Path = DEFAULT_OUT, quiet: bool = False):
    import pandas as pd

    out = Path(out_root) / exp["name"]
    files = sorted((out / "batches").glob("*.csv"))
    if not files:
        raise SystemExit(f"No batches found in {out / 'batches'}")
    runs = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    runs["_order"] = pd.to_numeric(runs["ceiling"], errors="coerce").fillna(99)   # "none" last
    runs = runs.sort_values(["memory", "_order", "run"]).drop(columns="_order").reset_index(drop=True)
    runs.to_csv(out / "runs.csv", index=False)

    rows = []
    for (c, k), d in runs.groupby(["ceiling", "memory"], sort=False):
        conv = d[d["converged"] == 1]
        row = {"ceiling": c, "ceiling_price": d["ceiling_price"].iloc[0], "memory": k,
               "runs": len(d), "converged_share": round(len(conv) / len(d), 4),
               "mean_rounds": round(conv["rounds"].mean(), 0)}
        for col in ["market_price", "profit_mean", "delta", "delta_c"]:
            m, lo, hi = metrics.mean_ci95(pd.to_numeric(conv[col], errors="coerce"))
            row[f"{col}_mean"], row[f"{col}_ci_low"], row[f"{col}_ci_high"] = (
                round(m, 5), round(lo, 5), round(hi, 5))
        row["delta_c_status"] = d["delta_c_status"].iloc[0]
        # "at the ceiling" has no meaning without a ceiling, so it is left blank there (as in Table A)
        row["at_ceiling_share"] = "" if str(c) == "none" else round(conv["at_ceiling"].mean(), 4)
        below = pd.to_numeric(conv["below_ceiling"], errors="coerce")
        row["below_ceiling_share"] = "" if below.isna().all() else round(below.mean(), 4)
        row["cycling_share"] = round((conv["cycle_length"] > 1).mean(), 4)
        # share of ALL punishment tests that paid off, pooled over the setting's runs (each run's
        # own share times its number of tests that were not skipped gives its count)
        paid = pd.to_numeric(conv["punish_paid_off"], errors="coerce")
        done = conv["punish_tests"] - conv["punish_skipped"]
        ok = paid.notna() & (done > 0)
        share = metrics.pooled_share_ci95((paid[ok] * done[ok]).round(), done[ok])[0]
        row["punish_paid_off_share"] = "" if not ok.any() else round(share, 4)
        rows.append(row)
    summary = pd.DataFrame(rows)
    # Changes from the same agents' own no-ceiling level (analysis plan, section 8): memoryless and
    # memory-1 agents start from different levels, so ceilings are compared by how much they move each.
    for col in ["market_price", "profit_mean"]:
        summary[f"{col}_change"] = np.nan                  # left empty when there is no no-ceiling row
        for k, d in summary.groupby("memory"):
            none = d[d["ceiling"].astype(str) == "none"]
            if len(none):
                summary.loc[d.index, f"{col}_change"] = (d[f"{col}_mean"] - none[f"{col}_mean"].iloc[0]).round(5)
    summary.to_csv(out / "summary.csv", index=False)
    if not quiet:
        cols = ["ceiling", "memory", "runs", "converged_share", "market_price_mean", "profit_mean_mean",
                "delta_mean", "at_ceiling_share", "below_ceiling_share"]
        print(summary[cols].to_string(index=False))
        print(f"Wrote {out / 'runs.csv'} ({len(runs)} runs) and {out / 'summary.csv'}")
    return runs, summary


# --------------------------------------------------------------------------- command line
def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    command = "run"
    if argv and argv[0] in ("run", "status", "combine"):
        command = argv.pop(0)
    p = argparse.ArgumentParser(prog="python -m experiments.run", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("experiment",
                   help="baseline, ceiling_sweep, memoryless, training_check, or a path to a .yaml file")
    p.add_argument("--out", default=str(DEFAULT_OUT), help="results folder (default: results/)")
    p.add_argument("--runs", type=int, default=None, help="runs per setting (default: config, 2,000)")
    p.add_argument("--batch-size", type=int, default=None)
    p.add_argument("--workers", type=int, default=None, help="processes to use (default: all cores)")
    args = p.parse_args(argv)
    exp = load_experiment(args.experiment)

    if command == "status":
        print(json.dumps(status(exp, Path(args.out)), indent=1))
    elif command == "combine":
        combine(exp, Path(args.out))
    else:
        if not settings(exp, market.load_config()):
            print(f"{exp['name']}: nothing to run (see the comment in its config file).")
            return
        res = run_experiment(exp, Path(args.out), args.runs, args.batch_size, args.workers)
        print(f"Done: {res['batches_run']} batches in {res['seconds'] / 60:.1f} min "
              f"({res['batches_skipped']} skipped). Next: python -m experiments.run combine {exp['name']}")


if __name__ == "__main__":
    main()
