"""One simulation run: learn, then find the repeating price pattern (cycle).

Usage
-----
    from model import simulate
    setup = simulate.Setup.from_config()          # computed once, reused for every run
    result = simulate.run_one(setup, seed=20261111, ceiling_index=None)
    result.delta, result.cycle_prices

Everything a later analysis needs is kept on the result (docs/decisions.md, 12 Nov 2026):
seed, ceiling, memory, rounds, converged flag, cycle, and both agents' final greedy price in
every state. Punishment tests can be replayed from the saved greedy prices without rerunning
the learning.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from model import agent, ceiling, market, metrics


@dataclass(frozen=True)
class Setup:
    """Things that are the same for every run: settings, benchmarks, profit table."""
    cfg: dict
    bench: market.Benchmarks
    profits: np.ndarray   # profits[a1, a2, firm] for grid prices

    @classmethod
    def from_config(cls, cfg: dict | None = None) -> "Setup":
        cfg = market.load_config() if cfg is None else cfg
        bench = market.benchmarks(cfg)
        return cls(cfg=cfg, bench=bench, profits=market.profit_matrix(cfg, bench.grid))

    @property
    def m(self) -> int:
        return len(self.bench.grid)


@dataclass
class RunResult:
    seed: int
    ceiling_index: int | None
    memory_k: int
    rounds: int
    converged: bool
    cycle: np.ndarray          # shape (L, 2): grid indices of (firm 1, firm 2) prices
    greedy: np.ndarray         # shape (2, n_states): each agent's final greedy price index
    avg_profit: np.ndarray     # shape (2,): per-firm profit averaged over the cycle
    delta: float               # Calvano profit gain, both firms averaged
    delta_c: float             # ceiling-adjusted profit gain (NaN if not applicable)
    cycle_prices: np.ndarray = field(repr=False, default=None)
    path: np.ndarray | None = field(repr=False, default=None)   # (windows, 2) average prices, if recorded

    @property
    def cycle_length(self) -> int:
        return len(self.cycle)


def find_cycle(greedy: np.ndarray, start_state: int, m: int, memory_k: int) -> np.ndarray:
    """Play greedily (no exploration) from start_state until a state repeats.

    Returns the action pairs that repeat forever, shape (L, 2). With memory the cycle is at
    most m*m steps long; with no memory there is one state, so L = 1.
    """
    seen: dict[int, int] = {}
    actions: list[tuple[int, int]] = []
    s = start_state
    while s not in seen:
        seen[s] = len(actions)
        a1, a2 = int(greedy[0, s]), int(greedy[1, s])
        actions.append((a1, a2))
        s = 0 if memory_k == 0 else a1 * m + a2
    return np.array(actions[seen[s]:], dtype=np.int64)


def run_one(setup: Setup, seed: int, ceiling_index: int | None = None,
            memory_k: int | None = None, record_every: int = 0,
            max_windows: int = 10_000, beta: float | None = None) -> RunResult:
    """One run. With record_every > 0, also keeps the price path (window averages, as prices).

    ``beta`` overrides the exploration decay from the config (used only by the
    training-effect check, docs/analysis-plan.md section 6).
    """
    cfg = setup.cfg
    a = cfg["agents"]
    k = a["memory_k"] if memory_k is None else memory_k
    beta = a["beta"] if beta is None else beta
    n_allowed = ceiling.n_allowed(ceiling_index, setup.m)
    sums = np.zeros((max_windows if record_every > 0 else 0, 2), dtype=np.int64)

    _, greedy, rounds, converged, last_state = agent.learn_recorded(
        setup.profits, n_allowed, k,
        a["alpha"], a["delta"], beta,
        cfg["convergence"]["stable_rounds"], cfg["convergence"]["max_rounds"],
        seed, sums, record_every,
    )
    path = None
    if record_every > 0:
        n_full = min(int(rounds) // record_every, max_windows)
        idx = sums[:n_full] / record_every                       # average grid index per window
        path = np.interp(idx, np.arange(setup.m), setup.bench.grid)   # grid is evenly spaced

    cycle = find_cycle(greedy, last_state, setup.m, k)
    avg_profit = setup.profits[cycle[:, 0], cycle[:, 1]].mean(axis=0)
    pi_bar = float(avg_profit.mean())
    b = setup.bench
    pi_m_c = market.ceiling_profit(cfg, ceiling_index, b)

    return RunResult(
        seed=seed, ceiling_index=ceiling_index, memory_k=k,
        rounds=int(rounds), converged=bool(converged),
        cycle=cycle, greedy=greedy.astype(np.int8), avg_profit=avg_profit,
        delta=metrics.profit_gain(pi_bar, b.pi_n, b.pi_m),
        delta_c=metrics.profit_gain_ceiling(pi_bar, b.pi_n, pi_m_c),
        cycle_prices=b.grid[cycle],
        path=path,
    )
