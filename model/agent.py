"""Two Q-learning agents learning to price, compiled with Numba for speed.

Plain-words summary
-------------------
Each agent keeps a Q-table: for every situation (state) and every price it could charge,
an estimate of the long-run profit of charging that price. Each round:

1. Each agent either explores (picks a random allowed price, with probability
   exp(-beta * t), which starts at 1 and shrinks towards 0) or exploits (picks the
   price with the highest Q-value, the lowest price if several tie).
2. Both earn this round's profit from the market.
3. Each agent nudges the Q-value of the price it just charged towards
   "profit now + delta x best Q-value in the next situation":
       Q(s, a) <- (1 - alpha) Q(s, a) + alpha [profit + delta max_a' Q(s', a')]

The state is both firms' prices last round when memory k = 1 (15 x 15 = 225 states),
or a single state when k = 0 (agents cannot see the past).

Agent rules under a ceiling (docs/decisions.md, 12 Nov 2026): only the first
``n_allowed`` prices exist. Starting Q-values average over the rival's allowed prices,
exploration picks among allowed prices, the first state uses allowed prices, and the
max in the update looks at allowed prices only.

Convergence: the run stops when neither agent's greedy price changes in any state for
``stable_rounds`` rounds in a row. Only the state just visited can change each round,
so this is checked one state at a time.
"""
from __future__ import annotations

import numpy as np
from numba import njit


@njit(cache=True)
def _state(a1: int, a2: int, m: int, memory_k: int) -> int:
    if memory_k == 0:
        return 0
    return a1 * m + a2


@njit(cache=True)
def _greedy(q_row: np.ndarray, n_allowed: int) -> int:
    """Index of the highest Q-value among allowed prices; lowest index wins ties."""
    best = 0
    best_val = q_row[0]
    for a in range(1, n_allowed):
        if q_row[a] > best_val:
            best_val = q_row[a]
            best = a
    return best


@njit(cache=True)
def _max_allowed(q_row: np.ndarray, n_allowed: int) -> float:
    v = q_row[0]
    for a in range(1, n_allowed):
        if q_row[a] > v:
            v = q_row[a]
    return v


@njit(cache=True)
def initial_q(profits: np.ndarray, n_allowed: int, n_states: int, delta: float) -> np.ndarray:
    """Q-values as if the rival priced uniformly at random among allowed prices, forever.

    profits[a1, a2, i] is firm i's profit when firm 1 charges a1 and firm 2 charges a2.
    """
    m = profits.shape[0]
    q = np.zeros((2, n_states, m))
    for a in range(n_allowed):
        v0 = 0.0
        v1 = 0.0
        for b in range(n_allowed):
            v0 += profits[a, b, 0]   # firm 1 charges a, rival b
            v1 += profits[b, a, 1]   # firm 2 charges a, rival b
        v0 = v0 / n_allowed / (1.0 - delta)
        v1 = v1 / n_allowed / (1.0 - delta)
        for s in range(n_states):
            q[0, s, a] = v0
            q[1, s, a] = v1
    return q


@njit(cache=True)
def learn(profits: np.ndarray, n_allowed: int, memory_k: int,
          alpha: float, delta: float, beta: float,
          stable_rounds: int, max_rounds: int, seed: int):
    """Run the learning loop for one market.

    Returns (q, greedy, rounds, converged, last_state).
    The random generator is seeded HERE, inside the compiled code: Numba keeps its own
    random numbers, so seeding NumPy outside would have no effect.
    """
    path = np.zeros((0, 2), dtype=np.int64)
    return learn_recorded(profits, n_allowed, memory_k, alpha, delta, beta,
                          stable_rounds, max_rounds, seed, path, 0)


@njit(cache=True)
def learn_recorded(profits: np.ndarray, n_allowed: int, memory_k: int,
                   alpha: float, delta: float, beta: float,
                   stable_rounds: int, max_rounds: int, seed: int,
                   path_sums: np.ndarray, record_every: int):
    """Same as ``learn``, optionally recording the price path for figures.

    If record_every > 0, path_sums[w] holds the SUM of both firms' price indices over
    window w (rounds w*record_every .. (w+1)*record_every - 1); divide by record_every for
    the window average. Recording never changes the random draws, so results are identical.
    """
    np.random.seed(seed)
    m = profits.shape[0]
    n_states = m * m if memory_k == 1 else 1

    q = initial_q(profits, n_allowed, n_states, delta)
    greedy = np.zeros((2, n_states), dtype=np.int64)
    for i in range(2):
        for s in range(n_states):
            greedy[i, s] = _greedy(q[i, s], n_allowed)

    s = _state(np.random.randint(0, n_allowed), np.random.randint(0, n_allowed), m, memory_k)
    stable = 0
    t = 0
    converged = False
    while t < max_rounds:
        eps = np.exp(-beta * t)
        a1 = np.random.randint(0, n_allowed) if np.random.random() < eps else greedy[0, s]
        a2 = np.random.randint(0, n_allowed) if np.random.random() < eps else greedy[1, s]

        if record_every > 0:
            w = t // record_every
            if w < path_sums.shape[0]:
                path_sums[w, 0] += a1
                path_sums[w, 1] += a2

        r1 = profits[a1, a2, 0]
        r2 = profits[a1, a2, 1]
        s_next = _state(a1, a2, m, memory_k)

        # read both "best next" values before writing (they matter when s_next == s)
        next1 = _max_allowed(q[0, s_next], n_allowed)
        next2 = _max_allowed(q[1, s_next], n_allowed)
        q[0, s, a1] = (1.0 - alpha) * q[0, s, a1] + alpha * (r1 + delta * next1)
        q[1, s, a2] = (1.0 - alpha) * q[1, s, a2] + alpha * (r2 + delta * next2)

        g1 = _greedy(q[0, s], n_allowed)
        g2 = _greedy(q[1, s], n_allowed)
        if g1 != greedy[0, s] or g2 != greedy[1, s]:
            greedy[0, s] = g1
            greedy[1, s] = g2
            stable = 0
        else:
            stable += 1

        s = s_next
        t += 1
        if stable >= stable_rounds:
            converged = True
            break

    return q, greedy, t, converged, s
