"""Article figures 2-7 (docs/analysis-plan.md section 10, docs/figure-style.md).

Each function takes the runs and returns a matplotlib Figure. ``runs`` maps
(ceiling_index or None, memory_k) -> list of model.simulate.RunResult.
Titles are passed in, because a title must state what THESE results show.
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from analysis import style as S
from model import impulse, market, metrics


def _prices(rs):
    return np.array([metrics.market_price(r.cycle_prices) for r in rs])


def _label(grid, c):
    return "none" if c is None else f"{grid[c]:.2f}"


# --------------------------------------------------------------------------- Figure 2
def fig_price_line(cfg, bench, baseline_runs, title, subtitle, source, sample=False):
    g = bench.grid
    cycles = [r.cycle for r in baseline_runs]
    levels = cfg["ceiling"]["levels"]
    share = {c: metrics.binding_share(cycles, c) for c in levels}
    status = {c: market.delta_c_status(cfg, c, bench) for c in levels}

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 3.2))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.set_yticks([])
    focus = [c for c in levels if share[c] < 0.5]
    for c in levels:
        col = S.FIRM_A if c in focus else S.CONTEXT
        ax.vlines(g[c], 0, share[c], color=col, lw=2.2, zorder=2)
        ax.scatter(g[c], share[c], s=34, color=col, zorder=3)
        ax.text(g[c], share[c] + 0.04, f"{share[c]:.0%}", ha="center", va="bottom", fontsize=7.5,
                color=S.INK if c in focus else S.MUTED, fontweight="bold" if c in focus else "normal")
        if status[c] != "ok":
            short = {"not applicable": "n/a", "not meaningful": "not\nmeaning-\nful",
                     "unreliable": "unre-\nliable"}[status[c]]
            ax.text(g[c], -0.09, short, ha="center", va="top", fontsize=6, color=S.MUTED,
                    transform=ax.get_xaxis_transform())    # x in prices, y below the tick labels
    ax.scatter(g, np.zeros_like(g), s=10, color=S.MUTED, zorder=3)
    ax.axhline(0, color="#999999", lw=0.8, zorder=1)
    for x, name, col in [(bench.p_n, f"competitive\nprice $p_N$ = {bench.p_n:.2f}", S.NASH),
                         (bench.p_m, f"monopoly\nprice $p_M$ = {bench.p_m:.2f}", S.MONO)]:
        ax.vlines(x, -0.06, 1.13, color=col, ls=":", lw=1.1, zorder=1)
        ax.text(x, 1.17, name, color=col, ha="center", va="bottom", fontsize=8.5)
    ax.set_ylim(-0.06, 1.32)
    ax.set_xticks(g[1:14])
    ax.set_xticklabels([f"{p:.2f}" for p in g[1:14]], fontsize=7)
    ax.tick_params(axis="x", length=0, pad=3)
    ax.spines["bottom"].set_visible(False)
    ax.set_xlabel("Price ceiling (each grid price that can be a ceiling)", labelpad=26)
    ax.annotate("share of no-ceiling runs\nthis ceiling would bind",
                xy=(g[10] + 0.012, share[10] + 0.01), xytext=(g[8] + 0.01, 1.1),
                fontsize=7.5, color=S.MUTED, ha="left",
                arrowprops=dict(arrowstyle="->", color=S.MUTED, lw=0.8,
                                connectionstyle="arc3,rad=0.3"))
    S.frame(fig, title, subtitle, source, sample, top=0.78)
    return fig


# --------------------------------------------------------------------------- Figure 3
def fig_one_run(bench, run_none, run_ceil, ceil_idx, beta, record_every,
                title, subtitle, source, sample=False, smooth=20):
    fig, axes = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 4.6), sharex=True)
    eps10 = np.log(10) / beta                  # round where exploration falls to 10%
    for ax, run, name, c in [(axes[0], run_none, "No ceiling", None),
                             (axes[1], run_ceil, f"Ceiling at {bench.grid[ceil_idx]:.2f}", ceil_idx)]:
        path = run.path
        k = np.ones(smooth) / smooth
        a = np.convolve(path[:, 0], k, mode="valid")
        b = np.convolve(path[:, 1], k, mode="valid")
        x = (np.arange(len(a)) + smooth) * record_every / 1e6
        ax.axvspan(0, eps10 / 1e6, color=S.SHADE, zorder=0)
        ax.plot(x, a, color=S.FIRM_A, lw=1.3, zorder=3)
        ax.plot(x, b, color=S.FIRM_B, lw=1.3, ls="--", zorder=3)
        S.ref_line(ax, bench.p_n, "competitive $p_N$", S.NASH)
        S.ref_line(ax, bench.p_m, "monopoly $p_M$", S.MONO)
        if c is not None:
            S.ref_line(ax, bench.grid[c], "ceiling $\\bar{p}$", S.CEIL, S.CEIL_STYLE)
        hi_a = a[-1] >= b[-1]          # put the higher line's label above, the lower one below
        ax.text(x[-1] + 0.03, max(a[-1], b[-1]) + 0.012, "Firm A" if hi_a else "Firm B",
                color=S.FIRM_A if hi_a else S.FIRM_B, fontsize=7.5, va="bottom")
        ax.text(x[-1] + 0.03, min(a[-1], b[-1]) - 0.012, "Firm B" if hi_a else "Firm A",
                color=S.FIRM_B if hi_a else S.FIRM_A, fontsize=7.5, va="top")
        ax.set_title(name, fontsize=8.5)
        ax.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.02)
        ax.set_ylabel("Price")
    axes[0].text(eps10 / 2e6, bench.grid[-1] - 0.005, "mostly exploring\n(random prices > 10%)",
                 ha="center", va="top", fontsize=7, color=S.MUTED)
    settle = run_none.rounds / 1e6
    axes[0].annotate("prices settle", xy=(settle * 0.97, np.mean(run_none.cycle_prices)),
                     xytext=(settle * 0.75, bench.p_n + 0.04), fontsize=7.5, color=S.INK,
                     arrowprops=dict(arrowstyle="->", lw=0.8, color=S.INK,
                                     connectionstyle="arc3,rad=0.2"))
    axes[1].set_xlabel("Rounds played (millions)")
    S.frame(fig, title, subtitle, source, sample, top=0.83)
    return fig


# --------------------------------------------------------------------------- Figure 4
def fig_main_result(cfg, bench, runs, ceilings, title, subtitle, source, sample=False):
    g = bench.grid
    xs = np.arange(len(ceilings))
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 5.0), sharex=True,
                                   gridspec_kw=dict(height_ratios=[1.3, 1]))
    focus = [i for i, c in enumerate(ceilings) if c is not None and c >= 11]
    for ax in (ax1, ax2):
        if focus:
            ax.axvspan(min(focus) - 0.45, max(focus) + 0.45, color=S.SHADE, zorder=0)

    ceil_x = [i for i, c in enumerate(ceilings) if c is not None]
    ax1.plot(ceil_x, [g[ceilings[i]] for i in ceil_x], color=S.CEIL, ls=S.CEIL_STYLE, lw=1, zorder=1)
    ax1.text(ceil_x[0] - 0.1, g[ceilings[ceil_x[0]]] - 0.02, "price = ceiling ($p = \\bar{p}$)",
             color=S.CEIL, fontsize=7.5, va="top")
    S.ref_line(ax1, bench.p_n, "competitive $p_N$", S.NASH)
    S.ref_line(ax1, bench.p_m, "monopoly $p_M$", S.MONO)

    for k, marker, face, off in [(1, "o", S.FIRM_A, -0.12), (0, "s", "white", 0.12)]:
        for i, c in enumerate(ceilings):
            rs = runs.get((c, k))
            if not rs:
                continue
            m, lo, hi = metrics.mean_ci95(_prices(rs))
            ax1.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], fmt=marker, ms=5,
                         mfc=face, mec=S.FIRM_A, ecolor=S.FIRM_A, elinewidth=1, capsize=0, zorder=3)
            dc = np.array([r.delta_c for r in rs])
            st = "ok" if c is None else market.delta_c_status(cfg, c, bench)
            if st in ("not applicable", "not meaningful"):
                continue
            m2, lo2, hi2 = metrics.mean_ci95(dc)
            hollow = st == "unreliable" or k == 0
            ax2.errorbar(i + off, m2, yerr=[[m2 - lo2], [hi2 - m2]], fmt=marker, ms=5,
                         mfc="white" if hollow else S.FIRM_A, mec=S.FIRM_A, ecolor=S.FIRM_A,
                         elinewidth=1, capsize=0, zorder=3)
    ax1.set_ylabel("Average market price")
    ax1.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.03)
    ax2.set_ylabel("Ceiling-adjusted\nprofit gain $\\Delta_c$")
    ax2.axhline(0, color="#999999", lw=0.8)
    ax2.set_ylim(min(-0.1, ax2.get_ylim()[0]), max(1.1, ax2.get_ylim()[1]))
    ax2.set_xticks(xs)
    ax2.set_xticklabels([_label(g, c) for c in ceilings])
    ax2.set_xlabel("Price ceiling")
    if focus:
        ax1.text(np.mean(focus), bench.grid[-1] + 0.025, "focal-point test zone:\nmost runs untouched",
                 ha="center", va="top", fontsize=7, color=S.MUTED)
    # direct labels on the "none" column instead of a legend
    last = len(ceilings) - 1
    if (None, 1) in runs:
        m1 = np.mean(_prices(runs[(None, 1)]))
        ax1.text(last - 0.12, m1 - 0.03, "with\nmemory", ha="center", va="top", fontsize=7, color=S.FIRM_A)
    if (None, 0) in runs:
        m0 = np.mean(_prices(runs[(None, 0)]))
        ax1.text(last + 0.12, m0 + 0.025, "memoryless", ha="center", va="bottom", fontsize=7,
                 color=S.FIRM_A)
    S.frame(fig, title, subtitle, source, sample, top=0.85)
    return fig


# --------------------------------------------------------------------------- Figure 5
def fig_focal_test(bench, runs, ceilings, title, subtitle, source, sample=False):
    g = bench.grid
    base = runs[(None, 1)]
    rows, pvals = [], []
    for c in ceilings:
        X = g[c]
        k0 = sum(metrics.is_below(r.cycle_prices, X) for r in base)
        rs = runs[(c, 1)]
        k1 = sum(metrics.is_below(r.cycle_prices, X) for r in rs)
        _, p = metrics.two_proportion_test(k1, len(rs), k0, len(base), "less")
        rows.append((c, k0 / len(base), k1 / len(rs)))
        pvals.append(p)
    adj = metrics.holm(pvals)

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 0.42 * len(ceilings) + 1.6))
    ax.grid(False)
    ax.xaxis.grid(True)
    for y, ((c, s0, s1), padj) in enumerate(zip(rows, adj)):
        focus = c >= 11
        col = (S.UP if s1 < s0 else S.DOWN) if focus else S.CONTEXT
        alpha = 1 if focus else 0.9
        ax.plot([s0, s1], [y, y], color=col, lw=2.4 if focus else 1.6, alpha=alpha, zorder=2,
                solid_capstyle="round")
        ax.scatter(s0, y, s=40, color="white", edgecolor=S.MUTED, lw=1.2, zorder=3)
        ax.scatter(s1, y, s=46, color=col if focus else S.MUTED, zorder=4)
        lo, hi = sorted([s0, s1])
        left, right = (s1, s0) if s1 < s0 else (s0, s1)
        ax.text(lo - 0.02, y, f"{(s1 if s1 < s0 else s0):.0%}", ha="right", va="center", fontsize=7,
                color=S.INK if focus else S.MUTED)
        ax.text(hi + 0.02, y, f"{(s0 if s1 < s0 else s1):.0%}", ha="left", va="center", fontsize=7,
                color=S.INK if focus else S.MUTED)
        if padj < 0.05:
            ax.scatter([1.04], [y], marker="*", s=60, color=S.INK, clip_on=False,
                       transform=ax.get_yaxis_transform())    # a marker, so no font needs a star glyph
    # name the two dots once, on the focus row where they are furthest apart
    focus_rows = [i for i, (c, _, _) in enumerate(rows) if c >= 11] or [len(rows) - 1]
    r = max(focus_rows, key=lambda i: abs(rows[i][2] - rows[i][1]))
    _, s0, s1 = rows[r]
    ax.annotate("without ceiling", xy=(s0, r), xytext=(s0, r + 0.45), ha="center", va="bottom",
                fontsize=7, color=S.MUTED, arrowprops=dict(arrowstyle="-", color=S.MUTED, lw=0.6))
    ax.annotate("with ceiling", xy=(s1, r), xytext=(s1, r + 0.45), ha="center", va="bottom",
                fontsize=7, color=S.INK, arrowprops=dict(arrowstyle="-", color=S.INK, lw=0.6))
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{g[c]:.2f}" for c, _, _ in rows])
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlim(-0.08, 1.08)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("Share of runs settling below the ceiling price")
    ax.set_ylabel("Price ceiling")
    ax.scatter([1.0], [-1.0], marker="*", s=40, color=S.MUTED, clip_on=False,
               transform=ax.get_yaxis_transform())
    ax.text(1.03, -1.0, "= significant\nafter correction", ha="left", va="center",
            fontsize=7, color=S.MUTED, transform=ax.get_yaxis_transform())
    S.frame(fig, title, subtitle, source, sample, top=0.88)
    return fig, rows, adj


# --------------------------------------------------------------------------- Figure 6
def fig_where_settle(bench, runs, settings, title, subtitle, source, sample=False,
                     runs_per_dot=1, binw=0.0129):
    g = bench.grid
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 0.9 * len(settings) + 1.6))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    row_h = 1.0
    for row, c in enumerate(reversed(settings)):
        y0 = row * row_h
        rs = runs[(c, 1)]
        prices = np.sort(_prices(rs))[::runs_per_dot]
        bins = np.round((prices - g[0]) / binw).astype(int)
        counts: dict[int, int] = {}
        for b, r in zip(bins, rs):
            n = counts.get(b, 0)
            counts[b] = n + 1
            x = g[0] + b * binw
            at = c is not None and abs(x - g[c]) < binw / 2
            ax.scatter(x, y0 + 0.08 + n * 0.075, s=13, color=S.CEIL if at else S.FIRM_A,
                       edgecolor="none", zorder=3)
        ax.axhline(y0, color="#BBBBBB", lw=0.6, zorder=1)
        if c is not None:
            ax.plot([g[c], g[c]], [y0, y0 + 0.85], color=S.CEIL, ls=S.CEIL_STYLE, lw=1, zorder=2)
        ax.text(g[0] - 0.035, y0 + 0.1, "No ceiling" if c is None else f"Ceiling {g[c]:.2f}",
                ha="right", va="bottom", fontsize=8, color=S.INK)
    for x, col in [(bench.p_n, S.NASH), (bench.p_m, S.MONO)]:
        ax.axvline(x, color=col, ls=":", lw=1, zorder=0)
    ax.text(bench.p_n, len(settings) * row_h - 0.05, "competitive $p_N$", color=S.NASH, fontsize=8.5, ha="center")
    ax.text(bench.p_m, len(settings) * row_h - 0.05, "monopoly $p_M$", color=S.MONO, fontsize=8.5, ha="center")
    ax.set_yticks([])
    ax.set_xlim(g[0] - 0.02, g[-1] + 0.02)
    ax.set_ylim(-0.1, len(settings) * row_h + 0.1)
    ax.set_xlabel("Market price where each run settles")
    S.frame(fig, title, subtitle, source, sample, top=0.83)
    return fig


# --------------------------------------------------------------------------- Figure 7
def _avg_response(rs, profits, c, delta):
    paths, paid, total = [], [], 0
    for r in rs:
        if r.cycle_length != 1:
            continue
        for t in impulse.impulse_response(r.greedy, r.cycle, profits, c, 1, delta):
            total += 1
            if t.skipped:
                continue
            paths.append(np.vstack([t.without_cheat[:1], t.with_cheat]))
            paid.append(t.paid_off)
    return np.mean(paths, axis=0), (np.mean(paid) if paid else np.nan), len(paths)


def fig_punishment(bench, runs, profits, settings, delta, title, subtitle, source, sample=False):
    g = bench.grid
    fig, axes = plt.subplots(1, len(settings), figsize=(S.WIDTH_FULL, 2.9), sharey=True)
    t = np.arange(-1, 16)
    resp = {c: _avg_response(runs[(c, 1)], profits, c, delta) for c in settings}
    base = np.interp(resp[None][0], np.arange(len(g)), g) if None in resp else None
    for ax, c in zip(axes, settings):
        avg, paid, n = resp[c]
        p = np.interp(avg, np.arange(len(g)), g)
        if base is not None and c is not None:
            ax.plot(t, base[:, 0], color=S.CONTEXT, lw=1, zorder=1)
            ax.plot(t, base[:, 1], color=S.CONTEXT, lw=1, ls="--", zorder=1)
        ax.plot(t, p[:, 0], color=S.FIRM_A, lw=1.4, marker="o", ms=2.5, zorder=3)
        ax.plot(t, p[:, 1], color=S.FIRM_B, lw=1.4, ls="--", marker="s", ms=2.5, zorder=3)
        ax.axhline(bench.p_n, color=S.NASH, ls=":", lw=1)
        if c is not None:
            ax.axhline(g[c], color=S.CEIL, ls=S.CEIL_STYLE, lw=1)
        ax.axvline(0, color="#BBBBBB", lw=0.6)
        ax.set_title("No ceiling" if c is None else f"Ceiling {g[c]:.2f}", fontsize=8.5)
        ax.text(0.98, 0.04, f"cut paid off: {paid:.0%}\n({n} tests)", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=7, color=S.MUTED)
        ax.set_xticks([0, 5, 10, 15])
    axes[0].set_xlabel("Rounds after the forced cut")
    axes[0].set_ylabel("Price")
    avg0 = np.interp(resp[settings[0]][0], np.arange(len(g)), g)
    axes[0].annotate("forced cut", xy=(0.2, avg0[1, 0]), xytext=(4, avg0[1, 0] + 0.02),
                     fontsize=7, color=S.FIRM_A, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.FIRM_A))
    axes[0].annotate("rival punishes", xy=(1.2, avg0[2, 1]), xytext=(5, avg0[2, 1] + 0.03),
                     fontsize=7, color=S.INK, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.INK))
    axes[0].text(15, avg0[-1, 0] + 0.02, "Firm A (cuts)", color=S.FIRM_A, fontsize=7, ha="right", va="bottom")
    axes[0].text(15, avg0[-1, 1] - 0.02, "Firm B", color=S.FIRM_B, fontsize=7, ha="right", va="top")
    axes[0].set_ylim(bench.p_n - 0.06, g[-1] + 0.01)
    S.frame(fig, title, subtitle, source, sample, top=0.74, bottom=0.16)
    return fig
