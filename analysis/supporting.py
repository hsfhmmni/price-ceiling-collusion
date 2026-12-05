"""Tables A and C and supporting figures S1-S4 (docs/analysis-plan.md, section 10).

Everything here takes the ``runs`` dictionary from analysis.load_results:
(ceiling index or None, memory) -> list of converged runs.
"""
from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import style as S
from model import market, metrics

# Published baseline values for Table C. These are other studies' results, not settings:
# Schildknecht (2026), Table 1, which also quotes Calvano et al. (2020). See docs/references.md.
PUBLISHED = {
    "Average profit gain": ("about 0.85", "0.863"),
    "Median profit gain": ("not stated", "0.895"),
    "Average settled price": ("not stated", "1.802"),
    "Average rounds to converge (millions)": ("0.4 to several", "3.76"),
}


SMALL_PT = 8      # smallest text size, in points (docs/figure-style.md)


def _label(grid, c, sep="\n") -> str:
    return "none" if c is None else f"{grid[c]:.2f}{sep}({c})"


def _order(keys, k):
    """Ceilings for memory k, lowest first, with no ceiling last."""
    cs = sorted(c for c, kk in keys if kk == k and c is not None)
    return cs + ([None] if (None, k) in keys else [])


def _prices(rs) -> np.ndarray:
    return np.array([metrics.market_price(r.cycle_prices) for r in rs])


def paid_off(rs) -> tuple[float, float, float, int]:
    """Share of ALL forced price cuts that paid off, pooled over the runs, with a run-clustered
    95% interval, and the number of tests behind it.

    This is the one measure used everywhere (Table A, Figure S4, Figure 7 and summary.csv):
    total cuts that paid off / total cuts tested (skipped cases left out).
    """
    k, n = [], []
    for r in rs:
        done = r.punish_tests - r.punish_skipped
        if done > 0 and not math.isnan(r.punish_paid_off):
            k.append(round(r.punish_paid_off * done))
            n.append(done)
    share, lo, hi = metrics.pooled_share_ci95(k, n)
    return share, lo, hi, int(sum(n))


# --------------------------------------------------------------------------- tables
def table_main(cfg: dict, bench, runs: dict, converged: dict | None = None) -> pd.DataFrame:
    """Table A: one row per ceiling and memory setting, everything in one place."""
    g, m = bench.grid, len(bench.grid)
    base_cycles = [r.cycle for r in runs.get((None, 1), [])]
    rows = []
    for k in (1, 0):
        for c in _order(runs, k):
            rs = runs[(c, k)]
            price = metrics.mean_ci95(_prices(rs))
            profit = metrics.mean_ci95([r.avg_profit.mean() for r in rs])
            delta = metrics.mean_ci95([r.delta for r in rs])
            delta_c = metrics.mean_ci95([r.delta_c for r in rs])
            tests = sum(r.punish_tests for r in rs)
            paid, _, _, n_paid = paid_off(rs)
            rows.append({
                "ceiling": "none" if c is None else c,
                "ceiling_price": "" if c is None else round(float(g[c]), 4),
                "memory": k,
                "converged_runs": len(rs),
                "converged_share": "" if not converged else converged.get((c, k), ""),
                "mean_rounds": round(float(np.mean([r.rounds for r in rs]))),
                "market_price": round(price[0], 4), "market_price_ci_low": round(price[1], 4),
                "market_price_ci_high": round(price[2], 4),
                "profit": round(profit[0], 4), "profit_ci_low": round(profit[1], 4),
                "profit_ci_high": round(profit[2], 4),
                "delta": round(delta[0], 4),
                "delta_c": "" if math.isnan(delta_c[0]) else round(delta_c[0], 4),
                "delta_c_status": market.delta_c_status(cfg, c, bench),
                "at_ceiling_share": "" if c is None else round(float(np.mean(
                    [metrics.is_at_ceiling(r.cycle, c) for r in rs])), 4),
                "below_ceiling_share": "" if c is None else round(float(np.mean(
                    [metrics.is_below(r.cycle_prices, g[c]) for r in rs])), 4),
                "binding_share": "" if c is None or not base_cycles else round(
                    metrics.binding_share(base_cycles, c), 4),
                "cycling_share": round(float(np.mean([r.cycle_length > 1 for r in rs])), 4),
                "q_table_entries": market.q_entries(c, m, k),
                "punish_skipped_share": "" if not tests else round(sum(r.punish_skipped for r in rs) / tests, 4),
                "punish_tests": tests,
                "punish_paid_off_share": "" if not n_paid else round(paid, 4),
            })
    return pd.DataFrame(rows)


def _diff_ci(a, b) -> tuple[float, float, float]:
    """Difference of two means (a minus b) with a normal-approximation 95% interval.

    The two groups are independent (each setting has its own seeds), so the standard errors
    add in quadrature.
    """
    ma, lo_a, _ = metrics.mean_ci95(a)
    mb, lo_b, _ = metrics.mean_ci95(b)
    se = math.hypot((ma - lo_a) / 1.96, (mb - lo_b) / 1.96)
    d = ma - mb
    return d, d - 1.96 * se, d + 1.96 * se


def _share_diff_ci(xa, xb) -> tuple[float, float, float]:
    """Difference of two shares (a minus b) with a normal-approximation 95% interval."""
    xa, xb = np.asarray(xa, float), np.asarray(xb, float)
    pa, pb = xa.mean(), xb.mean()
    se = math.sqrt(pa * (1 - pa) / len(xa) + pb * (1 - pb) / len(xb))
    d = pa - pb
    return d, d - 1.96 * se, d + 1.96 * se


def table_training(bench, train_runs: dict, sweep_runs: dict) -> pd.DataFrame:
    """Table D: the training-effect check (docs/analysis-plan.md, section 6).

    For each ceiling in the check, the runs whose exploration fades faster (so every table entry
    gets the same practice as with no ceiling) are compared with the same ceiling in the sweep,
    on average price, average profit, share below the ceiling and share at it. Each row gives
    both values and the difference (check minus sweep) with a 95% interval. If the differences
    are small, the training effect is small.
    """
    g = bench.grid
    rows = []
    for c in sorted(k for k, m in train_runs if m == 1 and k is not None):
        if (c, 1) not in sweep_runs:
            continue
        tr, sw = train_runs[(c, 1)], sweep_runs[(c, 1)]
        measures = [
            ("market price", _prices(tr), _prices(sw), _diff_ci),
            ("profit per firm", [r.avg_profit.mean() for r in tr], [r.avg_profit.mean() for r in sw], _diff_ci),
            ("share below the ceiling", [metrics.is_below(r.cycle_prices, g[c]) for r in tr],
             [metrics.is_below(r.cycle_prices, g[c]) for r in sw], _share_diff_ci),
            ("share at the ceiling", [metrics.is_at_ceiling(r.cycle, c) for r in tr],
             [metrics.is_at_ceiling(r.cycle, c) for r in sw], _share_diff_ci),
        ]
        for name, a, b, diff in measures:
            d, lo, hi = diff(a, b)
            rows.append({
                "ceiling": c, "ceiling_price": round(float(g[c]), 4), "measure": name,
                "beta_check": tr[0].beta, "beta_sweep": sw[0].beta,
                "runs_check": len(tr), "runs_sweep": len(sw),
                "check": round(float(np.mean(a)), 4), "sweep": round(float(np.mean(b)), 4),
                "difference": round(d, 4), "difference_ci_low": round(lo, 4),
                "difference_ci_high": round(hi, 4),
            })
    return pd.DataFrame(rows)


def table_h2(cfg: dict, bench, runs: dict) -> pd.DataFrame:
    """Table E: H2, Δ_c under each ceiling against Δ with no ceiling (memory k = 1).

    H2 says Δ_c is lower than with no ceiling at ceilings close to the competitive price. The
    analysis plan fixed no formal test for H2, and none is chosen now that the results are known,
    so this table is descriptive: each ceiling's average Δ_c, the difference from the no-ceiling
    average (with a 95% interval), and the shares that show how much of it is mechanical (the
    binding share, and the share of runs that end at the ceiling). Only ceilings whose Δ_c
    status is "ok" are listed (section 5).
    """
    base = runs[(None, 1)]
    base_delta = [r.delta for r in base]
    base_cycles = [r.cycle for r in base]
    rows = []
    for c in sorted(k for k, m in runs if m == 1 and k is not None):
        if market.delta_c_status(cfg, c, bench) != "ok":
            continue
        rs = runs[(c, 1)]
        dc = [r.delta_c for r in rs]
        m, lo, hi = metrics.mean_ci95(dc)
        d, dlo, dhi = _diff_ci(dc, base_delta)
        rows.append({
            "ceiling": c, "ceiling_price": round(float(bench.grid[c]), 4), "runs": len(rs),
            "delta_c": round(m, 4), "delta_c_ci_low": round(lo, 4), "delta_c_ci_high": round(hi, 4),
            "delta_no_ceiling": round(float(np.mean(base_delta)), 4),
            "difference": round(d, 4), "difference_ci_low": round(dlo, 4),
            "difference_ci_high": round(dhi, 4),
            "lower_than_no_ceiling": bool(dhi < 0),
            "binding_share": round(metrics.binding_share(base_cycles, c), 4),
            "at_ceiling_share": round(float(np.mean([metrics.is_at_ceiling(r.cycle, c) for r in rs])), 4),
        })
    return pd.DataFrame(rows)


def table_checkpoint(runs: dict) -> pd.DataFrame:
    """Table C: this project's no-ceiling baseline beside the two published studies."""
    rs = runs[(None, 1)]
    delta = np.array([r.delta for r in rs])
    ours = {
        "Average profit gain": f"{delta.mean():.3f}",
        "Median profit gain": f"{np.median(delta):.3f}",
        "Average settled price": f"{_prices(rs).mean():.3f}",
        "Average rounds to converge (millions)": f"{np.mean([r.rounds for r in rs]) / 1e6:.2f}",
    }
    rows = [{"measure": name, "calvano_et_al_2020": cal, "schildknecht_2026": sch,
             "this_project": ours[name]} for name, (cal, sch) in PUBLISHED.items()]
    rows.append({"measure": "Runs", "calvano_et_al_2020": "1,000", "schildknecht_2026": "1,000",
                 "this_project": f"{len(rs):,}"})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- figures
def _axis(ax, grid, settings, xlabel="Price ceiling (grid point in brackets)"):
    ax.set_xticks(range(len(settings)))
    ax.set_xticklabels([_label(grid, c) for c in settings], linespacing=1.3)
    ax.set_xlabel(xlabel)


def fig_rounds(bench, runs, title, subtitle, source):
    """S1: rounds needed to converge at each ceiling (evidence on the training effect)."""
    settings = _order(runs, 1)
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.3))
    data = [np.array([r.rounds for r in runs[(c, 1)]]) / 1e6 for c in settings]
    ax.boxplot(data, positions=range(len(settings)), widths=0.55, showfliers=False, patch_artist=True,
               boxprops=dict(facecolor=S.SHADE, edgecolor=S.FIRM_A, linewidth=1.1),
               medianprops=dict(color=S.FIRM_A, linewidth=1.6),
               whiskerprops=dict(color=S.FIRM_A, linewidth=1.0), capprops=dict(color=S.FIRM_A, linewidth=1.0))
    ax.set_ylabel("Rounds to converge (millions)")
    ax.set_ylim(bottom=0)
    _axis(ax, bench.grid, settings)
    S.frame(fig, title, subtitle, source, top=0.82)
    return fig


def fig_memory_change(bench, runs, title, subtitle, source):
    """S2: change in average price from each agent type's own no-ceiling level."""
    both = [c for c in _order(runs, 1) if c is not None and (c, 0) in runs]
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.3))
    # the zero guide line stops short of the end labels, so no label sits on it
    ax.hlines(0, -0.5, len(both) - 1 + 0.15, color=S.MUTED, lw=0.9, zorder=1)
    ax.text(-0.4, 0.004, "no change from the no-ceiling level", color=S.MUTED, fontsize=SMALL_PT,
            ha="left", va="bottom")
    ends = []
    for k, marker, face, name in [(1, "o", S.FIRM_A, "with memory"), (0, "s", "white", "memoryless")]:
        if (None, k) not in runs:
            continue
        own = _prices(runs[(None, k)]).mean()
        y = [_prices(runs[(c, k)]).mean() - own for c in both]
        ax.plot(range(len(both)), y, color=S.FIRM_A, lw=1.1, ls="-" if k == 1 else "--", marker=marker,
                ms=5.5, mfc=face, mec=S.FIRM_A, mew=1.3, zorder=3)
        if y:
            ends.append((y[-1], name))
    # The two lines can end almost together: put the higher label above its end and the lower
    # one below, clear of the markers, so the labels never overlap.
    span = np.ptp(ax.get_ylim())
    for i, (y_end, name) in enumerate(sorted(ends, reverse=True)):
        shift = (0.035 if i == 0 else -0.035) * span if len(ends) > 1 else 0.0
        ax.text(len(both) - 1 + 0.3, y_end + shift, name, color=S.FIRM_A, fontsize=8.5,
                va="center", ha="left", zorder=4)
    ax.set_ylabel("Change in average price\nfrom own no-ceiling level")
    ax.set_xlim(-0.5, len(both) - 1 + 1.6)
    _axis(ax, bench.grid, both)
    S.frame(fig, title, subtitle, source, top=0.82)
    return fig


def fig_cycle_shares(bench, runs, title, subtitle, source):
    """S3: share of runs ending at one steady price, a two-step cycle, or a longer cycle."""
    settings = _order(runs, 1)
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.3))
    lengths = [np.array([r.cycle_length for r in runs[(c, 1)]]) for c in settings]
    parts = [("one steady price", [np.mean(x == 1) for x in lengths], S.FIRM_A, ""),
             ("two-step cycle", [np.mean(x == 2) for x in lengths], S.CONTEXT, ""),
             ("longer cycle", [np.mean(x > 2) for x in lengths], "white", "////")]
    bottom = np.zeros(len(settings))
    for name, share, color, hatch in parts:
        ax.bar(range(len(settings)), share, bottom=bottom, width=0.7, color=color, edgecolor=S.MUTED,
               linewidth=0.6, hatch=hatch, label=name)
        bottom += np.array(share)
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_ylabel("Share of runs")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=False, fontsize=8.5)
    _axis(ax, bench.grid, settings)
    S.frame(fig, title, subtitle, source, top=0.79)
    return fig


def fig_punish_payoff(bench, runs, title, subtitle, source):
    """S4: how often a forced price cut paid off for the firm that cut, at each ceiling."""
    settings = [c for c in _order(runs, 1)
                if any(not math.isnan(r.punish_paid_off) for r in runs[(c, 1)])]
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.3))
    top = 0.0
    for i, c in enumerate(settings):
        m, lo, hi, _ = paid_off(runs[(c, 1)])
        lo, hi = (m, m) if math.isnan(lo) else (lo, hi)
        top = max(top, hi if not math.isnan(hi) else 0.0)
        ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], fmt="o", ms=5.5, mfc=S.FIRM_A, mec=S.FIRM_A,
                    ecolor=S.FIRM_A, elinewidth=1.1, capsize=0, zorder=3)
    # the scale fits the data (rounded up to the next 10%), so small differences stay visible
    upper = min(1.0, max(0.2, math.ceil((top + 0.03) * 10) / 10))
    ticks = np.arange(0, upper + 1e-9, 0.1 if upper <= 0.5 else 0.25)
    ax.set_ylim(0, upper)
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t:.0%}" for t in ticks])
    ax.set_ylabel("Share of price cuts that paid off")
    ax.set_xlim(-0.6, max(len(settings) - 0.4, 0.6))
    # guide line at the no-ceiling level, so each ceiling can be compared with it at a glance
    if None in settings:
        base = paid_off(runs[(None, 1)])[0]
        if not math.isnan(base):
            # labelled in the right margin, like every other reference line, so it never meets a point
            S.ref_line(ax, base, f"no-ceiling\nlevel ({base:.0%})", S.MUTED)
    _axis(ax, bench.grid, settings)
    S.frame(fig, title, subtitle, source, top=0.82)
    return fig
