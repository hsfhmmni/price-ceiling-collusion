# Timeline

Submission: **2 January 2027**. The baseline checkpoint, planned for 24 November 2026, **passed on 13 November**.

| Dates | Milestone | Done when | Status |
|---|---|---|---|
| 11–17 Nov | Market model and benchmarks | `tests/test_market.py` passes | **Done 12 Nov** |
| 12–19 Nov | Two agents, simulation, convergence and cycles, pilot (moved forward on 12 Nov) | A run converges; pilot inside the pass band | **Done 12 Nov** |
| **24 Nov** | **Checkpoint** | Average Δ between 0.80 and 0.90 over ≥ 100 runs, compared with Schildknecht's replication | **Passed 13 Nov** (Δ = 0.858 over 300 runs) |
| 19–21 Nov | Website skeleton (moved after the agent on 12 Nov) | Layout live on GitHub Pages | **Built 13 Nov**; offline while the repository is private (publishing paused) |
| 13 Nov | Design fixes (S1–S7, S10), punishment test, resumable batch runner, Colab notebook, figure style | Everything needed to start the full experiments | **Done 13 Nov** |
| from 14 Nov | Full experiments on Google Colab (about 1.5 hours), then figures from real results | `runs.csv` and `summary.csv` for all four experiments in `results/` | To do |
| by 21 Dec | Minimum website, including the speed test for the JavaScript model | Minimum website works | Live simulator and speed test **done 17 Nov**; Story, Replay and Results pages to do |
| 22–28 Dec | Figures and analysis: write finding titles, tables A and C, supporting figures S1–S4 | Every figure and table in the article drawn from real results | Figure script **built 17 Nov** (`python -m analysis.make_figures`); the rest to do |
| 29 Dec–1 Jan | Writing in Google Docs to `docs/article-guidelines.md`: over 1,500 words, Ubuntu 11, APA 7th references (draft the Method section while experiments run) | Article draft complete | To do |
| **2 Jan** | **Submission** | | |

Run time measured on 12 Nov: about 0.1 seconds per run, so the full plan is about 47 minutes on one core. Spare days are kept as a buffer for reruns, not used for extra experiments.

## Fallbacks (from the proposal's risk table)

- **Baseline does not collude:** no longer a risk; the checkpoint passed.
- **Runs too slow:** use all processor cores, then cut to 200 runs per level, then fewer levels. Unlikely, given the measured speed.
- **Cloud session stops:** results are saved after every batch, and the next session resumes from there.
- **Less time than planned:** the website stays at its minimum version; extras move after 2 Jan.
