"""Article figures 2-7 (docs/analysis-plan.md section 10, docs/figure-style.md).

Each function takes the runs and returns a matplotlib Figure. ``runs`` maps
(ceiling_index or None, memory_k) -> list of model.simulate.RunResult.
Titles are passed in, because a title must state what THESE results show.

Layout rules used throughout: no text sits on a line or a mark; reference labels live in the
right margin; ceilings are labelled by price AND grid number, e.g. "1.85 (11)", to match the
text; every figure is a single chart (a figure with several parts, such as Figure 7, is
saved as separate charts 7a, 7b, ...); the smallest text is 8 pt.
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


def _title_for(title, i: int, fallback: str) -> str:
    """Chart i's title: from a list of titles (one per chart), or the built fallback."""
    return title[i] if isinstance(title, (list, tuple)) else fallback


def chart_name(number: int, key: str, what: str, ceiling) -> str:
    """File name of one chart, e.g. 'fig7b_punishment_ceiling_9' or 'fig3a_one_run_no_ceiling'."""
    where = "no_ceiling" if ceiling is None else f"ceiling_{ceiling}"
    return f"fig{number}{key}_{what}_{where}"


def _spread_margin(ax, items, ylim, gap=0.075):
    """Right-margin labels at their heights, pushed apart just enough that none overlap.

    ``items`` are (y, text, colour) in data units; ``gap`` is the smallest distance between two
    labels as a share of the axis height (one line of 8.5 pt text on a chart about 3 in tall).
    """
    span = ylim[1] - ylim[0]
    items = sorted(items, key=lambda it: it[0])
    ys = [it[0] for it in items]
    for i in range(1, len(ys)):                # push each label up until it clears the one below
        ys[i] = max(ys[i], ys[i - 1] + gap * span)
    shift = max(0.0, ys[-1] - (ylim[1] - 0.02 * span)) if ys else 0.0
    ys = [y - shift for y in ys]               # if that ran off the top, move the stack down
    for i in range(len(ys) - 2, -1, -1):
        ys[i] = min(ys[i], ys[i + 1] - gap * span)
    for y, (_, text, color) in zip(ys, items):
        _margin_label(ax, y, text, color)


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

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.6))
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
    for x, name, col in [(bench.p_n, f"competitive price $p_N$ = {bench.p_n:.3f}", S.NASH),
                         (bench.p_m, f"monopoly price $p_M$ = {bench.p_m:.3f}", S.MONO)]:
        ax.scatter([x], [-0.035], marker="^", s=46, color=col, zorder=4, clip_on=False)
        ax.vlines(x, 1.2, 1.3, color=col, ls=":", lw=1.1, zorder=1)
        ax.text(x, 1.32, name, color=col, ha="center", va="bottom", fontsize=NOTE)
    ax.set_ylim(-0.06, 1.45)
    ax.set_xlim(g[levels[0]] - 0.05, g[levels[-1]] + 0.05)
    ax.set_xticks(g[levels])
    labels = []
    for c in levels:
        sup = f"$^{{{marks[status[c]]}}}$" if status[c] != "ok" else ""
        labels.append(f"{g[c]:.2f}{sup}\n({c})")
    ax.set_xticklabels(labels, fontsize=SMALL, linespacing=1.3)
    ax.tick_params(axis="x", length=0, pad=4)
    ax.set_xlabel("Price ceiling (grid point in brackets)", labelpad=8)
    ax.text(0.0, -0.33, "$^1$ $\\Delta_c$ not applicable    $^2$ $\\Delta_c$ not meaningful    "
            "$^3$ $\\Delta_c$ unreliable    (analysis plan, section 5)",
            transform=ax.transAxes, fontsize=SMALL, color=S.MUTED, ha="left", va="top")
    S.frame(fig, title, subtitle, source, sample, top=0.82, bottom=0.28)
    return fig


# --------------------------------------------------------------------------- Figure 3
def fig_one_run(bench, run_none, run_ceil, ceil_idx, beta, record_every,
                title, subtitle, source, sample=False, smooth=20):
    """Figure 3 as two separate charts: the same seed without a ceiling (3a) and with one (3b).

    Returns [(key, figure), ...]. Both charts share the same axes ranges, so they can be read
    side by side.
    """
    eps10 = np.log(10) / beta                  # round where exploration falls to 10%
    x_max = max(run_none.rounds, run_ceil.rounds) / 1e6 * 1.06
    charts = [("a", run_none, None, "without a ceiling"),
              ("b", run_ceil, ceil_idx, f"with a ceiling at {_ceil_label(bench.grid, ceil_idx)}")]
    out = []
    for i, (key, run, c, words) in enumerate(charts):
        fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 3.8))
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
            ax.text(x[-1], hi_end + 0.012, "Firm A (solid) and Firm B (dashed)",
                    color=S.INK, fontsize=NOTE, ha="right", va="bottom")
        else:
            hi_a = a[-1] >= b[-1]
            ax.text(x[-1] - 0.03, hi_end + 0.015, "Firm A" if hi_a else "Firm B",
                    color=S.FIRM_A if hi_a else S.FIRM_B, fontsize=NOTE, ha="right", va="bottom")
            ax.text(x[-1] - 0.03, lo_end - 0.015, "Firm B" if hi_a else "Firm A",
                    color=S.FIRM_B if hi_a else S.FIRM_A, fontsize=NOTE, ha="right", va="top")
        # mark the moment learning stopped: a dotted drop line from the end of the run, with its
        # note beside it in the empty space above the competitive price
        rx = run.rounds / 1e6
        y_top, y_bot = lo_end - 0.06, bench.p_n + 0.03
        ax.vlines(rx, y_bot, y_top, color=S.MUTED, ls=(0, (1, 2)), lw=0.9, zorder=2)
        ax.text(rx - 0.025, (y_top + y_bot) / 2, f"converged after\n{rx:.2f} million rounds",
                color=S.MUTED, fontsize=SMALL, ha="right", va="center", linespacing=1.1)
        ax.text(eps10 / 2e6, bench.p_n + 0.018, "mostly exploring\n(random prices > 10%)",
                ha="center", va="bottom", fontsize=SMALL, color=S.MUTED, linespacing=1.1)
        ax.set_ylim(bench.grid[0] - 0.02, bench.grid[-1] + 0.02)
        ax.set_xlim(-0.03, x_max)
        ax.set_ylabel("Price")
        ax.set_xlabel("Rounds played (millions)")
        other = "3b, with a ceiling" if c is None else "3a, without a ceiling"
        S.frame(fig, _title_for(title, i, f"{title}, {words}"),
                f"{subtitle}. Figure {other}, starts from the same seed",
                source, sample, top=0.8)
        out.append((key, fig))
    return out


# --------------------------------------------------------------------------- Figure 4
def fig_main_result(cfg, bench, runs, ceilings, title, subtitle, source, sample=False):
    """Figure 4 as two separate charts: average market price (4a) and average profit per firm (4b).

    Returns [(key, figure), ...]. Both charts use the same horizontal layout, so a ceiling sits in
    the same place on each.
    """
    g = bench.grid
    n_c = sum(c is not None for c in ceilings)
    # "none" sits after a gap and a divider, so it does not read as another ceiling level
    xpos = {c: (i if c is not None else n_c - 1 + 1.6) for i, c in enumerate(ceilings)}
    focus = [xpos[c] for c in ceilings if c is not None and c >= 11]
    cx = [xpos[c] for c in ceilings if c is not None]
    cs = [c for c in ceilings if c is not None]
    pimc = [market.ceiling_profit(cfg, c, bench) for c in cs]

    specs = [
        ("a", "Average market price", "Price", [g[c] for c in cs], "price = ceiling ($p = \\bar{p}$)",
         (bench.p_n, "competitive $p_N$"), (bench.p_m, "monopoly $p_M$"),
         lambda rs: _prices(rs), (g[0] - 0.02, g[-1] + 0.09)),
        ("b", "Average profit per firm", "Profit per round", pimc,
         "best profit the ceiling allows, $\\pi_M(\\bar{p})$",
         (bench.pi_n, "competitive $\\pi_N$"), (bench.pi_m, "monopoly $\\pi_M$"),
         lambda rs: np.array([r.avg_profit.mean() for r in rs]),
         (min(bench.pi_n, min(pimc)) - 0.015, bench.pi_m + 0.02)),
    ]
    out = []
    for i, (key, what, ylabel, line, line_name, (y_n, n_name), (y_m, m_name), values, ylim) in enumerate(specs):
        fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 4.4))
        # faint vertical guide lines carry the eye from each point down to its ceiling label
        for c in ceilings:
            S.guide(ax, xpos[c])
        if focus:
            ax.axvspan(min(focus) - 0.45, max(focus) + 0.45, color=S.SHADE, zorder=0)
        if None in ceilings:
            ax.axvline(n_c - 1 + 0.8, color="#C3C8CF", lw=0.8, zorder=1)
        ax.plot(cx, line, color=S.CEIL, ls=S.CEIL_STYLE, lw=1.1, zorder=1)
        ax.axhline(y_n, color=S.NASH, ls=":", lw=1.1, zorder=1)
        ax.axhline(y_m, color=S.MONO, ls=":", lw=1.1, zorder=1)
        margin = [(y_n, n_name, S.NASH), (y_m, m_name, S.MONO)]   # labels for the right margin

        lowest = []          # lowest drawn value at each ceiling, to keep the line's label clear
        for k, marker, face, off in [(1, "o", S.FIRM_A, -0.13), (0, "s", "white", 0.13)]:
            for c in ceilings:
                rs = runs.get((c, k))
                if not rs:
                    continue
                m, lo, hi = metrics.mean_ci95(values(rs))
                ax.errorbar(xpos[c] + off, m, yerr=[[m - lo], [hi - m]], fmt=marker, ms=5.5, mfc=face,
                            mec=S.FIRM_A, mew=1.3, ecolor=S.FIRM_A, elinewidth=1.1, capsize=0, zorder=3)
                if c is not None:
                    lowest.append((xpos[c], min(m, lo)))
                if c is None:
                    margin.append((m, "● with memory" if k == 1 else "□ memoryless", S.FIRM_A))
        _spread_margin(ax, margin, ylim)

        # The red line is named in the empty band between the competitive line and the lowest point
        # on the right half of the chart. A vertical leader rises from the label to the line exactly
        # halfway between two ceilings, where no point is drawn, so neither the label nor its
        # leader touches a point, whatever the results are.
        mid = len(cx) // 2
        right = [y for x, y in lowest if x >= cx[mid] - 0.5] or [min(line)]
        y_text = y_n + 0.45 * (min(right) - y_n)
        j = max(mid, 1) if len(cx) > 1 else 0
        x_lead = (cx[j - 1] + cx[j]) / 2 if len(cx) > 1 else cx[0]
        y_line = (line[j - 1] + line[j]) / 2 if len(cx) > 1 else line[0]
        ax.annotate(line_name, xy=(x_lead, y_line), xytext=(x_lead, y_text),
                    color=S.CEIL, fontsize=NOTE, ha="left", va="top",
                    arrowprops=dict(arrowstyle="-", color=S.CEIL, lw=0.7, shrinkA=0, shrinkB=2,
                                    relpos=(0.0, 1.0)))
        if focus:
            ax.text(np.mean(focus), ylim[1] - 0.005 * (ylim[1] - ylim[0]) / 0.6,
                    "focal-point test zone\n(most runs untouched)", ha="center", va="top",
                    fontsize=SMALL, color=S.MUTED, linespacing=1.1, bbox={**S.BACK, "fc": S.SHADE})
        ax.set_ylabel(ylabel)
        ax.set_ylim(*ylim)
        ax.set_xticks([xpos[c] for c in ceilings])
        ax.set_xticklabels([_ceil_label(g, c, "\n") for c in ceilings], linespacing=1.3)
        ax.set_xlabel("Price ceiling (grid point in brackets)")
        S.frame(fig, _title_for(title, i, f"{what} at each ceiling"), subtitle, source, sample, top=0.82)
        out.append((key, fig))
    return out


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

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 0.56 * len(ceilings) + 2.3))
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
    grey = "Grey rows are ceilings that bind most runs, so a change there is mostly mechanical."
    # the note goes just below the axis label, measured after drawing, so it never meets it
    fig.subplots_adjust(top=0.89, bottom=0.17)
    fig.canvas.draw()
    label_box = ax.xaxis.label.get_window_extent(fig.canvas.get_renderer())
    y_note = ax.transAxes.inverted().transform((0, label_box.y0))[1] - 0.03
    if any(p < 0.05 for p in adj):
        # explain the star only when at least one row carries it
        ax.scatter([0.0], [y_note - 0.012], marker="*", s=50, color=S.MUTED, clip_on=False,
                   transform=ax.transAxes)
        note = (f"marks a ceiling that pulls prices up significantly after correcting for {len(rows)} "
                "tests (Holm).\n" + grey)
        x_note = 0.02
    else:
        note = (f"No ceiling pulls prices up significantly (one-sided test, Holm correction for "
                f"{len(rows)} tests).\n" + grey)
        x_note = 0.0
    ax.text(x_note, y_note, note, fontsize=SMALL, color=S.MUTED, va="top", transform=ax.transAxes,
            linespacing=1.4)
    S.frame(fig, title, subtitle, source, sample, top=0.89, bottom=0.17)
    return fig, rows, adj


# --------------------------------------------------------------------------- Figure 6
def fig_where_settle(bench, runs, settings, title, subtitle, source, sample=False, n_dots=40):
    """Quantile dot plot: each row has n_dots dots, each standing for 1/n_dots of the runs.

    (3) every row has the same number of dots whatever the number of runs, so rows compare
    fairly; (4) dots sit at real prices, rounded only to the nearest half price step.
    """
    g = bench.grid
    half = (g[1] - g[0]) / 2
    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 1.2 * len(settings) + 2.0))
    ax.grid(False)
    # faint vertical guide lines at each labelled price, so a dot's price can be read off
    for x in (1.5, 1.6, 1.7, 1.8, 1.9):
        S.guide(ax, x)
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
            sub = f"{len(rs):,} runs"
        else:
            k = sum(metrics.is_at_ceiling(r.cycle, c) for r in rs)
            sub = f"{len(rs):,} runs, {k:,} ({k / len(rs):.0%}) at the ceiling"
        ax.text(g[0] - 0.03, y0 + 0.1, sub, ha="right", va="top", fontsize=SMALL, color=S.MUTED)
    top = len(settings) * row_h
    for x, col, label, side in [(bench.p_n, S.NASH, "competitive $p_N$", "left"),
                                (bench.p_m, S.MONO, "monopoly $p_M$", "right")]:
        ax.vlines(x, -0.05, top - 0.12, color=col, ls=":", lw=1.1, zorder=0)
        ax.text(x + (0.006 if side == "left" else -0.006), top - 0.1, label, color=col,
                fontsize=NOTE, ha=side, va="bottom", bbox=S.BACK)
    ax.set_yticks([])
    ax.set_xlim(g[0] - 0.02, g[-1] + 0.02)
    ax.set_ylim(-0.1, top + 0.15)
    ax.set_xlabel("Market price where runs settle")
    S.frame(fig, title, subtitle, source, sample, top=0.88)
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
    """Figure 7 as one chart per setting (7a no ceiling, then one per ceiling).

    Prices are shown as the CHANGE from each firm's price before the cut, so the size of the
    punishment can be compared across charts that start at different price levels. Every chart
    uses the same axes ranges, and the charts with a ceiling repeat the no-ceiling response in
    grey. Returns [(key, figure), ...].
    """
    g = bench.grid
    # the "before" point is drawn a little to the left of round 0 so its label has room
    t = np.concatenate([[-4.0], np.arange(0, 16)])
    resp = {c: _avg_response(runs[(c, 1)], profits, c, delta) for c in settings}

    def rel(avg):
        p = np.interp(avg, np.arange(len(g)), g)
        return p - p[0]

    base = rel(resp[None][0]) if None in resp else None
    lo = min(np.min(rel(resp[c][0])) for c in settings)
    letters = "abcdefgh"
    out = []
    for i, c in enumerate(settings):
        fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 3.9))
        avg, _, n_lines = resp[c]
        from analysis.supporting import paid_off
        paid, _, _, n_tests = paid_off(runs[(c, 1)])
        n_steady = sum(r.cycle_length == 1 for r in runs[(c, 1)])
        p = rel(avg)
        if base is not None and c is not None:
            ax.plot(t, base[:, 0], color=S.CONTEXT, lw=1, zorder=1)
            ax.plot(t, base[:, 1], color=S.CONTEXT, lw=1, ls="--", zorder=1)
        ax.axhline(0, color="#9AA1AA", lw=0.8, zorder=1)
        ax.plot(t, p[:, 0], color=S.FIRM_A, lw=1.5, marker="o", ms=3.2, zorder=3)
        ax.plot(t, p[:, 1], color=S.FIRM_B, lw=1.5, ls="--", marker="s", ms=3.2, zorder=3)
        ax.axvline(0, color="#C3C8CF", lw=0.7)
        # each chart names its own lines, in the empty space to the right of the dip
        ax.text(15, 0.015, "Firm A (made to cut)", color=S.FIRM_A, fontsize=NOTE, ha="right",
                va="bottom")
        ax.text(15, -0.045, "Firm B (its rival)", color=S.FIRM_B, fontsize=NOTE, ha="right", va="top")
        if i == 0:
            # the first chart explains how to read them all; the others have grey comparison
            # lines that the pointers would have to cross, so their subtitle carries the words
            ax.annotate("forced cut", xy=(0.3, p[1, 0]), xytext=(6.5, p[1, 0] + 0.02),
                        fontsize=SMALL, color=S.FIRM_A, va="center",
                        arrowprops=dict(arrowstyle="->", lw=0.7, color=S.FIRM_A, shrinkA=2, shrinkB=3))
            ax.annotate("rival punishes", xy=(1.3, p[2, 1]), xytext=(6.5, p[2, 1] - 0.01),
                        fontsize=SMALL, color=S.INK, va="center",
                        arrowprops=dict(arrowstyle="->", lw=0.7, color=S.INK, shrinkA=2, shrinkB=3))
        if base is not None and c is not None:
            ax.text(6.5, lo - 0.025, "grey lines show the response without a ceiling",
                    fontsize=SMALL, color=S.MUTED, va="center")
        ax.text(1.02, 0, "price before\nthe cut", transform=ax.get_yaxis_transform(),
                color=S.MUTED, fontsize=SMALL, va="center", linespacing=1.1)
        ax.set_xticks([-4.0, 0, 5, 10, 15])
        ax.set_xticklabels(["before", "0", "5", "10", "15"])
        ax.set_xlim(-5.0, 16.0)
        ax.set_ylim(lo - 0.05, 0.07)
        ax.set_ylabel("Change in price")
        ax.set_xlabel("Rounds after the forced cut")
        words = "without a ceiling" if c is None else f"with a ceiling at {_ceil_label(g, c)}"
        S.frame(fig, _title_for(title, i, f"{title}, {words}"),
                f"{subtitle}. The cut paid off in {paid:.1%} of all {n_tests:,} tests. The lines average "
                f"the {n_steady:,} of {len(runs[(c, 1)]):,} runs that settle on one steady price",
                source, sample, top=0.8)
        out.append((letters[i], fig))
    return out


# --------------------------------------------------------------------------- Figure 1
def fig_learning_loop(cfg, title, subtitle, source, sample=False):
    """Figure 1: the loop each pricing program repeats, as four boxes joined by arrows.

    A diagram, not data: it shows what one Q-learning program does every round, in plain words,
    and where the price ceiling enters (step 2).
    """
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(S.WIDTH_FULL, 5.1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    w, h = 0.34, 0.26
    boxes = {   # step: (centre x, centre y, heading, body)
        1: (0.21, 0.76, "1  Look at the market",
            "Both firms' prices last round\ntell the program which\nsituation it is in"),
        2: (0.79, 0.76, "2  Choose a price",
            "Usually the best price it knows\nfor this situation, sometimes\na random one, to explore"),
        3: (0.79, 0.22, "3  Earn a profit",
            "Customers choose between\nthe two firms, and each\nfirm makes its profit"),
        4: (0.21, 0.22, "4  Update its table",
            "The score for this situation and\nprice moves a little toward the\nprofit plus what it expects later"),
    }
    for step, (x, y, head, body) in boxes.items():
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.008,rounding_size=0.02",
                                    fc="white", ec=S.FIRM_A, lw=1.2, zorder=2))
        ax.text(x - w / 2 + 0.02, y + h / 2 - 0.035, head, ha="left", va="top", fontsize=9.5,
                fontweight="bold", color=S.INK, zorder=3)
        ax.text(x - w / 2 + 0.02, y + h / 2 - 0.105, body, ha="left", va="top", fontsize=NOTE,
                color=S.MUTED, linespacing=1.3, zorder=3)
    # the ceiling's only role: it takes prices away from step 2
    ax.text(0.79 - w / 2, 0.76 + h / 2 + 0.03, "A price ceiling removes every price\nabove it from this choice",
            ha="left", va="bottom", fontsize=SMALL, color=S.CEIL, linespacing=1.2)
    # arrows round the loop, clockwise
    gap = 0.015
    arrows = [((0.21 + w / 2 + gap, 0.76), (0.79 - w / 2 - gap, 0.76)),
              ((0.79, 0.76 - h / 2 - gap), (0.79, 0.22 + h / 2 + gap)),
              ((0.79 - w / 2 - gap, 0.22), (0.21 + w / 2 + gap, 0.22)),
              ((0.21, 0.22 + h / 2 + gap), (0.21, 0.76 - h / 2 - gap))]
    for start, end in arrows:
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=14, lw=1.4,
                                     color=S.MUTED, zorder=1))
    rounds = cfg["convergence"]["stable_rounds"]
    ax.text(0.5, 0.49, "Repeated every round, by both\nprograms at the same time, until\n"
            f"no best price changes for {rounds:,} rounds",
            ha="center", va="center", fontsize=NOTE, color=S.INK, linespacing=1.35)
    S.frame(fig, title, subtitle, source, sample, top=0.86)
    return fig
