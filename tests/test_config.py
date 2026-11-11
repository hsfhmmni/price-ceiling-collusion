"""Checks that config/baseline.yaml loads and holds the settings from Calvano et al. (2020)."""
from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parents[1] / "config" / "baseline.yaml"


def load():
    with open(CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_market_settings():
    m = load()["market"]
    assert m["n_firms"] == 2
    assert m["marginal_cost"] == 1.0
    assert m["quality"] == 2.0
    assert m["outside_quality"] == 0.0
    assert m["mu"] == 0.25


def test_agent_settings():
    cfg = load()
    assert cfg["price_grid"]["m"] == 15
    assert cfg["price_grid"]["xi"] == 0.1
    a = cfg["agents"]
    assert a["memory_k"] == 1
    assert a["alpha"] == 0.15
    assert a["delta"] == 0.95
    assert a["beta"] == 4.0e-6


def test_ceiling_levels_are_valid_grid_points():
    cfg = load()
    m = cfg["price_grid"]["m"]
    levels = cfg["ceiling"]["levels"]
    assert levels == list(range(1, 14))  # grid points 1-13, see docs/decisions.md
    assert all(0 <= i < m for i in levels)
