"""Price ceiling by REMOVAL (never clipping).

The 15 grid prices are sorted from lowest to highest, so a ceiling at grid point c
leaves the prices 0, 1, ..., c available and removes everything above. The grid itself
never changes, and no price is ever moved onto the ceiling.

Because the allowed prices are always the first ``n_allowed`` grid points, the agent code
only needs one number per run: ``n_allowed``.
"""
from __future__ import annotations

import numpy as np


def n_allowed(ceiling_index: int | None, m: int) -> int:
    """How many grid prices remain under a ceiling (``None`` = no ceiling)."""
    if ceiling_index is None:
        return m
    if not 0 <= ceiling_index < m:
        raise ValueError(f"ceiling index {ceiling_index} is not a grid point 0..{m - 1}")
    return ceiling_index + 1


def allowed_mask(grid: np.ndarray, ceiling_index: int | None) -> np.ndarray:
    """True for every grid price the agents may still choose."""
    mask = np.zeros(len(grid), dtype=bool)
    mask[: n_allowed(ceiling_index, len(grid))] = True
    return mask


def allowed_prices(grid: np.ndarray, ceiling_index: int | None) -> np.ndarray:
    """The allowed prices themselves (a copy; the grid is not modified)."""
    return grid[allowed_mask(grid, ceiling_index)].copy()


def ceiling_levels(cfg: dict) -> list[int | None]:
    """Ceiling settings from the config: grid points 1-13, then None for no ceiling."""
    levels: list[int | None] = list(cfg["ceiling"]["levels"])
    if cfg["ceiling"].get("include_no_ceiling", True):
        levels.append(None)
    return levels
