"""Automatic checks on a drawn figure, run before every figure is saved (analysis/style.save).

Each check enforces a rule from docs/figure-style.md, so a layout problem shows up as a message
instead of having to be spotted by eye:

- no colons anywhere in the figure's text (titles, labels, notes, ticks, source line);
- no text is smaller than the 8 pt minimum;
- no two pieces of text overlap;
- no text sits on a plotted line or marker (gridlines, ticks and frame lines don't count).

`problems(fig)` returns a list of plain-language messages; an empty list means the figure passes.
"""
from __future__ import annotations

import numpy as np
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.lines import Line2D
from matplotlib.text import Text

MIN_SIZE = 8.0          # points; the style guide's smallest text
PAD = 1.0               # pixels two things may share before they count as touching
STEP = 2.0              # pixels between the points sampled along each plotted line


def _label(t: Text) -> str:
    s = " ".join(t.get_text().split())
    return s if len(s) <= 50 else s[:47] + "..."


def _undrawn_tick_labels(fig) -> set:
    """Tick labels matplotlib keeps for ticks outside the visible range; they are never drawn."""
    hidden = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            eps = (hi - lo) * 1e-9
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if not lo - eps <= tick.get_loc() <= hi + eps:
                    hidden.update((tick.label1, tick.label2))
    return hidden


def _visible_texts(fig, renderer) -> list[tuple[Text, object]]:
    """Every drawn, non-empty piece of text with its box in pixels."""
    hidden = _undrawn_tick_labels(fig)
    out = []
    for t in fig.findobj(Text):
        if t in hidden or not t.get_visible() or not t.get_text().strip():
            continue
        try:
            # Text's own method measures only the words; an Annotation's would add its arrow
            bb = Text.get_window_extent(t, renderer)
        except (RuntimeError, ValueError):
            continue
        if bb.width <= 0 or bb.height <= 0:
            continue
        out.append((t, bb))
    return out


GUIDE = "guide"         # gid of faint guide lines (analysis.style.guide), treated like gridlines


def _ignored_lines(fig) -> set:
    """Gridlines, guide lines and tick marks: text may sit over these (drawn behind it)."""
    skip = set()
    for ax in fig.axes:
        skip.update(line for line in ax.get_lines() if line.get_gid() == GUIDE)
        skip.update(ax.get_xgridlines(), ax.get_ygridlines())
        skip.update(ax.xaxis.get_ticklines(), ax.yaxis.get_ticklines())
        skip.update(ax.xaxis.get_ticklines(minor=True), ax.yaxis.get_ticklines(minor=True))
    return skip


def _line_points(line: Line2D) -> np.ndarray:
    """Points in pixels along a plotted line (sampled every STEP pixels) and at its markers."""
    xy = line.get_transform().transform(np.asarray(line.get_xydata(), float))
    xy = xy[np.isfinite(xy).all(axis=1)]
    if len(xy) == 0:
        return xy
    pts = [xy]
    if line.get_linestyle() not in ("None", "none", " ", "") and len(xy) > 1:
        for a, b in zip(xy[:-1], xy[1:]):
            n = int(np.hypot(*(b - a)) // STEP)
            if n > 1:
                pts.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    return np.vstack(pts)


def _inside(bb, pts: np.ndarray) -> bool:
    if len(pts) == 0:
        return False
    return bool(np.any((pts[:, 0] > bb.x0 + PAD) & (pts[:, 0] < bb.x1 - PAD)
                       & (pts[:, 1] > bb.y0 + PAD) & (pts[:, 1] < bb.y1 - PAD)))


def problems(fig) -> list[str]:
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    texts = _visible_texts(fig, renderer)
    out = []

    for t, _ in texts:
        if ":" in t.get_text():
            out.append(f"colon in text '{_label(t)}'")
        if t.get_fontsize() < MIN_SIZE - 1e-6:
            out.append(f"text smaller than {MIN_SIZE:g} pt ({t.get_fontsize():g} pt) '{_label(t)}'")

    for i in range(len(texts)):
        ti, bi = texts[i]
        for j in range(i + 1, len(texts)):
            tj, bj = texts[j]
            if (bi.x0 < bj.x1 - PAD and bj.x0 < bi.x1 - PAD
                    and bi.y0 < bj.y1 - PAD and bj.y0 < bi.y1 - PAD):
                out.append(f"text overlaps text  '{_label(ti)}'  /  '{_label(tj)}'")

    skip = _ignored_lines(fig)
    marks = []
    for ax in fig.axes:
        for line in ax.get_lines():
            if line in skip or not line.get_visible():
                continue
            marks.append(_line_points(line))
        for coll in ax.collections:
            if not coll.get_visible():
                continue
            if isinstance(coll, PathCollection):
                offs = coll.get_offsets()
                if len(offs):
                    marks.append(coll.get_offset_transform().transform(np.asarray(offs, float)))
            elif isinstance(coll, LineCollection):        # vlines / hlines
                for seg in coll.get_segments():
                    seg = coll.get_transform().transform(np.asarray(seg, float))
                    for a, b in zip(seg[:-1], seg[1:]):
                        n = max(int(np.hypot(*(b - a)) // STEP), 2)
                        marks.append(a + (b - a) * np.linspace(0, 1, n)[:, None])
    for t, bb in texts:
        if any(_inside(bb, pts) for pts in marks):
            out.append(f"text sits on a line or marker  '{_label(t)}'")
    return out
