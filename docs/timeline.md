# Timeline

Submission: **2 January 2027**. The baseline checkpoint on **24 November 2026** decides whether the full plan goes ahead.

| Dates | Milestone | Done when |
|---|---|---|
| 11–17 Nov | Market model and benchmarks | Done 12 Nov: `tests/test_market.py` passes |
| 12–19 Nov | Two agents, simulation, convergence and cycles, 100-run pilot (moved forward on 12 Nov) | A single run converges; pilot inside the pass band |
| 19–21 Nov | Website skeleton (moved after the agent on 12 Nov) | Layout live on GitHub Pages |
| **24 Nov** | **Checkpoint** | Average Δ between 0.80 and 0.90 over ≥ 100 runs; convergence share and average rounds compared with Schildknecht's replication |
| 25 Nov–4 Dec | Numba speed-up, ceiling, pilot run timed on Kaggle; website speed test | Pilot time × planned runs fits before 21 Dec |
| 5–21 Dec | Full experiments on Kaggle; minimum website built at the same time | All four experiments saved in `results/`; minimum website live |
| 22–28 Dec | Figures and analysis | `analysis/make_figures.py` redraws every figure |
| 29 Dec–1 Jan | Writing | Article draft complete |
| **2 Jan** | **Submission** | |

Spare days are kept as a buffer for reruns, not used for extra experiments.

## Fallbacks (from the proposal's risk table)

- **Baseline does not collude by 24 Nov:** check parameters against the paper. If still broken on 1 Dec, drop to 5 ceiling levels and no punishment tests.
- **Runs too slow:** use all processor cores, then cut to 200 runs per level, then fewer levels.
- **Cloud session stops:** results are saved after every batch, and the next session resumes from there.
- **Less time than planned:** the website stays at its minimum version; extras move after 2 Jan.
