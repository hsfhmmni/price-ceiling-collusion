"""Punishment test (impulse response), replayed from a run's saved greedy choices.

Plain words
-----------
After a run has settled, we force firm 1 to "cheat" for one round: it charges the price
that earns it the most THIS round, given what firm 2 is charging (its static best
response, chosen from the prices the ceiling allows). Then both firms go back to their
learned behaviour and we watch both prices for 15 more rounds.

* If firm 2 answers with a price cut (punishment) and prices later climb back, that is the
  reward-and-punishment pattern Calvano et al. treat as evidence of real collusion.
* "Did the cheat pay off?" compares firm 1's discounted profit over those rounds with what
  it would have earned by not cheating (review item S6).
* If firm 1's best response equals the price it was going to charge anyway, there is no
  cheat to test; such cases are skipped and counted (this happens at low ceilings).

Because the runs save both agents' final greedy price in every state, no learning is
rerun: each test takes microseconds and can be done at every ceiling (review item S6).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from model import ceiling as ceiling_mod
from model import market


@dataclass
class ImpulseResult:
    start_step: int            # which point of the cycle the test started from
    skipped: bool              # cheat price equals the price firm 1 would charge anyway
    with_cheat: np.ndarray     # shape (rounds + 1, 2): grid indices, round 0 = the cheat round
    without_cheat: np.ndarray  # same, if nobody cheats
    payoff_change: float       # firm 1's discounted profit with cheat minus without, over the window

    @property
    def paid_off(self) -> bool:
        return self.payoff_change > 0


def _next_state(a1: int, a2: int, m: int, memory_k: int) -> int:
    return 0 if memory_k == 0 else a1 * m + a2


def _play(greedy: np.ndarray, state: int, rounds: int, m: int, memory_k: int,
          first: tuple[int, int] | None = None) -> np.ndarray:
    path = np.empty((rounds + 1, 2), dtype=np.int64)
    s = state
    for t in range(rounds + 1):
        if t == 0 and first is not None:
            a1, a2 = first
        else:
            a1, a2 = int(greedy[0, s]), int(greedy[1, s])
        path[t] = (a1, a2)
        s = _next_state(a1, a2, m, memory_k)
    return path


def impulse_response(greedy: np.ndarray, cycle: np.ndarray, profits: np.ndarray,
                     ceiling_index: int | None, memory_k: int, delta: float,
                     rounds: int = 15) -> list[ImpulseResult]:
    """Run the punishment test from every point of a run's cycle.

    greedy:  (2, n_states) saved greedy price index per agent and state
    cycle:   (L, 2) the run's repeating price pairs (grid indices)
    profits: (m, m, 2) profit table from market.profit_matrix
    """
    m = profits.shape[0]
    n_allowed = ceiling_mod.n_allowed(ceiling_index, m)
    discount = delta ** np.arange(rounds + 1)
    results = []
    L = len(cycle)
    for k in range(L):
        # the state at cycle step k is the price pair played one step earlier
        prev = cycle[(k - 1) % L]
        state = _next_state(int(prev[0]), int(prev[1]), m, memory_k)
        without = _play(greedy, state, rounds, m, memory_k)
        rival_now = int(without[0, 1])
        cheat = market.grid_best_response(profits, rival_now, n_allowed)
        skipped = cheat == int(without[0, 0])
        with_ = without if skipped else _play(greedy, state, rounds, m, memory_k, first=(cheat, rival_now))
        gain = float(np.sum(discount * (profits[with_[:, 0], with_[:, 1], 0]
                                        - profits[without[:, 0], without[:, 1], 0])))
        results.append(ImpulseResult(k, skipped, with_, without, gain))
    return results
