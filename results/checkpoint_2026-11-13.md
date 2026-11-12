# Baseline checkpoint: comparison with Calvano et al. (2020) and Schildknecht (2026)

13 November 2026. Our numbers: 300 runs, no ceiling, memory k = 1, seeds `base_seed + i` for i = 0..299, run locally in 29 seconds.

| Measure | Calvano et al. (2020) | Schildknecht (2026), 1,000 runs | This project, 300 runs |
|---|---|---|---|
| Average profit gain Δ | about 0.85 (70–90% range) | 0.863 (sd 0.123), median 0.895 | **0.858** (sd 0.108), median 0.868 |
| Average settled price | not stated in text | 1.802 (sd 0.086), median 1.815 | **1.799** (sd 0.067), median 1.796 |
| Rounds to converge | "about 400,000 to several millions" | about 3.76 million (sd 139,004) | **1.86 million** mean (sd 0.32 million), range 1.33–3.21 million |
| Share converged | – | not reported for the baseline | **100%** |
| Runs ending near the competitive price | rare in the baseline region | rare (Nash convergence near 0 outside low β) | **0%** (average price within 2 grid steps of p_N) |
| Price cycles | – | – | 60% fixed point, 25% two-step cycle, 16% longer |

Sources: Schildknecht, J. (2026), *Journal of Comments and Replications in Economics* 5 (2026-7), Table 1 and Section 3 ([article](https://jcr-econ.org/tacit-algorithmic-collusion-replication/)). Calvano et al. values as quoted in Schildknecht's Table 1.

## Verdict: checkpoint passed

- **Profit gain and price match both studies closely**: within 0.005 of Schildknecht's average gain and 0.003 of his average price.
- **Rounds to converge** sit inside Calvano et al.'s stated range. They are about half of Schildknecht's 3.76 million, which he himself attributes to implementation differences, notably a different random number generator, given how sensitive the 100,000-round stability rule is to the random sequence.
- **Implementation choices match** Schildknecht's Appendix Table 3 where both are stated: tabular Q-learning, ε-greedy exploration, and convergence when strategies are unchanged for 100,000 consecutive periods.

## Limits of this comparison

- Schildknecht's code archive (DOI 10.15456/j1.2026111.1137134085) blocks automated access, so his code was **not** run or read line by line. The comparison uses his published numbers and implementation table.
- Our earlier 100-run pilot gave Δ = 0.876; with 300 runs it is 0.858. Both are inside the pass band, and the difference is ordinary sampling noise.
- Schildknecht notes a correction to a parameter formula in Calvano et al.'s footnote 20. That formula translates an alternative parameter into β. This project sets β = 4 × 10⁻⁶ directly, so the correction does not affect it.
