"""Redraw every article figure, and the focal-point test table, from saved results.

    python -m analysis.make_figures                       # reads results/, writes figures/
    python -m analysis.make_figures --results "G:/My Drive/price-ceiling-collusion/results"

What it needs
-------------
* ``<results>/baseline/runs.csv`` and ``<results>/ceiling_sweep/runs.csv`` (required);
  ``memoryless`` is added to Figure 4 when present.
* ``<results>/<experiment>/raw/*.npz`` only for Figure 7 (punishment). These stay in Google
  Drive, so point ``--results`` at the Drive folder to draw Figure 7; otherwise it is skipped.

Also written: Table A (tables/main_results.csv), Table B (tables/focal_test.csv), Table C
(tables/checkpoint.csv), Table D (tables/training_check.csv, when the training_check
experiment is present), Table E (tables/h2_delta_c.csv) and supporting figures S1-S4.

Figure 1 (the learning loop) is a diagram drawn in the same style; it needs no results.
Figure 3 reruns two seeds with the price path recorded (well under a second).

The style guide asks for each title to state the finding. The titles below state what the
full results show (4 Dec 2026); if the results change, the titles must be checked again.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")          # draw to files; no window needed

import pandas as pd  # noqa: E402

from analysis import figures as F  # noqa: E402
from analysis import load_results as L  # noqa: E402
from analysis import style as S  # noqa: E402
from analysis import supporting as P  # noqa: E402
from model import market, metrics, simulate  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORD_EVERY = 1000
FIG3_CEILING = 11
CLOSE_UP = [None, 9, 11, 13]          # settings shown in Figures 6 and 7 (analysis plan, section 10)


def focal_table(bench, runs, ceilings) -> pd.DataFrame:
    """Table B: the focal-point test (H1) at each ceiling, with Holm-adjusted p-values.

    The test runs at every ceiling level 1-13 and the Holm correction covers all of them, as
    the analysis plan (section 3) fixed before the results. ``clean_test`` marks ceilings 11-13,
    the only ones most runs are not touched by (section 4); elsewhere a change is mostly
    mechanical.
    """
    base = runs[(None, 1)]
    rows = []
    for c in ceilings:
        x = bench.grid[c]
        k0 = sum(metrics.is_below(r.cycle_prices, x) for r in base)
        rs = runs[(c, 1)]
        k1 = sum(metrics.is_below(r.cycle_prices, x) for r in rs)
        z, p = metrics.two_proportion_test(k1, len(rs), k0, len(base), "less")
        rows.append({"ceiling": c, "ceiling_price": round(float(x), 4),
                     "runs_no_ceiling": len(base), "runs_with_ceiling": len(rs),
                     "below_share_no_ceiling": round(k0 / len(base), 4),
                     "below_share_with_ceiling": round(k1 / len(rs), 4),
                     "binding_share": round(metrics.binding_share([r.cycle for r in base], c), 4),
                     "clean_test": c >= 11, "z": round(z, 3), "p": p})
    table = pd.DataFrame(rows)
    table["p_holm"] = metrics.holm(table["p"].to_numpy())
    return table


def _join(words: list[str]) -> str:
    """'a', 'a and b', 'a, b and c'."""
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def main(argv: list[str] | None = None) -> list[str]:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default=str(ROOT / "results"), help="folder holding the experiment folders")
    ap.add_argument("--out", default=str(ROOT / "figures"), help="where the figures are written")
    args = ap.parse_args(argv)
    results, out = Path(args.results), Path(args.out)

    setup = simulate.Setup.from_config()
    cfg, b = setup.cfg, setup.bench
    runs, found = L.load(results, b.grid)
    if (None, 1) not in runs:
        raise SystemExit(f"No baseline results in {results}. Run the experiments first (docs/cloud-setup.md).")

    levels = [c for c in cfg["ceiling"]["levels"] if (c, 1) in runs]
    # Figure 4 shows the ceilings where the adjusted profit gain is trustworthy (plan, section 5).
    # The focal-point test (Figure 5, Table B) covers every ceiling level, as the plan fixed.
    shown = [c for c in levels if market.delta_c_status(cfg, c, b) == "ok"]
    close = [c for c in CLOSE_UP if (c, 1) in runs]
    base_seed = cfg["experiment"]["base_seed"]
    src = (f"{len(runs[(None, 1)]):,} converged runs without a ceiling"
           + (f", {len(runs[(shown[0], 1)]):,} per ceiling" if shown else "")
           + f". Each setting has its own seeds, starting at {base_seed}. Data from the "
           + _join([n.replace("_", " ") for n in found]) + " experiments.")
    S.use()
    made = []

    def save(fig, name):
        S.save(fig, name, out)
        made.append(name)

    ag = cfg["agents"]
    save(F.fig_learning_loop(cfg, "Each program learns by trial and error, one round at a time",
                             "The loop a Q-learning pricing program repeats; each program keeps its own table "
                             "of scores", f"Q-learning as in Calvano et al. (2020), with learning rate "
                             f"{ag['alpha']}, discount factor {ag['delta']} and exploration that fades over time. "
                             "A diagram, not results."), "fig1_learning_loop")

    save(F.fig_price_line(cfg, b, runs[(None, 1)], "Only the top three ceilings leave most runs untouched",
                          "Each lollipop shows the share of no-ceiling runs whose settled prices lie above that ceiling",
                          src), "fig2_price_line")

    path_none = simulate.run_one(setup, base_seed, None, record_every=RECORD_EVERY)
    path_ceil = simulate.run_one(setup, base_seed, FIG3_CEILING, record_every=RECORD_EVERY)
    for key, fig in F.fig_one_run(b, path_none, path_ceil, FIG3_CEILING, cfg["agents"]["beta"], RECORD_EVERY,
                                  ["Without a ceiling, prices wander, then settle well above the competitive price",
                                   f"With a ceiling at {F._ceil_label(b.grid, FIG3_CEILING)}, the same run settles lower, "
                                   "well below the ceiling"],
                                  f"Prices are averaged over "
                                  f"{RECORD_EVERY * 20:,}-round windows",
                                  f"Seed {base_seed}, rerun with the price path recorded."):
        save(fig, F.chart_name(3, key, "one_run", None if key == "a" else FIG3_CEILING))

    if shown:
        for key, fig in F.fig_main_result(cfg, b, runs, shown + [None],
                                          ["Every ceiling lowers the average price, even the highest",
                                           "Every ceiling lowers profit per firm, even the highest"],
                                          "Averages over all runs at each ceiling, with 95% intervals", src):
            save(fig, f"fig4{key}_{'price' if key == 'a' else 'profit'}")
    if levels:
        fig5, _, _ = F.fig_focal_test(b, runs, levels, "No ceiling pulls prices up, and every one above 1.58 pushes them down",
                                      "Each arrow runs from without the ceiling to with it. An arrow pointing left means "
                                      "prices were pulled up to the ceiling (a focal point)", src)
        save(fig5, "fig5_focal_test")
        tables = results / "tables"
        tables.mkdir(parents=True, exist_ok=True)
        focal_table(b, runs, levels).to_csv(tables / "focal_test.csv", index=False)
        made.append("tables/focal_test.csv")

    if len(close) > 1:
        save(F.fig_where_settle(b, runs, close, "Under a ceiling, prices spread out below it instead of bunching at it",
                                "Each dot stands for 2.5% of runs (40 dots per row), placed at the price where they settled. "
                                "Red dots settled at the ceiling", src), "fig6_where_settle")
        keys = [(c, 1) for c in close]
        steady = all(any(r.cycle_length == 1 for r in runs[k]) for k in keys)
        if L.has_greedy(runs, keys) and steady:
            charts = F.fig_punishment(b, runs, setup.profits, close, cfg["agents"]["delta"],
                                      ["Without a ceiling, a forced price cut is punished at once and prices "
                                       "recover within about ten rounds"]
                                      + [f"With a ceiling at {F._ceil_label(b.grid, c)}, the cut is still punished "
                                         "at once" for c in close if c is not None],
                                      "Change in each firm's price after Firm A is forced to cut once", src)
            for (key, fig), c in zip(charts, close):
                save(fig, F.chart_name(7, key, "punishment", c))
        else:
            print("Figure 7 skipped. It needs the raw files (raw/*.npz); point --results at the Google Drive folder.")

    # ---- tables A and C, supporting figures S1-S4 (analysis plan, section 10)
    tables = results / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    P.table_main(cfg, b, runs, L.converged_shares(results)).to_csv(tables / "main_results.csv", index=False)
    P.table_checkpoint(runs).to_csv(tables / "checkpoint.csv", index=False)
    made += ["tables/main_results.csv", "tables/checkpoint.csv"]
    P.table_h2(cfg, b, runs).to_csv(tables / "h2_delta_c.csv", index=False)
    made.append("tables/h2_delta_c.csv")
    if (results / "training_check" / "runs.csv").exists():
        train = L.load_experiment(results, "training_check", b.grid)
        P.table_training(b, train, runs).to_csv(tables / "training_check.csv", index=False)
        made.append("tables/training_check.csv")
    if levels:
        save(P.fig_rounds(b, runs, "The lowest ceilings slow learning down; the others barely change it",
                          "Rounds until prices settle. Each box holds the middle half of runs, and its line marks the median", src),
             "figS1_rounds")
        save(P.fig_cycle_shares(b, runs, "The lower the ceiling, the more often prices settle at one steady level",
                                "Share of runs ending at one steady price, a two-step cycle or a longer cycle",
                                src), "figS3_cycle_shares")
        save(P.fig_punish_payoff(b, runs, "A price cut rarely pays, except under the lowest ceilings",
                                 "Share of all tested price cuts, over every run, that earned the cutting firm more. "
                                 "The 95% intervals treat each run as one unit",
                                 src), "figS4_punish_payoff")
    if (None, 0) in runs and any((c, 0) in runs for c in levels):
        save(P.fig_memory_change(b, runs, "Ceilings push prices down for programs without memory too",
                                 "Change from each agent type's own no-ceiling average, for programs with memory and without",
                                 src), "figS2_memory_change")

    print(f"Read {', '.join(found)} from {results}")
    print(f"Wrote to {out}: {', '.join(made)}")
    try:    # figure text has symbols (minus signs, Greek) that a Windows console may not support
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    bad = {k: v for k, v in S.PROBLEMS.items() if v and k in made}
    for name, issues in bad.items():
        print(f"Layout check, {name}")
        for msg in issues:
            print(f"  - {msg}")
    if not bad:
        print("Layout check passed for every figure (no colons, overlaps or text on lines).")
    return made


if __name__ == "__main__":
    main()
