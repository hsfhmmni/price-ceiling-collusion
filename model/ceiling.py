"""Price ceiling by REMOVAL (never clipping).

TODO (25 Nov-4 Dec):
- allowed_mask(grid, ceiling_index): boolean mask; prices above the ceiling are False.
  The grid itself is never changed, and no price is ever moved onto the ceiling.
- ceiling_levels(cfg): grid points 1-13 plus None (no ceiling); see docs/decisions.md.
"""
