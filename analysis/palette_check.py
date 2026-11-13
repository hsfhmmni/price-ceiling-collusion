"""Check the figure palette for colour-blind readers and draw a swatch sheet.

    python -m analysis.palette_check

Simulates protanopia, deuteranopia and tritanopia (Machado, Oliveira and Fernandes, 2009,
full severity, applied in linear RGB) and measures how different each important pair of
colours stays, as a CIELAB distance (Delta E). Rough guide: above 20 is easy to tell apart,
10-20 noticeable, below 10 risky. Pairs that must be told apart also differ by line style or
marker, so colour is never the only cue.
Output: figures/samples/palette.png
"""
from __future__ import annotations

import itertools

import matplotlib.pyplot as plt
import numpy as np

from analysis import style as S

MACHADO = {
    "protanopia": np.array([[0.152286, 1.052583, -0.204868],
                            [0.114503, 0.786281, 0.099216],
                            [-0.003882, -0.048116, 1.051998]]),
    "deuteranopia": np.array([[0.367322, 0.860646, -0.227968],
                              [0.280085, 0.672501, 0.047413],
                              [-0.011820, 0.042940, 0.968881]]),
    "tritanopia": np.array([[1.255528, -0.076749, -0.178779],
                            [-0.078411, 0.930809, 0.147602],
                            [0.004733, 0.691367, 0.303900]]),
}

PAIRS = [("Firm A", "Firm B"), ("Competitive", "Ceiling"), ("Pulled up", "Pushed down"),
         ("Firm B", "Ceiling"), ("Firm A", "Competitive"), ("Firm A", "Ceiling"),
         ("Firm B", "Competitive"), ("Competitive", "Monopoly"), ("Monopoly", "Context")]


def hex_to_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simulate(rgb, kind):
    if kind == "normal":
        return rgb
    return to_srgb(MACHADO[kind] @ to_linear(rgb))


def lab(rgb):
    lin = to_linear(rgb)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = m @ lin / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def delta_e(a, b):
    return float(np.linalg.norm(lab(a) - lab(b)))


def main() -> None:
    roles = S.PALETTE
    kinds = ["normal", "protanopia", "deuteranopia", "tritanopia"]
    print(f"{'pair':28s}" + "".join(f"{k:>14s}" for k in kinds))
    worst = 999.0
    for a, b in PAIRS:
        row = [delta_e(simulate(hex_to_rgb(roles[a]), k), simulate(hex_to_rgb(roles[b]), k)) for k in kinds]
        worst = min(worst, min(row))
        print(f"{a + ' / ' + b:28s}" + "".join(f"{v:14.1f}" for v in row))
    print(f"Smallest difference in any vision type: {worst:.1f}")

    S.use()
    fig, axes = plt.subplots(len(kinds), 1, figsize=(S.WIDTH_FULL, 3.6))
    for ax, kind in zip(axes, kinds):
        ax.set_axis_off()
        for i, (name, hx) in enumerate(roles.items()):
            ax.add_patch(plt.Rectangle((i, 0), 0.9, 0.9, color=simulate(hex_to_rgb(hx), kind)))
            if kind == "normal":
                ax.text(i + 0.45, 1.05, name.replace(" ", "\n"), ha="center", va="bottom",
                        fontsize=7, color=S.INK, linespacing=1.0)
        ax.text(-0.15, 0.45, kind.capitalize(), ha="right", va="center", fontsize=8, color=S.INK)
        ax.set_xlim(-2.2, len(roles))
        ax.set_ylim(0, 1.5)
    S.frame(fig, "Figure colours as seen with each type of colour vision",
            "Simulated with Machado et al. (2009); every pair that must be told apart also differs by line style",
            "Palette chosen for tritanopia first, then all vision types, from Tol, Okabe-Ito and IBM colour-blind-safe colours.",
            top=0.82)
    out = S.save(fig, "palette", S.FIG_DIR / "samples")
    print("Saved", out[0])


if __name__ == "__main__":
    main()
