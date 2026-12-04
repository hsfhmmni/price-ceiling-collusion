"""Draw SAMPLE versions of Figures 2-7 from a small local pilot, to check the style.

    python -m analysis.make_samples            # runs the pilot once (~1 minute), then draws
    python -m analysis.make_samples --redraw   # redraw from the saved pilot, no new runs

The pilot is deliberately small (40 runs per ceiling, 100 without a ceiling) so it stays
within the one-minute local limit. Every figure is stamped SAMPLE: these are not results.
Output: figures/samples/*.png and *.pdf
"""
from __future__ import annotations

import argparse
import pickle
import time
from pathlib import Path

from analysis import figures as F
from analysis import style as S
from model import simulate

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "results" / "samples" / "sample_runs.pkl"      # ignored by Git
OUT = ROOT / "figures" / "samples"
CEILINGS = list(range(4, 14))
MEMORYLESS = [None, 5, 9, 11, 13]
N_BASE, N_CEIL, N_K0 = 100, 40, 20
RECORD_EVERY = 1000
FIG3_CEILING = 11


def generate(setup) -> dict:
    base = setup.cfg["experiment"]["base_seed"]
    runs = {}
    t0 = time.perf_counter()
    runs[(None, 1)] = [simulate.run_one(setup, base + i) for i in range(N_BASE)]
    for c in CEILINGS:
        runs[(c, 1)] = [simulate.run_one(setup, base + i, c) for i in range(N_CEIL)]
    for c in MEMORYLESS:
        runs[(c, 0)] = [simulate.run_one(setup, base + i, c, memory_k=0) for i in range(N_K0)]
    paths = {
        "none": simulate.run_one(setup, base, None, record_every=RECORD_EVERY),
        "ceil": simulate.run_one(setup, base, FIG3_CEILING, record_every=RECORD_EVERY),
    }
    print(f"Pilot sample: {sum(len(v) for v in runs.values())} runs in {time.perf_counter() - t0:.0f} s")
    return {"runs": runs, "paths": paths}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--redraw", action="store_true")
    args = ap.parse_args()

    setup = simulate.Setup.from_config()
    if args.redraw and CACHE.exists():
        data = pickle.loads(CACHE.read_bytes())
    else:
        data = generate(setup)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_bytes(pickle.dumps(data))

    runs, paths = data["runs"], data["paths"]
    cfg, b = setup.cfg, setup.bench
    seeds = f"seeds {cfg['experiment']['base_seed']}+i"
    src = (f"For style only, not results. A small local pilot of {N_BASE} runs without a ceiling, "
           f"{N_CEIL} per ceiling, {N_K0} memoryless, {seeds}.")
    S.use()

    S.save(F.fig_price_line(
        cfg, b, runs[(None, 1)],
        "Most ceilings bind almost every run; only the top three do not",
        "Each lollipop shows the share of no-ceiling runs whose settled prices lie above that ceiling",
        src, sample=True), "fig2_price_line", OUT)

    for key, fig in F.fig_one_run(
            b, paths["none"], paths["ceil"], FIG3_CEILING, cfg["agents"]["beta"], RECORD_EVERY,
            "Prices start random, then settle well above the competitive price",
            f"Prices are averaged over {RECORD_EVERY * 20:,}-round windows",
            src, sample=True):
        S.save(fig, F.chart_name(3, key, "one_run", None if key == "a" else FIG3_CEILING), OUT)

    for key, fig in F.fig_main_result(
            cfg, b, runs, CEILINGS + [None], "",
            "Averages over all runs at each ceiling, with 95% intervals", src, sample=True):
        S.save(fig, f"fig4{key}_{'price' if key == 'a' else 'profit'}", OUT)

    fig5, rows, adj = F.fig_focal_test(
        b, runs, CEILINGS, "In this sample, ceilings pushed more runs below them, not fewer",
        "Each arrow runs from without the ceiling to with it. An arrow pointing left means prices "
        "were pulled up to the ceiling (a focal point)",
        src, sample=True)
    S.save(fig5, "fig5_focal_test", OUT)
    for (c, s0, s1, _), p in zip(rows, adj):
        print(f"  fig5 ceiling {c}: below without {s0:.0%}, with {s1:.0%}, Holm p {p:.3f}")

    S.save(F.fig_where_settle(
        b, runs, [None, 9, 11, 13], "Under a ceiling, runs spread out below it instead of bunching at it",
        "Each dot stands for 2.5% of runs (40 dots per row), placed at the price where they settled. "
        "Red dots settled at the ceiling",
        src, sample=True), "fig6_where_settle", OUT)

    close = [None, 9, 11, 13]
    charts = F.fig_punishment(
        b, runs, setup.profits, close, cfg["agents"]["delta"],
        "A forced price cut is punished, then prices climb back",
        "Change in each firm's price after Firm A is forced to cut once", src, sample=True)
    for (key, fig), c in zip(charts, close):
        S.save(fig, F.chart_name(7, key, "punishment", c), OUT)
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()
