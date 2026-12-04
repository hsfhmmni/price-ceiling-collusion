# Timeline

The article is due on **2 January 2027**. The baseline check was planned for 24 November 2026 and **passed early, on 13 November**.

| Dates | Milestone | Done when | Status |
|---|---|---|---|
| 11–17 Nov | Market model and benchmarks | `tests/test_market.py` passes | **Done 12 Nov** |
| 12–19 Nov | Both programs, the simulation, settling and price cycles, and a pilot (brought forward on 12 Nov) | A run settles and the pilot lands inside the pass band | **Done 12 Nov** |
| **24 Nov** | **Baseline check** | Average profit gain between 0.80 and 0.90 over at least 100 runs, compared with Schildknecht's replication | **Passed 13 Nov** (0.858 over 300 runs) |
| 19–21 Nov | Website skeleton (moved after the programs on 12 Nov) | Layout live on GitHub Pages | **Built 13 Nov**; not online while the repository is private |
| 13 Nov | Design fixes (S1–S7, S10), punishment test, batch runner, Colab notebook, figure style | Everything ready to start the full experiments | **Done 13 Nov** |
| from 14 Nov | Full experiments, then figures from the real results | `runs.csv` and `summary.csv` for all four experiments in `results/` | Experiments **done 4 Dec**: baseline on Colab, the other three on a laptop (Colab turned out to need about 5 hours). See `results/runs_2026-12-04.md`. Figures from the real results to do |
| by 21 Dec | Minimum website, including a speed test of the JavaScript model | The minimum website works | Live simulator, speed test and Story pictures **done 17 Nov**; Replay and Results pages wait for real results |
| 22–28 Dec | Figures and analysis | Every figure and table in the article drawn from real results | Figure and table code **built 17 Nov**; titles that state each finding, and the analysis itself, wait for the results |
| 29 Dec–1 Jan | Writing in Google Docs, following `docs/article-guidelines.md`: over 1,500 words, Ubuntu 11, APA 7th references (the Method section can be drafted while the experiments run) | A complete draft | Proposal written 17 Nov; article to do |
| **2 Jan** | **Submission** | | |

The plan assumed about 0.14 seconds per run on Colab, or 1.5 hours for all 62,000 runs. On the day, Colab measured about 0.5 seconds per run on each of its two cores (about 5 hours in all), so only the baseline ran there and the rest ran on a 16-thread laptop in about 15 minutes. Any spare days are kept as a buffer for reruns, not spent on extra experiments.

## If something goes wrong

- **The baseline doesn't collude:** no longer a risk, since the check passed.
- **Runs are too slow:** use every processor core, then drop to 200 runs per setting, then test fewer ceilings. Unlikely at the measured speed.
- **A cloud session stops:** results are saved after every batch, and the next session carries on from there.
- **Less time than planned:** the website stays at its minimum version, and the extras wait until after 2 January.
