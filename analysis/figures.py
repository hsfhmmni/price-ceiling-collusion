"""Article figures 2-7 (docs/analysis-plan.md section 10, docs/figure-style.md).

Each function takes the runs and returns a matplotlib Figure. ``runs`` maps
(ceiling_index or None, memory_k) -> list of model.simulate.RunResult.
Titles are passed in, because a title must state what THESE results show.

Layout rules used throughout: no text sits on a line or a mark; reference labels live in the
right margin; ceilings are labelled by price AND grid number, e.g. "1.85 (11)", to match the
text; multi-panel figures have panel letters; the smallest text is 8 pt.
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


def _ceil_label(grid, c, sep=" "):
    """'1.85 (11)': price and grid number, so figures match the text."""
    return "none" if c is None else f"{grid[c]:.2f}{sep}({c})"


def _margin_label(ax, y, text, color):
    """A label in the right margin at height y (data units), like the reference-line labels."""
    ax.text(1.008, y, text, transform=ax.get_yaxis_transform(), color=color,
            fontsize=NOTE, va="center", ha="left")


# --------------------------------------------------------------------------- Figure 2
def fig_price_line(cfg, bench, baseline_runs, title, subtitle, source, sample=False):
    g = bench.grid
    cycles = [r.cycle for r in baseline_runs]
    levels = cfg["ceiling"]["levels"]
    share = {c: metrics.binding_share(cycles, c) for c in levels}
    status = {c: market.delta_c_status(cfg, c, bench) for c in levels}
    marks = {"not applicable": "1", "not meaningful": "2", "unreliable": "3"}

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 3.9))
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
    ax.scatter(g[levels], np.zeros(len(levels)), s=10, color=S.MUTED, zorder=3)
    ax.hlines(0, g[levels[0]] - 0.03, g[levels[-1]] + 0.03, color="#9AA1AA", lw=0.8, zorder=1)
    # p_N and p_M: a triangle on the price line plus a label above the lollipops
    for x, name, col in [(bench.p_n, f"competitive price $p_N$ = {bench.p_n:.2f}", S.NASH),
                         (bench.p_m, f"monopoly price $p_M$ = {bench.p_m:.2f}", S.MONO)]:
        ax.scatter([x], [-0.035], marker="^", s=46, color=col, zorder=4, clip_on=False)
        ax.vlines(x, 1.12, 1.2, color=col, ls=":", lw=1.1, zorder=1)
        ax.text(x, 1.22, name, color=col, ha="center", va="bottom", fontsize=NOTE)
    ax.set_ylim(-0.06, 1.33)
    ax.set_xlim(g[levels[0]] - 0.05, g[levels[-1]] + 0.05)
    ax.set_xticks(g[levels])
    labels = []
    for c in levels:
        sup = f"$^{{{marks[status[c]]}}}$" if status[c] != "ok" else ""
        labels.append(f"{g[c]:.2f}{sup}\n({c})")
    ax.set_xticklabels(labels, fontsize=SMALL, linespacing=1.3)
    ax.tick_params(axis="x", length=0, pad=4)
    ax.set_xlabel("Price ceiling (grid point in brackets)", labelpad=8)
    ax.text(0.0, -0.36, "$^1$ $\\Delta_c$ not applicable    $^2$ $\\Delta_c$ not meaningful    "
            "$^3$ $\\Delta_c$ unreliable    (analysis plan, section 5)",
            transform=ax.transAxes, fontsize=SMALL, color=S.MUTED, ha="left", va="top")
    S.frame(fig, title, subtitle, source, sample, top=0.8, bottom=0.3)
    return fig


# --------------------------------------------------------------------------- Figure 3
def fig_one_run(bench, run_none, run_ceil, ceil_idx, beta, record_every,
                title, subtitle, source, sample=False, smooth=20):
    fig, axes = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 5.0), sharex=True)
    fig.subplots_adjust(hspace=0.42)
    eps10 = np.log(10) / beta                  # round where exploration falls to 10%
    panels = [(axes[0], run_none, "(a) No ceiling", None),
              (axes[1], run_ceil, f"(b) Ceiling at {_ceil_label(bench.grid, ceil_idx)}", ceil_idx)]
    for ax, run, name, c in panels:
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
        lo_end, hi_end = min(a[-1], b[-1]), max(a[-1], b[-1])
        if abs(a[-1] - b[-1]) < 0.02:      # the two lines end together: one shared label
            ax.text(x[-1], hi_end + 0.01, "Firm A (solid) and Firm B (dashed)",
                    color=S.INK, fontsize=NOTE, ha="right", va="bottom")
        else:
            hi_a = a[-1] >= b[-1]
            ax.text(x[-1] - 0.03, hi_end + 0.015, "Firm A" if hi_a else "Firm B",
                    color=S.FIRM_A if hi_a else S.FIRM_B, fontsize=NOTE, ha="right", va="bottom")
            ax.text(x[-1] - 0.03, lo_end - 0.015, "Firm B" if hi_a else "Firm A",
                    color=S.FIRM_B if hi_a else S.FIRM_A, fontsize=NOTE, ha="right", va="top")
        # (8) mark the moment learning stopped: a dotted drop line from the end of the run,
        # with its note beside it in the empty space above the competitive price
        rx = run.rounds / 1e6
        y_top, y_bot = lo_end - 0.06, bench.p_n + 0.03
        ax.vlines(rx, y_bot, y_top, color=S.MUTED, ls=(0, (1, 2)), lw=0.9, zorder=2)
        ax.text(rx - 0.025, (y_top + y_bot) / 2, f"converged after\n{rx:.2f} M rounds", color=S.MUTED,
                fontsize=SMALL, ha="right", va="center", linespacing=1.1)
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
    n_c = sum(c is not None for c in ceilings)
    # (6) "none" sits after a gap and a divider, so it does not read as another ceiling level
    xpos = {c: (i if c is not None else n_c - 1 + 1.6) for i, c in enumerate(ceilings)}
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(S.WIDTH_FULL, 5.6), sharex=True,
                                   gridspec_kw=dict(height_ratios=[1.3, 1]))
    fig.subplots_adjust(hspace=0.22)
    focus = [xpos[c] for c in ceilings if c is not None and c >= 11]
    for ax in (ax1, ax2):
        if focus:
            ax.axvspan(min(focus) - 0.45, max(focus) + 0.45, color=S.SHADE, zorder=0)
        if None in ceilings:
            ax.axvline(n_c - 1 + 0.8, color="#C3C8CF", lw=0.8, zorder=1)

    cx = [xpos[c] for c in ceilings if c is not None]
    cs = [c for c in ceilings if c is not None]
    # (a) price
    ax1.plot(cx, [g[c] for c in cs], color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=1)
    ax1.text(cx[0] + 0.15, g[cs[0]] - 0.035, "price = ceiling ($p = \\bar{p}$)",
             color=S.CEIL, fontsize=NOTE, va="top")
    S.ref_line(ax1, bench.p_n, "competitive $p_N$", S.NASH)
    S.ref_line(ax1, bench.p_m, "monopoly $p_M$", S.MONO)
    # (b) profit per firm, with the best profit each ceiling allows
    pimc = [market.ceiling_profit(cfg, c, bench) for c in cs]
    ax2.plot(cx, pimc, color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=1)
    ax2.text(cx[0] + 0.15, pimc[0] - 0.006, "best profit the ceiling allows, $\\pi_M(\\bar{p})$",
             color=S.CEIL, fontsize=NOTE, va="top")
    S.ref_line(ax2, bench.pi_n, "competitive $\\pi_N$", S.NASH)
    S.ref_line(ax2, bench.pi_m, "monopoly $\\pi_M$", S.MONO)

    for k, marker, face, off in [(1, "o", S.FIRM_A, -0.13), (0, "s", "white", 0.13)]:
        for c in ceilings:
            rs = runs.get((c, k))
            if not rs:
                continue
            x = xpos[c] + off
            for ax, vals in [(ax1, _prices(rs)), (ax2, np.array([r.avg_profit.mean() for r in rs]))]:
                m, lo, hi = metrics.mean_ci95(vals)
                ax.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt=marker, ms=5.5, mfc=face,
                            mec=S.FIRM_A, mew=1.3, ecolor=S.FIRM_A, elinewidth=1.1, capsize=0, zorder=3)
    ax1.set_title("(a) Average market price", fontsize=9.5, pad=6)
    ax2.set_title("(b) Average profit per firm", fontsize=9.5, pad=6)
    ax1.set_ylabel("Price")
    ax2.set_ylabel("Profit per round")
    ax1.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.09)
    ax2.set_ylim(min(bench.pi_n, min(pimc)) - 0.015, bench.pi_m + 0.015)
    ax2.set_xticks([xpos[c] for c in ceilings])
    ax2.set_xticklabels([_ceil_label(g, c, "\n") for c in ceilings], linespacing=1.3)
    ax2.set_xlabel("Price ceiling (grid point in brackets)")
    if focus:
        ax1.text(np.mean(focus), bench.grid[-1] + 0.085, "focal-point test zone:\nmost runs untouched",
                 ha="center", va="top", fontsize=SMALL, color=S.MUTED, linespacing=1.1)
    if (None, 1) in runs:
        _margin_label(ax1, np.mean(_prices(runs[(None, 1)])) - 0.012, "● with memory", S.FIRM_A)
    if (None, 0) in runs:
        _margin_label(ax1, np.mean(_prices(runs[(None, 0)])) + 0.012, "□ memoryless", S.FIRM_A)
    S.frame(fig, title, subtitle, source, sample, top=0.85)
    return fig


# --------------------------------------------------------------------------- Figure 5
def fig_focal_test(bench, runs, ceilings, title, subtitle, source, sample=False):
    g = bench.grid
    base = runs[(None, 1)]
    base_cycles = [r.cycle for r in base]
    rows, pvals = [], []
    for c in ceilings:
        X = g[c]
        k0 = sum(metrics.is_below(r.cycle_prices, X) for r in base)
        rs = runs[(c, 1)]
        k1 = sum(metrics.is_below(r.cycle_prices, X) for r in rs)
        _, p = metrics.two_proportion_test(k1, len(rs), k0, len(base), "less")
        rows.append((c, k0 / len(base), k1 / len(rs), metrics.binding_share(base_cycles, c)))
        pvals.append(p)
    adj = metrics.holm(pvals)

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 0.46 * len(ceilings) + 1.9))
    ax.grid(False)
    ax.xaxis.grid(True)
    for y, ((c, s0, s1, _), padj) in enumerate(zip(rows, adj)):
        focus = c >= 11
        # (2) mechanical rows (the ceiling binds most runs) are thin and pale
        col, lw, txt = (S.INK, 2.0, S.INK) if focus else ("#CDD1D6", 1.1, "#8A929C")
        # (1) direction is shown by the arrowhead, not by colour
        if abs(s1 - s0) >= 0.005:
            ax.annotate("", xy=(s1, y), xytext=(s0, y), zorder=2,
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=11 if focus else 8,
                                        shrinkA=4, shrinkB=4))
        ax.scatter(s0, y, s=42 if focus else 26, color="white", edgecolor=txt, lw=1.2, zorder=3)
        ax.scatter(s1, y, s=46 if focus else 26, color=col if focus else txt, zorder=4)
        lo, hi = sorted([s0, s1])
        if abs(s1 - s0) < 0.005:
            ax.text(hi + 0.025, y, f"{s1:.0%}", ha="left", va="center", fontsize=SMALL, color=txt)
            word = "no change"
        else:
            ax.text(lo - 0.025, y, f"{lo:.0%}", ha="right", va="center", fontsize=SMALL, color=txt)
            ax.text(hi + 0.025, y, f"{hi:.0%}", ha="left", va="center", fontsize=SMALL, color=txt)
            word = "pulled up" if s1 < s0 else "pushed down"
        ax.text(1.035, y, word, transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=SMALL, color=txt, fontweight="bold" if focus else "normal")
        if padj < 0.05:
            ax.scatter([1.02], [y], marker="*", s=60, color=S.INK, clip_on=False,
                       transform=ax.get_yaxis_transform())
    # name the two dots once, on the focus row where they are furthest apart
    focus_rows = [i for i, r in enumerate(rows) if r[0] >= 11] or [len(rows) - 1]
    r = max(focus_rows, key=lambda i: abs(rows[i][2] - rows[i][1]))
    _, s0, s1, _ = rows[r]
    for xv, label, col in [(s0, "without ceiling", S.MUTED), (s1, "with ceiling", S.INK)]:
        ax.annotate(label, xy=(xv, r + 0.12), xytext=(xv, r + 0.5), ha="center", va="bottom",
                    fontsize=SMALL, color=col, arrowprops=dict(arrowstyle="-", color=col, lw=0.6))
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{g[c]:.2f} ({c})\nbinds {b:.0%}" for c, _, _, b in rows],
                       fontsize=SMALL, linespacing=1.2)
    for lbl, (c, *_rest) in zip(ax.get_yticklabels(), rows):
        lbl.set_color(S.INK if c >= 11 else "#8A929C")
    ax.set_ylim(-0.6, len(rows) - 0.25)
    ax.set_xlim(-0.1, 1.1)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    ax.set_xlabel("Share of runs ending below the ceiling price")
    ax.set_ylabel("Price ceiling (grid point)")
    ax.scatter([0.0], [-0.13], marker="*", s=50, color=S.MUTED, clip_on=False, transform=ax.transAxes)
    ax.text(0.02, -0.13, f"= significant after correcting for {len(rows)} tests (Holm).   "
            "Grey rows: the ceiling binds most runs, so a change there is mostly mechanical.",
            fontsize=SMALL, color=S.MUTED, va="center", transform=ax.transAxes)
    S.frame(fig, title, subtitle, source, sample, top=0.88, bottom=0.14)
    return fig, rows, adj


# --------------------------------------------------------------------------- Figure 6
def fig_where_settle(bench, runs, settings, title, subtitle, source, sample=False, n_dots=40):
    """Quantile dot plot: each row has n_dots dots, each standing for 1/n_dots of the runs.

    (3) every row has the same number of dots whatever the number of runs, so rows compare
    fairly; (4) dots sit at real prices, rounded only to the nearest half price step.
    """
    g = bench.grid
    half = (g[1] - g[0]) / 2
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 1.05 * len(settings) + 1.8))
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    row_h = 1.0
    for row, c in enumerate(reversed(settings)):
        y0 = row * row_h
        rs = runs[(c, 1)]
        prices = _prices(rs)
        q = np.quantile(prices, (np.arange(n_dots) + 0.5) / n_dots, method="inverted_cdf")
        xs = g[0] + np.round((q - g[0]) / half) * half
        counts: dict[float, int] = {}
        for x in xs:
            key = round(float(x), 6)
            n = counts.get(key, 0)
            counts[key] = n + 1
            at = c is not None and abs(x - g[c]) < half / 2
            ax.scatter(x, y0 + 0.09 + n * 0.068, s=15, color=S.CEIL if at else S.FIRM_A,
                       edgecolor="none", zorder=3)
        ax.axhline(y0, color="#C3C8CF", lw=0.7, zorder=1)
        if c is not None:
            ax.plot([g[c], g[c]], [y0, y0 + 0.82], color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=2)
        name = "No ceiling" if c is None else f"Ceiling {_ceil_label(g, c)}"
        ax.text(g[0] - 0.03, y0 + 0.12, name, ha="right", va="bottom", fontsize=9, color=S.INK)
        if c is None:
            sub = f"{len(rs)} runs"
        else:
            k = sum(metrics.is_at_ceiling(r.cycle, c) for r in rs)
            sub = f"{len(rs)} runs · at ceiling: {k} ({k / len(rs):.0%})"
        ax.text(g[0] - 0.03, y0 + 0.1, sub, ha="right", va="top", fontsize=SMALL, color=S.MUTED)
    top = len(settings) * row_h
    for x, col, label, side in [(bench.p_n, S.NASH, "competitive $p_N$", "left"),
                                (bench.p_m, S.MONO, "monopoly $p_M$", "right")]:
        ax.vlines(x, -0.05, top - 0.12, color=col, ls=":", lw=1.1, zorder=0)
        ax.text(x + (0.006 if side == "left" else -0.006), top - 0.1, label, color=col,
                fontsize=NOTE, ha=side, va="bottom")
    ax.set_yticks([])
    ax.set_xlim(g[0] - 0.02, g[-1] + 0.02)
    ax.set_ylim(-0.1, top + 0.15)
    ax.set_xlabel("Market price where runs settle")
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
    """(7) prices are shown as the CHANGE from each firm's price before the cut, so the size of
    the punishment can be compared across panels that start at different price levels."""
    g = bench.grid
    fig, axes = plt.subplots(1, len(settings), figsize=(S.WIDTH_FULL, 3.4), sharey=True)
    fig.subplots_adjust(wspace=0.16)
    # the "before" point is drawn a little to the left of round 0 so its label has room
    t = np.concatenate([[-3.5], np.arange(0, 16)])
    resp = {c: _avg_response(runs[(c, 1)], profits, c, delta) for c in settings}

    def rel(avg):
        p = np.interp(avg, np.arange(len(g)), g)
        return p - p[0]

    base = rel(resp[None][0]) if None in resp else None
    letters = "abcdefgh"
    for i, (ax, c) in enumerate(zip(axes, settings)):
        avg, paid, n = resp[c]
        p = rel(avg)
        if base is not None and c is not None:
            ax.plot(t, base[:, 0], color=S.CONTEXT, lw=1, zorder=1)
            ax.plot(t, base[:, 1], color=S.CONTEXT, lw=1, ls="--", zorder=1)
        ax.axhline(0, color="#9AA1AA", lw=0.8, zorder=1)
        ax.plot(t, p[:, 0], color=S.FIRM_A, lw=1.5, marker="o", ms=2.8, zorder=3)
        ax.plot(t, p[:, 1], color=S.FIRM_B, lw=1.5, ls="--", marker="s", ms=2.8, zorder=3)
        ax.axvline(0, color="#C3C8CF", lw=0.7)
        name = "No ceiling" if c is None else f"Ceiling {_ceil_label(g, c)}"
        ax.set_title(f"({letters[i]}) {name}", fontsize=9.5, pad=16)
        ax.text(0.0, 1.02, f"cut paid off: {paid:.0%} ({n} tests)", transform=ax.transAxes,
                ha="left", va="bottom", fontsize=SMALL, color=S.MUTED)
        ax.set_xticks([-3.5, 0, 5, 10, 15])
        ax.set_xticklabels(["before", "0", "5", "10", "15"], fontsize=SMALL)
    axes[0].set_xlabel("Rounds after the forced cut")
    axes[0].set_ylabel("Change in price")
    a0 = rel(resp[settings[0]][0])
    axes[0].annotate("forced cut", xy=(0.25, a0[1, 0]), xytext=(4.2, a0[1, 0] + 0.04),
                     fontsize=SMALL, color=S.FIRM_A, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.FIRM_A))
    axes[0].annotate("rival punishes", xy=(1.3, a0[2, 1]), xytext=(4.2, a0[2, 1] - 0.03),
                     fontsize=SMALL, color=S.INK, va="center",
                     arrowprops=dict(arrowstyle="->", lw=0.7, color=S.INK))
    axes[0].text(15, 0.012, "Firm A (cuts)", color=S.FIRM_A, fontsize=SMALL, ha="right", va="bottom")
    axes[0].text(15, -0.035, "Firm B", color=S.FIRM_B, fontsize=SMALL, ha="right", va="top")
    axes[-1].text(1.03, 0, "price before\nthe cut", transform=axes[-1].get_yaxis_transform(),
                  color=S.MUTED, fontsize=SMALL, va="center", linespacing=1.1)
    lo = min(np.min(rel(resp[c][0])) for c in settings)
    axes[0].set_ylim(lo - 0.05, 0.06)
    S.frame(fig, title, subtitle, source, sample, top=0.7, bottom=0.17)
    return fig
