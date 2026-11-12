"""Pilot batch: the baseline checkpoint and a run-time estimate.

Usage:
    python -m experiments.pilot                 # 100 runs, no ceiling, memory k = 1
    python -m experiments.pilot --runs 200 --ceiling 9
    python -m experiments.pilot --memory 0

Prints the checkpoint numbers (docs/decisions.md, 12 Nov 2026): average profit gain with a
95% confidence interval (pass band 0.80-0.90), share of runs that converge, average rounds to
converge, share of runs that cycle, and the time per run with a projection for the full plan.
About 0.15 seconds per run on a laptop, so 100 runs fit inside the one-minute local limit.
"""
from __future__ import annotations

import argparse
import time

import numpy as np

from model import ceiling, metrics, simulate

PASS_BAND = (0.80, 0.90)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs", type=int, default=100)
    p.add_argument("--ceiling", type=int, default=None, help="grid index of the ceiling (default: none)")
    p.add_argument("--memory", type=int, default=None, help="memory k (default: from config)")
    args = p.parse_args()

    setup = simulate.Setup.from_config()
    base_seed = setup.cfg["experiment"]["base_seed"]
    simulate.run_one(setup, seed=0)                      # compile once, not timed

    t0 = time.perf_counter()
    results = [simulate.run_one(setup, base_seed + i, args.ceiling, args.memory)
               for i in range(args.runs)]
    elapsed = time.perf_counter() - t0

    conv = [r for r in results if r.converged]
    deltas = [r.delta for r in conv]
    mean, lo, hi = metrics.mean_ci95(deltas)
    rounds = np.array([r.rounds for r in conv])
    cycles = sum(r.cycle_length > 1 for r in conv)
    prices = np.array([r.cycle_prices.mean() for r in conv])
    b = setup.bench

    label = "no ceiling" if args.ceiling is None else f"ceiling at grid point {args.ceiling} ({b.grid[args.ceiling]:.4f})"
    k = results[0].memory_k
    print(f"Pilot: {args.runs} runs, {label}, memory k = {k}")
    print(f"  Converged:            {len(conv)}/{args.runs} ({len(conv) / args.runs:.0%})")
    print(f"  Rounds to converge:   mean {rounds.mean():,.0f}, median {np.median(rounds):,.0f}")
    print(f"  Profit gain (Delta):  {mean:.3f}  (95% CI {lo:.3f} to {hi:.3f})")
    print(f"  Average price:        {prices.mean():.4f}  (p_N {b.p_n:.4f}, p_M {b.p_m:.4f})")
    print(f"  Runs that cycle:      {cycles}/{len(conv)} ({cycles / max(len(conv), 1):.0%})")

    per_run = elapsed / args.runs
    n_settings = len(ceiling.ceiling_levels(setup.cfg))
    full = per_run * n_settings * setup.cfg["experiment"]["n_runs"] * 2   # with and without memory
    print(f"  Time:                 {elapsed:.1f} s total, {per_run:.3f} s per run")
    print(f"  Projected full plan:  {full / 60:.0f} min on one core "
          f"({n_settings} settings x {setup.cfg['experiment']['n_runs']} runs x 2 memory settings)")

    if args.ceiling is None and k == 1:
        ok = PASS_BAND[0] <= mean <= PASS_BAND[1]
        print(f"  Checkpoint pass band {PASS_BAND[0]:.2f}-{PASS_BAND[1]:.2f}: {'PASS' if ok else 'NOT YET'}")


if __name__ == "__main__":
    main()
