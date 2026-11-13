"""Article figures 2-7 (docs/analysis-plan.md section 10, docs/figure-style.md).

Each function takes the runs and returns a matplotlib Figure. ``runs`` maps
(ceiling_index or None, memory_k) -> list of model.simulate.RunResult.
Titles are passed in, because a title must state what THESE results show.

Layout rules used throughout: no text sits on a line or a mark; reference labels live in the
right margin; notes go in empty space (checked by eye on the sample figures); the smallest
text is 8 pt.
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt

from analysis import style as S
from model import impulse, market, metrics

SMALL = 8          # smallest text size, in points
NOTE = 8.5


def _prices(rs):
    return np.array([metrics.market_price(r.cycle_prices) for r in rs])


def _label(grid, c):
    return "none" if c is None else f"{grid[c]:.2f}"


def _margin_label(ax, y, text, color, dy=0.0):
    """A label in the right margin at height y (data units), like the reference-line labels."""
    ax.text(1.008, y + dy, text, transform=ax.get_yaxis_transform(), color=color,
            fontsize=NOTE, va="center", ha="left")


# --------------------------------------------------------------------------- Figure 2
def fig_price_line(cfg, bench, baseline_runs, title, subtitle, source, sample=False):
    g = bench.grid
    cycles = [r.cycle for r in baseline_runs]
    levels = cfg["ceiling"]["levels"]
    share = {c: metrics.binding_share(cycles, c) for c in levels}
    status = {c: market.delta_c_status(cfg, c, bench) for c in levels}
    marks = {"not applicable": "1", "not meaningful": "2", "unreliable": "3"}

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 3.7))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_yticks([])
    focus = [c for c in levels if share[c] < 0.5]
    for c in levels:
        col = S.FIRM_A if c in focus else S.CONTEXT
        ax.vlines(g[c], 0, share[c], color=col, lw=2.4, zorder=2)
        ax.scatter(g[c], share[c], s=38, color=col, zorder=3)
        ax.text(g[c], share[c] + 0.045, f"{share[c]:.0%}", ha="center", va="bottom",
                fontsize=SMALL, color=S.INK if c in focus else S.MUTED,
                fontweight="bold" if c in focus else "normal")
    ax.scatter(g, np.zeros_like(g), s=10, color=S.MUTED, zorder=3)
    ax.axhline(0, color="#9AA1AA", lw=0.8, zorder=1)
    # p_N and p_M: a triangle on the price line plus a label above the lollipops, joined by a
    # short dotted stub, so no line runs through the percentage labels
    for x, name, col in [(bench.p_n, f"competitive price $p_N$ = {bench.p_n:.2f}", S.NASH),
                         (bench.p_m, f"monopoly price $p_M$ = {bench.p_m:.2f}", S.MONO)]:
        ax.scatter([x], [-0.035], marker="^", s=46, color=col, zorder=4, clip_on=False)
        ax.vlines(x, 1.12, 1.2, color=col, ls=":", lw=1.1, zorder=1)
        ax.text(x, 1.22, name, color=col, ha="center", va="bottom", fontsize=NOTE)
    ax.set_ylim(-0.06, 1.33)
    ax.set_xticks(g[1:14])
    ax.set_xticklabels([f"{g[c]:.2f}" + (f"$^{{{marks[status[c]]}}}$" if status.get(c, "ok") != "ok" else "")
                        for c in range(1, 14)], fontsize=SMALL)
    ax.tick_params(axis="x", length=0, pad=4)
    ax.set_xlabel("Price ceiling (each grid price that can be a ceiling)", labelpad=8)
    ax.text(0.0, -0.3, "$^1$ $\\Delta_c$ not applicable    $^2$ $\\Delta_c$ not meaningful    "
            "$^3$ $\\Delta_c$ unreliable    (see the analysis plan, section 5)",
            transform=ax.transAxes, fontsize=SMALL, color=S.MUTED, ha="left", va="top")
    S.frame(fig, title, subtitle, source, sample, top=0.8, bottom=0.26)
    return fig


# --------------------------------------------------------------------------- Figure 3
def fig_one_run(bench, run_none, run_ceil, ceil_idx, beta, record_every,
                title, subtitle, source, sample=False, smooth=20):
    fig, axes = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 5.0), sharex=True)
    fig.subplots_adjust(hspace=0.42)
    eps10 = np.log(10) / beta                  # round where exploration falls to 10%
    for ax, run, name, c in [(axes[0], run_none, "No ceiling", None),
                             (axes[1], run_ceil, f"Ceiling at {bench.grid[ceil_idx]:.2f}", ceil_idx)]:
        path = run.path
        k = np.ones(smooth) / smooth
        a = np.convolve(path[:, 0], k, mode="valid")
        b = np.convolve(path[:, 1], k, mode="valid")
        x = (np.arange(len(a)) + smooth) * record_every / 1e6
        ax.axvspan(0, eps10 / 1e6, color=S.SHADE, zorder=0)
        ax.plot(x, a, color=S.FIRM_A, lw=1.4, zorder=3)
        ax.plot(x, b, color=S.FIRM_B, lw=1.4, ls="--", zorder=3)
        S.ref_line(ax, bench.p_n, "competitive $p_N$", S.NASH)
        S.ref_line(ax, bench.p_m, "monopoly $p_M$", S.MONO)
        if c is not None:
            S.ref_line(ax, bench.grid[c], "ceiling $\\bar{p}$", S.CEIL, S.CEIL_STYLE)
        # firm labels just below the end of the lines (inside the plot, clear of the margin labels)
        lo_end = min(a[-1], b[-1])
        if abs(a[-1] - b[-1]) < 0.02:      # the two lines end together: one shared label
            ax.text(x[-1], max(a[-1], b[-1]) + 0.01, "Firm A (solid) and Firm B (dashed)",
                    color=S.INK, fontsize=NOTE, ha="right", va="bottom")
        else:
            hi_a = a[-1] >= b[-1]
            ax.text(x[-1], max(a[-1], b[-1]) + 0.015, "Firm A" if hi_a else "Firm B",
                    color=S.FIRM_A if hi_a else S.FIRM_B, fontsize=NOTE, ha="right", va="bottom")
            ax.text(x[-1], lo_end - 0.015, "Firm B" if hi_a else "Firm A",
                    color=S.FIRM_B if hi_a else S.FIRM_A, fontsize=NOTE, ha="right", va="top")
        ax.set_title(name, fontsize=9.5, pad=6)
        ax.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.02)
        ax.set_ylabel("Price")
    axes[0].text(eps10 / 2e6, bench.p_n + 0.018, "mostly exploring\n(random prices > 10%)",
                 ha="center", va="bottom", fontsize=SMALL, color=S.MUTED, linespacing=1.1)
    axes[1].set_xlabel("Rounds played (millions)")
    S.frame(fig, title, subtitle, source, sample, top=0.83)
    return fig


# --------------------------------------------------------------------------- Figure 4
def fig_main_result(cfg, bench, runs, ceilings, title, subtitle, source, sample=False):
    g = bench.grid
    xs = np.arange(len(ceilings))
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 5.4), sharex=True,
                                   gridspec_kw=dict(height_ratios=[1.35, 1]))
    fig.subplots_adjust(hspace=0.12)
    focus = [i for i, c in enumerate(ceilings) if c is not None and c >= 11]
    for ax in (ax1, ax2):
        if focus:
            ax.axvspan(min(focus) - 0.45, max(focus) + 0.45, color=S.SHADE, zorder=0)

    ceil_x = [i for i, c in enumerate(ceilings) if c is not None]
    ax1.plot(ceil_x, [g[ceilings[i]] for i in ceil_x], color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=1)
    ax1.text(ceil_x[0] + 0.15, g[ceilings[ceil_x[0]]] - 0.035, "price = ceiling ($p = \\bar{p}$)",
             color=S.CEIL, fontsize=NOTE, va="top")
    S.ref_line(ax1, bench.p_n, "competitive $p_N$", S.NASH)
    S.ref_line(ax1, bench.p_m, "monopoly $p_M$", S.MONO)

    for k, marker, face, off in [(1, "o", S.FIRM_A, -0.13), (0, "s", "white", 0.13)]:
        for i, c in enumerate(ceilings):
            rs = runs.get((c, k))
            if not rs:
                continue
            m, lo, hi = metrics.mean_ci95(_prices(rs))
            ax1.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], fmt=marker, ms=5.5,
                         mfc=face, mec=S.FIRM_A, mew=1.3, ecolor=S.FIRM_A, elinewidth=1.1,
                         capsize=0, zorder=3)
            dc = np.array([r.delta_c for r in rs])
            st = "ok" if c is None else market.delta_c_status(cfg, c, bench)
            if st in ("not applicable", "not meaningful"):
                continue
            m2, lo2, hi2 = metrics.mean_ci95(dc)
            hollow = st == "unreliable" or k == 0
            ax2.errorbar(i + off, m2, yerr=[[m2 - lo2], [hi2 - m2]], fmt=marker, ms=5.5,
                         mfc="white" if hollow else S.FIRM_A, mec=S.FIRM_A, mew=1.3,
                         ecolor=S.FIRM_A, elinewidth=1.1, capsize=0, zorder=3)
    ax1.set_ylabel("Average market price")
    ax1.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.09)
    ax2.set_ylabel("Ceiling-adjusted\nprofit gain $\\Delta_c$")
    ax2.axhline(0, color="#9AA1AA", lw=0.8)
    ax2.set_ylim(min(-0.1, ax2.get_ylim()[0]), max(1.12, ax2.get_ylim()[1]))
    ax2.set_xticks(xs)
    ax2.set_xticklabels([_label(g, c) for c in ceilings])
    ax2.set_xlabel("Price ceiling")
    if focus:
        ax1.text(np.mean(focus), bench.grid[-1] + 0.085, "focal-point test zone:\nmost runs untouched",
                 ha="center", va="top", fontsize=SMALL, color=S.MUTED, linespacing=1.1)
    # direct labels in the right margin, level with the "none" column (no legend)
    if (None, 1) in runs:
        _margin_label(ax1, np.mean(_prices(runs[(None, 1)])), "● with memory", S.FIRM_A)
    if (None, 0) in runs:
        _margin_label(ax1, np.mean(_prices(runs[(None, 0)])), "□ memoryless", S.FIRM_A)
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

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 0.4 * len(ceilings) + 1.9))
    ax.grid(False)
    ax.xaxis.grid(True)
    for y, ((c, s0, s1), padj) in enumerate(zip(rows, adj)):
        focus = c >= 11
        col = (S.UP if s1 < s0 else S.DOWN) if focus else S.CONTEXT
        ax.plot([s0, s1], [y, y], color=col, lw=2.6 if focus else 1.8, zorder=2,
                solid_capstyle="round")
        ax.scatter(s0, y, s=44, color="white", edgecolor=S.MUTED, lw=1.3, zorder=3)
        ax.scatter(s1, y, s=50, color=col if focus else S.MUTED, zorder=4)
        lo, hi = sorted([s0, s1])
        txt = S.INK if focus else S.MUTED
        if abs(s1 - s0) < 0.005:      # same value: one label only
            ax.text(hi + 0.025, y, f"{s1:.0%}", ha="left", va="center", fontsize=SMALL, color=txt)
        else:
            ax.text(lo - 0.025, y, f"{lo:.0%}", ha="right", va="center", fontsize=SMALL, color=txt)
            ax.text(hi + 0.025, y, f"{hi:.0%}", ha="left", va="center", fontsize=SMALL, color=txt)
        if padj < 0.05:
            ax.scatter([1.045], [y], marker="*", s=70, color=S.INK, clip_on=False,
                       transform=ax.get_yaxis_transform())    # a marker, so no font needs a star glyph
    # name the two dots once, on the focus row where they are furthest apart
    focus_rows = [i for i, (c, _, _) in enumerate(rows) if c >= 11] or [len(rows) - 1]
    r = max(focus_rows, key=lambda i: abs(rows[i][2] - rows[i][1]))
    _, s0, s1 = rows[r]
    for xv, label, col in [(s0, "without ceiling", S.MUTED), (s1, "with ceiling", S.INK)]:
        ax.annotate(label, xy=(xv, r + 0.12), xytext=(xv, r + 0.48), ha="center", va="bottom",
                    fontsize=SMALL, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=0.6))
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{g[c]:.2f}" for c, _, _ in rows])
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlim(-0.1, 1.1)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("Share of runs settling below the ceiling price")
    ax.set_ylabel("Price ceiling")
    ax.scatter([0.0], [-0.17], marker="*", s=50, color=S.MUTED, clip_on=False, transform=ax.transAxes)
    ax.text(0.02, -0.17, "= significant after correcting for 10 tests (Holm)",
            fontsize=SMALL, color=S.MUTED, va="center", transform=ax.transAxes)
    S.frame(fig, title, subtitle, source, sample, top=0.87, bottom=0.16)
    return fig, rows, adj


# --------------------------------------------------------------------------- Figure 6
def fig_where_settle(bench, runs, settings, title, subtitle, source, sample=False,
                     runs_per_dot=1, binw=0.0129):
    g = bench.grid
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 1.0 * len(settings) + 1.7))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    row_h = 1.0
    for row, c in enumerate(reversed(settings)):
        y0 = row * row_h
        rs = runs[(c, 1)]
        prices = np.sort(_prices(rs))[::runs_per_dot]
        bins = np.round((prices - g[0]) / binw).astype(int)
        counts: dict[int, int] = {}
        for b in bins:
            n = counts.get(b, 0)
            counts[b] = n + 1
            x = g[0] + b * binw
            at = c is not None and abs(x - g[c]) < binw / 2
            ax.scatter(x, y0 + 0.09 + n * 0.072, s=15, color=S.CEIL if at else S.FIRM_A,
                       edgecolor="none", zorder=3)
        ax.axhline(y0, color="#C3C8CF", lw=0.7, zorder=1)
        if c is not None:
            ax.plot([g[c], g[c]], [y0, y0 + 0.82], color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=2)
        ax.text(g[0] - 0.03, y0 + 0.1, "No ceiling" if c is None else f"Ceiling at {g[c]:.2f}",
                ha="right", va="bottom", fontsize=9, color=S.INK)
        ax.text(g[0] - 0.03, y0 + 0.02, f"{len(rs)} runs", ha="right", va="top",
                fontsize=SMALL, color=S.MUTED)
    top = len(settings) * row_h
    for x, col, label, side in [(bench.p_n, S.NASH, "competitive $p_N$", "left"),
                                (bench.p_m, S.MONO, "monopoly $p_M$", "right")]:
        ax.vlines(x, -0.05, top - 0.12, color=col, ls=":", lw=1.1, zorder=0)
        ax.text(x + (0.006 if side == "left" else -0.006), top - 0.1, label, color=col,
                fontsize=NOTE, ha=side, va="bottom")
    ax.set_yticks([])
    ax.set_xlim(g[0] - 0.02, g[-1] + 0.02)
    ax.set_ylim(-0.1, top + 0.15)
    ax.set_xlabel("Market price where each run settles")
    S.frame(fig, title, subtitle, source, sample, top=0.84)
    return fig


# --------------------------------------------------------------------------- Figure 7
def _avg_response(rs, profits, c, delta):
    paths, paid = [], []
    for r in rs:
        if r.cycle_length != 1:
            continue
        for t in impulse.impulse_response(r.greedy, r.cycle, profits, c, 1, delta):
            if t.skipped:
                continue
            paths.append(np.vstack([t.without_cheat[:1], t.with_cheat]))
            paid.append(t.paid_off)
    return np.mean(paths, axis=0), (np.mean(paid) if paid else np.nan), len(paths)


def fig_punishment(bench, runs, profits, settings, delta, title, subtitle, source, sample=False):
    g = bench.grid
    fig, axes = plt.subplots(1, len(settings), figsize=(S.WIDTH_FULL, 3.3), sharey=True)
    fig.subplots_adjust(wspace=0.16)
    t = np.arange(-1, 16)
    resp = {c: _avg_response(runs[(c, 1)], profits, c, delta) for c in settings}
    base = np.interp(resp[None][0], np.arange(len(g)), g) if None in resp else None
    for ax, c in zip(axes, settings):
        avg, paid, n = resp[c]
        p = np.interp(avg, np.arange(len(g)), g)
        if base is not None and c is not None:
            ax.plot(t, base[:, 0], color=S.CONTEXT, lw=1, zorder=1)
            ax.plot(t, base[:, 1], color=S.CONTEXT, lw=1, ls="--", zorder=1)
        ax.plot(t, p[:, 0], color=S.FIRM_A, lw=1.5, marker="o", ms=2.8, zorder=3)
        ax.plot(t, p[:, 1], color=S.FIRM_B, lw=1.5, ls="--", marker="s", ms=2.8, zorder=3)
        ax.axhline(bench.p_n, color=S.NASH, ls=":", lw=1.1)
        if c is not None:
            ax.axhline(g[c], color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1)
        ax.axvline(0, color="#C3C8CF", lw=0.7)
        ax.set_title("No ceiling" if c is None else f"Ceiling at {g[c]:.2f}", fontsize=9.5, pad=16)
        ax.text(0.0, 1.02, f"cut paid off: {paid:.0%} ({n} tests)", transform=ax.transAxes,
                ha="left", va="bottom", fontsize=SMALL, color=S.MUTED)
        ax.set_xticks([0, 5, 10, 15])
    axes[0].set_xlabel("Rounds after the forced cut")
    axes[0].set_ylabel("Price")
    avg0 = np.interp(resp[settings[0]][0], np.arange(len(g)), g)
    axes[0].annotate("forced cut", xy=(0.25, avg0[1, 0]), xytext=(4.2, avg0[1, 0] + 0.025),
                     fontsize=SMALL, color=S.FIRM_A, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.FIRM_A))
    axes[0].annotate("rival punishes", xy=(1.3, avg0[2, 1]), xytext=(4.2, avg0[2, 1] - 0.035),
                     fontsize=SMALL, color=S.INK, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.INK))
    axes[0].text(15, avg0[-1, 0] + 0.025, "Firm A (cuts)", color=S.FIRM_A, fontsize=SMALL,
                 ha="right", va="bottom")
    axes[0].text(15, avg0[-1, 1] - 0.025, "Firm B", color=S.FIRM_B, fontsize=SMALL,
                 ha="right", va="top")
    axes[-1].text(1.03, bench.p_n, "competitive $p_N$", transform=axes[-1].get_yaxis_transform(),
                  color=S.NASH, fontsize=SMALL, va="center")
    axes[0].set_ylim(bench.p_n - 0.07, g[-1] + 0.01)
    S.frame(fig, title, subtitle, source, sample, top=0.7, bottom=0.17)
    return fig
