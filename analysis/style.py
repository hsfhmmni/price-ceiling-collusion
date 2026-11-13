"""Shared matplotlib style for every figure (docs/figure-style.md).

Rules: the title states the finding; label directly instead of legends; grey for context,
colour for the point; no top/right frame; one annotation at the moment that matters.

Colours: chosen for tritanopia (blue-yellow colour blindness) first and every other vision
type second, from colour-blind-safe candidates, and checked with
`python -m analysis.palette_check`. Every pair that must be told apart also differs by line
style or marker, so colour is never the only cue. The website uses the same hues.

Fonts: Cambria for text and Cambria-style maths (via matplotlib's mathtext, e.g. $p_N$,
$\\Delta_c$) when Cambria is installed (Windows, Office). Elsewhere (Kaggle, Colab, Linux)
it falls back to STIX, a free Times-like maths font bundled with matplotlib, so figures still
draw correctly. Cambria is a Microsoft font and is not shipped with this repository.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------- colours
# Chosen by searching ~30 colour-blind-safe candidates (Tol, Okabe-Ito, IBM) for the set that
# stays most distinct under TRITANOPIA first, then under every vision type (13 Nov 2026).
FIRM_A = "#648FFF"      # blue (IBM): solid line, circles
FIRM_B = "#CC79A7"      # rose (Okabe-Ito reddish purple): dashed line, squares
NASH = "#332288"        # indigo (Tol): competitive price, dotted
MONO = "#6E7B8B"        # slate: monopoly price, dotted
CEIL = "#CC3311"        # red (Tol): ceiling, dash-dot
UP = NASH               # prices pulled up (share below the ceiling fell)
DOWN = CEIL             # prices pushed down (share below rose)
CONTEXT = "#C3C8CF"     # cool grey: background series
INK = "#1E2328"         # near-black text
MUTED = "#5B6470"       # secondary text and axes
SHADE = "#F3F0EA"       # warm paper: highlighted zones
GRID = "#E6E8EB"

CEIL_STYLE = (0, (6, 2, 1.5, 2))   # dash-dot, so the ceiling never looks like Firm B's dashes

PALETTE = {
    "Firm A": FIRM_A, "Firm B": FIRM_B, "Competitive": NASH, "Monopoly": MONO,
    "Ceiling": CEIL, "Pulled up": UP, "Pushed down": DOWN, "Context": CONTEXT,
    "Ink": INK, "Muted": MUTED, "Shade": SHADE,
}

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"

WIDTH_FULL = 7.0        # inches, full page width
WIDTH_HALF = 3.5


def _has_font(name: str) -> bool:
    try:
        font_manager.findfont(name, fallback_to_default=False)
        return True
    except ValueError:
        return False


HAS_CAMBRIA = _has_font("Cambria")


def use() -> None:
    fonts = {
        # Cambria text + Cambria maths letters; symbols Cambria lacks come from STIX
        "font.family": "serif",
        "font.serif": ["Cambria", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "custom",
        "mathtext.rm": "Cambria",
        "mathtext.it": "Cambria:italic",
        "mathtext.bf": "Cambria:bold",
        "mathtext.fallback": "stix",
    } if HAS_CAMBRIA else {
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
    }
    mpl.rcParams.update({
        **fonts,
        "font.size": 9,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlecolor": INK,
        "axes.labelsize": 9,
        "axes.labelcolor": MUTED,
        "axes.edgecolor": "#9AA1AA",
        "axes.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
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
        "pdf.fonttype": 42,          # embed real fonts in PDFs, so text stays editable
    })


def frame(fig, title: str, subtitle: str, source: str, sample: bool = False,
          top: float = 0.80, bottom: float | None = None) -> None:
    """Title (the finding), subtitle (what was run) and source line, outside the axes.

    The source line sits below everything: the figure is drawn, the lowest point of all
    axes and their labels is measured, and the line is placed just under it.
    """
    fig.subplots_adjust(top=top, **({} if bottom is None else {"bottom": bottom}))
    fig.text(0.01, 0.985, title, ha="left", va="top", fontsize=12.5, fontweight="bold", color=INK)
    fig.text(0.01, 0.985 - 0.078 * (3.0 / fig.get_figheight()), subtitle,
             ha="left", va="top", fontsize=9.5, color=MUTED, style="italic")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    low = min(ax.get_tightbbox(renderer).y0 for ax in fig.axes)
    y = fig.transFigure.inverted().transform((0, low))[1] - 0.02
    text = ("SAMPLE  ·  " if sample else "") + source
    fig.text(0.01, y, text, ha="left", va="top", fontsize=7.5,
             color=CEIL if sample else MUTED, fontweight="bold" if sample else "normal")


def ref_line(ax, y: float, label: str, color: str, style=":", x_text: float = 1.005) -> None:
    """Horizontal reference line labelled at the right edge (no legend needed)."""
    ax.axhline(y, color=color, ls=style, lw=1.1, zorder=1)
    ax.text(x_text, y, label, transform=ax.get_yaxis_transform(), color=color,
            fontsize=8.5, va="center", ha="left")


def save(fig, name: str, folder: Path | None = None) -> list[Path]:
    folder = FIG_DIR if folder is None else folder
    folder.mkdir(parents=True, exist_ok=True)
    out = [folder / f"{name}.png", folder / f"{name}.pdf"]
    for p in out:
        fig.savefig(p)
    plt.close(fig)
    return out
