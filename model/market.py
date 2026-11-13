"""Market model: logit demand, profit, price grid, Nash and monopoly prices.

Plain-words summary
-------------------
* Each round both firms post a price. Customers choose firm 1, firm 2, or buy
  nothing. Logit demand gives each option a "pull" of exp((quality - price) / mu);
  a firm's share of customers is its pull divided by the total pull.
* A firm's profit per round is (price - cost) x share.
* The competitive (Bertrand-Nash) price p_N is where neither firm can earn more
  by changing its own price alone.
* The monopoly price p_M is the single price that gives the two firms the most
  profit in total, as if one company owned both.
* The agents choose from 15 equally spaced prices that stretch a little below
  p_N and a little above p_M.

Every number comes from config/baseline.yaml; nothing is hard-coded here.
Run ``python -m model.market`` to print the benchmarks and the ceiling table.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import brentq, minimize_scalar

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config" / "baseline.yaml"


# --------------------------------------------------------------------------- config
def load_config(path: str | Path | None = None) -> dict:
    """Read the settings file (config/baseline.yaml by default)."""
    with open(path or DEFAULT_CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _market(cfg: dict) -> tuple[int, float, float, float, float]:
    m = cfg["market"]
    return m["n_firms"], m["marginal_cost"], m["quality"], m["outside_quality"], m["mu"]


# --------------------------------------------------------------------------- demand and profit
def demand(prices, cfg: dict) -> np.ndarray:
    """Share of customers buying from each firm under logit demand.

    q_i = exp((a - p_i)/mu) / (sum_j exp((a - p_j)/mu) + exp(a_0/mu))
    """
    _, _, a, a0, mu = _market(cfg)
    p = np.asarray(prices, dtype=float)
    pulls = np.exp((a - p) / mu)
    return pulls / (pulls.sum(axis=-1, keepdims=True) + np.exp(a0 / mu))


def profit(prices, cfg: dict) -> np.ndarray:
    """Profit per round for each firm: (p_i - c) * q_i."""
    _, c, _, _, _ = _market(cfg)
    p = np.asarray(prices, dtype=float)
    return (p - c) * demand(p, cfg)


def _own_profit(p_own: float, p_rival: float, cfg: dict) -> float:
    return float(profit([p_own, p_rival], cfg)[0])


# --------------------------------------------------------------------------- benchmarks
def best_response(p_rival: float, cfg: dict) -> float:
    """The price that earns a firm the most this round, given its rival's price."""
    _, c, a, _, mu = _market(cfg)
    res = minimize_scalar(lambda p: -_own_profit(p, p_rival, cfg),
                          bounds=(c, a + 10 * mu), method="bounded",
                          options={"xatol": 1e-12})
    return float(res.x)


def nash_price(cfg: dict) -> float:
    """Competitive (Bertrand-Nash) price, found numerically.

    With logit demand, a firm's profit is highest where
        p - c = mu / (1 - q_i),
    i.e. its markup balances the customers it would lose by charging more.
    For two identical firms charging the same price p, we find the p that solves
    this equation with a root-finder (Brent's method).
    """
    _, c, a, _, mu = _market(cfg)

    def gap(p: float) -> float:
        q = demand([p, p], cfg)[0]
        return (p - c) - mu / (1 - q)

    return float(brentq(gap, c + 1e-9, a + 10 * mu, xtol=1e-14))


def monopoly_price(cfg: dict) -> float:
    """Price that maximises the two firms' combined profit when both charge it."""
    _, c, a, _, mu = _market(cfg)
    res = minimize_scalar(lambda p: -float(profit([p, p], cfg).sum()),
                          bounds=(c, a + 10 * mu), method="bounded",
                          options={"xatol": 1e-12})
    return float(res.x)


def price_grid(cfg: dict, p_n: float | None = None, p_m: float | None = None) -> np.ndarray:
    """m equally spaced prices from p_N - xi(p_M - p_N) to p_M + xi(p_M - p_N)."""
    p_n = nash_price(cfg) if p_n is None else p_n
    p_m = monopoly_price(cfg) if p_m is None else p_m
    m, xi = cfg["price_grid"]["m"], cfg["price_grid"]["xi"]
    span = p_m - p_n
    return np.linspace(p_n - xi * span, p_m + xi * span, m)


def profit_matrix(cfg: dict, grid: np.ndarray | None = None) -> np.ndarray:
    """Profits for every pair of grid prices: array [i, j, firm] for prices (grid[i], grid[j]).

    The agents look profits up in this table instead of recomputing them each round.
    """
    grid = price_grid(cfg) if grid is None else grid
    p1, p2 = np.meshgrid(grid, grid, indexing="ij")
    return profit(np.stack([p1, p2], axis=-1), cfg)


@dataclass(frozen=True)
class Benchmarks:
    p_n: float      # competitive (Nash) price
    p_m: float      # monopoly price
    pi_n: float     # per-firm profit when both charge p_N
    pi_m: float     # per-firm profit when both charge p_M
    grid: np.ndarray


def benchmarks(cfg: dict) -> Benchmarks:
    p_n, p_m = nash_price(cfg), monopoly_price(cfg)
    return Benchmarks(
        p_n=p_n, p_m=p_m,
        pi_n=float(profit([p_n, p_n], cfg)[0]),
        pi_m=float(profit([p_m, p_m], cfg)[0]),
        grid=price_grid(cfg, p_n, p_m),
    )


# --------------------------------------------------------------------------- ceilings
def _n_allowed(m: int, ceiling_index: int | None) -> int:
    return m if ceiling_index is None else ceiling_index + 1


def best_symmetric_index(cfg: dict, ceiling_index: int | None, b: Benchmarks | None = None) -> int:
    """Grid index of the allowed price that earns each firm the most when both charge it."""
    b = benchmarks(cfg) if b is None else b
    n = _n_allowed(len(b.grid), ceiling_index)
    return int(np.argmax([profit([p, p], cfg)[0] for p in b.grid[:n]]))


def ceiling_profit(cfg: dict, ceiling_index: int | None, b: Benchmarks | None = None) -> float:
    """pi_M(c): best per-firm profit when both firms charge the same allowed price.

    Allowed prices are the grid points at or below the ceiling (removal, not clipping).
    ``None`` means no ceiling, so every grid price is allowed.
    """
    b = benchmarks(cfg) if b is None else b
    p = b.grid[best_symmetric_index(cfg, ceiling_index, b)]
    return float(profit([p, p], cfg)[0])


def grid_best_response(profits: np.ndarray, rival_index: int, n_allowed: int) -> int:
    """Firm 1's best allowed grid price this round, given firm 2's grid price (lowest if tied)."""
    return int(np.argmax(profits[:n_allowed, rival_index, 0]))


def grid_nash_indices(cfg: dict, ceiling_index: int | None = None,
                      b: Benchmarks | None = None) -> list[int]:
    """Symmetric one-shot Nash equilibria of the game on the allowed grid prices.

    Both firms at grid price i is an equilibrium if neither can earn more this round by
    switching to another allowed price. With no ceiling these are grid points 1 and 2.
    """
    b = benchmarks(cfg) if b is None else b
    n = _n_allowed(len(b.grid), ceiling_index)
    pm = profit_matrix(cfg, b.grid)
    return [i for i in range(n) if grid_best_response(pm, i, n) == i]


def q_entries(ceiling_index: int | None, m: int, memory_k: int = 1) -> int:
    """Size of one agent's Q-table under a ceiling: reachable states x allowed prices."""
    n = _n_allowed(m, ceiling_index)
    return n ** (2 * memory_k) * n


def delta_c_status(cfg: dict, ceiling_index: int | None, b: Benchmarks | None = None) -> str:
    """How far the ceiling-adjusted profit gain can be trusted at this ceiling.

    Rules (docs/analysis-plan.md, 13 Nov 2026), checked in this order:
    * 'not applicable': pi_M(c) <= pi_N, so the bottom of the fraction is zero or negative.
    * 'not meaningful': the best collusive outcome the ceiling allows is itself a one-shot
      competitive (Nash) outcome on the allowed grid, so reaching it is not evidence of collusion.
    * 'unreliable': the bottom of the fraction is under a set share (config
      ``delta_c_unreliable_below``, 30%) of its no-ceiling size, so small noise swings it a lot.
    * 'ok' otherwise.
    """
    b = benchmarks(cfg) if b is None else b
    if ceiling_index is None:
        return "ok"
    pi_m_c = ceiling_profit(cfg, ceiling_index, b)
    if pi_m_c <= b.pi_n:
        return "not applicable"
    if best_symmetric_index(cfg, ceiling_index, b) in grid_nash_indices(cfg, ceiling_index, b):
        return "not meaningful"
    full = ceiling_profit(cfg, None, b) - b.pi_n
    if (pi_m_c - b.pi_n) < cfg["ceiling"]["delta_c_unreliable_below"] * full:
        return "unreliable"
    return "ok"


def is_binding(ceiling_price: float, no_ceiling_price: float) -> bool:
    """A ceiling is binding if it sits below the price agents reach with no ceiling."""
    return ceiling_price < no_ceiling_price


def ceiling_table(cfg: dict) -> list[dict]:
    """One row per ceiling setting from the config, plus 'no ceiling'."""
    b = benchmarks(cfg)
    rows = []
    levels = list(cfg["ceiling"]["levels"])
    if cfg["ceiling"].get("include_no_ceiling", True):
        levels.append(None)
    m = len(b.grid)
    for idx in levels:
        rows.append({
            "index": idx,
            "price": None if idx is None else float(b.grid[idx]),
            "pi_M_c": ceiling_profit(cfg, idx, b),
            "delta_c": delta_c_status(cfg, idx, b),
            "q_entries": q_entries(idx, m, cfg["agents"]["memory_k"]),
        })
    return rows


# --------------------------------------------------------------------------- report
def _report(cfg: dict) -> str:
    b = benchmarks(cfg)
    lines = [
        f"Competitive (Nash) price  p_N  = {b.p_n:.4f}   profit per firm pi_N = {b.pi_n:.4f}",
        f"Monopoly price            p_M  = {b.p_m:.4f}   profit per firm pi_M = {b.pi_m:.4f}",
        f"Price grid: {len(b.grid)} prices from {b.grid[0]:.4f} to {b.grid[-1]:.4f}, "
        f"step {b.grid[1] - b.grid[0]:.4f}",
        f"One-shot competitive outcomes on the grid (both firms at): grid points "
        f"{', '.join(str(i) for i in grid_nash_indices(cfg, None, b))}",
        "",
        "Ceiling  Price   pi_M(c)  Q-table entries  Delta_c",
    ]
    for r in ceiling_table(cfg):
        name = "none" if r["index"] is None else f"{r['index']:>4}"
        price = "  -   " if r["price"] is None else f"{r['price']:.4f}"
        lines.append(f"{name:>7}  {price}  {r['pi_M_c']:.4f}  {r['q_entries']:>15,}  {r['delta_c']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(_report(load_config()))
