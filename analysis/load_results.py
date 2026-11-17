"""Load saved experiment results so the figures can be drawn from them.

The batch runner (experiments/run.py) saves, per experiment folder:
    runs.csv      one row per run (committed to Git)
    raw/*.npz     both agents' final choices in every state (kept in Google Drive, not in Git)

``load`` turns those rows back into simple run objects with the same fields the figure code
uses (cycle, cycle_prices, avg_profit, greedy, ...). The raw files are only needed for the
punishment figure; without them ``greedy`` is None and that figure is skipped.

Only converged runs are returned, matching summary.csv (docs/analysis-plan.md, section 1).
"""
from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

EXPERIMENTS = ("baseline", "ceiling_sweep", "memoryless")


def parse_cycle(text: str) -> np.ndarray:
    """'11-11;10-12' -> array [[11, 11], [10, 12]] (grid indices of firm A and firm B)."""
    return np.array([[int(x) for x in step.split("-")] for step in str(text).split(";")], dtype=np.int64)


def parse_ceiling(value) -> int | None:
    return None if str(value) == "none" else int(float(value))


def _greedy_by_seed(folder: Path) -> dict[tuple[str, int], np.ndarray]:
    """(setting tag, seed) -> saved greedy choices, read from every raw batch file."""
    out: dict[tuple[str, int], np.ndarray] = {}
    for f in sorted((folder / "raw").glob("*.npz")):
        tag = f.stem.rsplit("_b", 1)[0]
        with np.load(f) as z:
            for seed, g in zip(z["seeds"], z["greedy"]):
                out[(tag, int(seed))] = g
    return out


def load_experiment(results_dir: str | Path, name: str, grid: np.ndarray) -> dict:
    """One experiment's converged runs as {(ceiling index or None, memory): [run, ...]}."""
    folder = Path(results_dir) / name
    df = pd.read_csv(folder / "runs.csv")
    df = df[df["converged"] == 1]
    greedy = _greedy_by_seed(folder)
    runs: dict = {}
    for row in df.itertuples(index=False):
        c, k = parse_ceiling(row.ceiling), int(row.memory)
        cycle = parse_cycle(row.cycle)
        tag = f"c{'none' if c is None else f'{c:02d}'}_k{k}"
        g = greedy.get((tag, int(row.seed)))
        if g is None:
            g = greedy.get((tag + "_eqp", int(row.seed)))     # training-effect check files
        dc = row.delta_c
        runs.setdefault((c, k), []).append(SimpleNamespace(
            seed=int(row.seed), ceiling_index=c, memory_k=k, beta=float(row.beta),
            rounds=int(row.rounds), converged=True,
            cycle=cycle, cycle_length=len(cycle), cycle_prices=grid[cycle],
            avg_profit=np.array([row.profit_a, row.profit_b], dtype=float),
            delta=float(row.delta),
            delta_c=math.nan if pd.isna(dc) else float(dc),
            greedy=g,
            punish_tests=int(row.punish_tests), punish_skipped=int(row.punish_skipped),
            punish_paid_off=math.nan if pd.isna(row.punish_paid_off) else float(row.punish_paid_off),
        ))
    return runs


def load(results_dir: str | Path, grid: np.ndarray, experiments=EXPERIMENTS) -> tuple[dict, list[str]]:
    """All listed experiments merged into one dictionary, plus the names that were found."""
    runs: dict = {}
    found = []
    for name in experiments:
        if (Path(results_dir) / name / "runs.csv").exists():
            runs.update(load_experiment(results_dir, name, grid))
            found.append(name)
    return runs, found


def converged_shares(results_dir: str | Path, experiments=EXPERIMENTS) -> dict:
    """(ceiling, memory) -> share of that setting's runs that converged."""
    out: dict = {}
    for name in experiments:
        f = Path(results_dir) / name / "runs.csv"
        if f.exists():
            df = pd.read_csv(f)
            for (c, k), d in df.groupby(["ceiling", "memory"]):
                out[(parse_ceiling(c), int(k))] = round(float(d["converged"].mean()), 4)
    return out


def has_greedy(runs: dict, keys) -> bool:
    """True if every run in the given settings has its saved choices (raw files present)."""
    return all(key in runs and all(r.greedy is not None for r in runs[key]) for key in keys)
