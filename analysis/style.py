"""Shared matplotlib style for every figure (docs/figure-style.md).

Rules: the title states the finding; label directly instead of legends; grey for context,
colour for the point; no top/right frame; one annotation at the moment that matters.
Colours follow the Okabe-Ito colour-blind-safe palette and match the website.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

FIRM_A = "#0072B2"      # blue, solid line, circle
FIRM_B = "#E69F00"      # orange, dashed line, square
NASH = "#009E73"        # green, competitive price
MONO = "#7F7F7F"        # grey, monopoly price
CEIL = "#D55E00"        # vermillion, ceiling
UP = "#009E73"          # prices pulled up (share below the ceiling fell)
DOWN = "#D55E00"        # prices pushed down (share below rose)
CONTEXT = "#C8C8C8"     # background / context
INK = "#222222"
MUTED = "#666666"
SHADE = "#F2F2F2"

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"

WIDTH_FULL = 7.0        # inches, full page width
WIDTH_HALF = 3.5


def use() -> None:
    mpl.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.titlesize": 9,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 8.5,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": "#999999",
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": "#E8E8E8",
        "grid.linewidth": 0.6,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.major.size": 3,
        "ytick.major.size": 0,
        "legend.frameon": False,
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
    })


def frame(fig, title: str, subtitle: str, source: str, sample: bool = False,
          top: float = 0.80, bottom: float | None = None) -> None:
    """Title (the finding), subtitle (what was run) and source line, outside the axes.

    The source line sits below everything: the figure is drawn, the lowest point of all
    axes and their labels is measured, and the line is placed just under it.
    """
    fig.subplots_adjust(top=top, **({} if bottom is None else {"bottom": bottom}))
    fig.text(0.01, 0.985, title, ha="left", va="top", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.985 - 0.075 * (3.0 / fig.get_figheight()), subtitle,
             ha="left", va="top", fontsize=8.5, color=MUTED)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    low = min(ax.get_tightbbox(renderer).y0 for ax in fig.axes)
    y = fig.transFigure.inverted().transform((0, low))[1] - 0.02
    text = ("SAMPLE  ·  " if sample else "") + source
    fig.text(0.01, y, text, ha="left", va="top", fontsize=7,
             color=CEIL if sample else MUTED, fontweight="bold" if sample else "normal")


def ref_line(ax, y: float, label: str, color: str, style: str = ":", x_text: float = 1.005) -> None:
    """Horizontal reference line labelled at the right edge (no legend needed)."""
    ax.axhline(y, color=color, ls=style, lw=1, zorder=1)
    ax.text(x_text, y, label, transform=ax.get_yaxis_transform(), color=color,
            fontsize=7.5, va="center", ha="left")


def save(fig, name: str, folder: Path | None = None) -> list[Path]:
    folder = FIG_DIR if folder is None else folder
    folder.mkdir(parents=True, exist_ok=True)
    out = [folder / f"{name}.png", folder / f"{name}.pdf"]
    for p in out:
        fig.savefig(p)
    plt.close(fig)
    return out
