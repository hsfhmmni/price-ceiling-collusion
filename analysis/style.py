"""Shared matplotlib style for every figure (docs/figure-style.md).

Rules: the title states the finding; label directly instead of legends; grey for context,
colour for the point; no top/right frame; one annotation at the moment that matters.

Colours: chosen for tritanopia (blue-yellow colour blindness) first and every other vision
type second, from colour-blind-safe candidates, and checked with
`python -m analysis.palette_check`. Every pair that must be told apart also differs by line
style or marker, so colour is never the only cue. The website uses the same hues.

Fonts: Ubuntu, the article's font, for text and for the letters in maths (via matplotlib's
mathtext, e.g. $p_N$, $\\Delta_c$); symbols Ubuntu lacks come from STIX Sans, which ships with
matplotlib. The Ubuntu font files live in `analysis/fonts/` (Ubuntu Font Licence, `UFL.txt`)
and are loaded from there, so every machine (Windows, Colab, Linux) draws the same figures
without installing anything.
"""
from __future__ import annotations

import textwrap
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
CONTEXT = "#C3C8CF"     # cool grey: background series
INK = "#1E2328"         # near-black text
MUTED = "#5B6470"       # secondary text and axes
SHADE = "#F3F0EA"       # warm paper: highlighted zones
GRID = "#E6E8EB"

CEIL_STYLE = (0, (6, 2, 1.5, 2))   # dash-dot, so the ceiling never looks like Firm B's dashes

PALETTE = {
    "Firm A": FIRM_A, "Firm B": FIRM_B, "Competitive": NASH, "Monopoly": MONO,
    "Ceiling": CEIL, "Context": CONTEXT,
    "Ink": INK, "Muted": MUTED, "Shade": SHADE,
}

FIG_DIR = Path(__file__).resolve().parents[1] / "figures"

WIDTH_FULL = 7.0        # inches, full page width
WIDTH_HALF = 3.5


FONT_DIR = Path(__file__).resolve().parent / "fonts"
FONT = "Ubuntu"


def _has_font(name: str) -> bool:
    try:
        font_manager.findfont(name, fallback_to_default=False)
        return True
    except ValueError:
        return False


def _load_fonts() -> bool:
    """Register the bundled Ubuntu files with matplotlib; True if Ubuntu is then available."""
    for path in sorted(FONT_DIR.glob("*.ttf")):
        font_manager.fontManager.addfont(str(path))
    return _has_font(FONT)


HAS_UBUNTU = _load_fonts()


def use() -> None:
    fonts = {
        # Ubuntu text + Ubuntu maths letters; symbols Ubuntu lacks come from STIX Sans.
        # Listing DejaVu Sans as a second family lets matplotlib take single glyphs Ubuntu
        # lacks (such as the ● and □ marker keys) from it.
        "font.family": [FONT, "DejaVu Sans"],
        "font.sans-serif": [FONT, "DejaVu Sans"],
        "mathtext.fontset": "custom",
        "mathtext.rm": FONT,
        "mathtext.it": f"{FONT}:italic",
        "mathtext.bf": f"{FONT}:bold",
        "mathtext.fallback": "stixsans",
    } if HAS_UBUNTU else {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "mathtext.fontset": "dejavusans",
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
    # Long titles and subtitles wrap instead of running past the chart, and the chart moves down
    # by the height of every extra line, so nothing overlaps whatever the text's length.
    H = fig.get_figheight()
    title_lines = textwrap.wrap(title, int(fig.get_figwidth() * 10.5)) or [""]
    sub_lines = textwrap.wrap(subtitle, int(fig.get_figwidth() * 14.5)) or [""]
    title_h = 12.5 * 1.25 / 72 / H                    # one title line, as a share of the figure height
    sub_h = 9.5 * 1.3 / 72 / H
    extra = (len(title_lines) - 1) * title_h + (len(sub_lines) - 1) * sub_h
    fig.subplots_adjust(top=top - extra, **({} if bottom is None else {"bottom": bottom}))
    fig.text(0.01, 0.985, "\n".join(title_lines), ha="left", va="top", fontsize=12.5,
             fontweight="bold", color=INK, linespacing=1.15)
    fig.text(0.01, 0.985 - 0.078 * (3.0 / H) - (len(title_lines) - 1) * title_h, "\n".join(sub_lines),
             ha="left", va="top", fontsize=9.5, color=MUTED, style="italic", linespacing=1.25)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    low = min(ax.get_tightbbox(renderer).y0 for ax in fig.axes)
    y = fig.transFigure.inverted().transform((0, low))[1] - 0.02
    text = ("SAMPLE  ·  " if sample else "") + source
    # 8 pt is the smallest text allowed; long source lines wrap instead of running past the edge
    width = int(fig.get_figwidth() * 17)
    fig.text(0.01, y, textwrap.fill(text, width), ha="left", va="top", fontsize=8, linespacing=1.25,
             color=CEIL if sample else MUTED, fontweight="bold" if sample else "normal")


def guide(ax, x: float) -> None:
    """A faint vertical guide line, drawn behind everything, that leads the eye to an axis label."""
    ax.axvline(x, color=GRID, lw=0.6, zorder=0, gid="guide")


# White (or shaded) backing for a label that sits over a guide line, so the line passes behind it
BACK = dict(boxstyle="square,pad=0.2", fc="white", ec="none")


def ref_line(ax, y: float, label: str, color: str, style=":", x_text: float = 1.005) -> None:
    """Horizontal reference line labelled at the right edge (no legend needed)."""
    ax.axhline(y, color=color, ls=style, lw=1.1, zorder=1)
    ax.text(x_text, y, label, transform=ax.get_yaxis_transform(), color=color,
            fontsize=8.5, va="center", ha="left")


PROBLEMS: dict[str, list[str]] = {}    # figure name -> layout problems found when it was saved


def save(fig, name: str, folder: Path | None = None) -> list[Path]:
    """Save as PNG and PDF, after checking the layout (analysis/figure_check.py)."""
    from analysis import figure_check
    PROBLEMS[name] = figure_check.problems(fig)
    folder = FIG_DIR if folder is None else folder
    folder.mkdir(parents=True, exist_ok=True)
    out = [folder / f"{name}.png", folder / f"{name}.pdf"]
    for p in out:
        fig.savefig(p)
    plt.close(fig)
    return out
