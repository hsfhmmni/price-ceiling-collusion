# Analysis plan

These rules were fixed on **13 November 2026, before the main experiments**, so the results can't shape how they're judged. Any change after that date is logged, with its reason, in [decisions.md](decisions.md). The plan puts items S1–S7 and S10 of the first review (12 Nov) into practice. The wording was tidied on 17 November; no rule changed.

## 1. What gets measured (S3)

Every run ends in a **cycle**: a pattern of price pairs that repeats forever (a cycle of length 1 means prices settle at a single point). Every outcome is measured on that cycle.

| Name | Meaning | Code |
|---|---|---|
| Market price | Both firms' prices, averaged over the cycle | `metrics.market_price` |
| Below X | The market price is strictly below price X | `metrics.is_below` |
| At the ceiling | Both firms charge the ceiling price at every step of the cycle | `metrics.is_at_ceiling` |
| Profit gain Δ | (π̄ − π_N) / (π_M − π_N), where π̄ is the profit per firm averaged over the cycle and both firms | `metrics.profit_gain` |
| Ceiling-adjusted gain Δ_c | (π̄ − π_N) / (π_M(c) − π_N) | `metrics.profit_gain_ceiling` |
| Settled (converged) | No best price changes in any situation for 100,000 rounds. Runs that hit the cap of 10⁹ rounds are counted and reported, then left out | `agent.learn` |

**Plain numbers come first:** the average market price and the average profit per firm, each with a 95% confidence interval. Δ and Δ_c follow.

## 2. The hypotheses, restated (S1)

The first version of H1 ("more runs settle at the ceiling") would come true automatically: under a ceiling at X, every run that would have settled above X is pushed down to X or below. So the test is restated:

- **H1, focal point:** under a ceiling at price X, a **smaller share of runs settles below X** than with no ceiling. Only a ceiling that pulls prices *up* can cause this.
- **H2, restriction:** at ceilings close to the competitive price, Δ_c is lower than with no ceiling.
- **H0, no effect:** neither of the above.

## 3. Statistics (S1, S7)

- **Main test (H1):** for each ceiling X (grid points 1–13), a one-sided two-proportion z-test compares the share of runs below X under the ceiling with the share of no-ceiling runs below X. The 13 p-values get the **Holm correction**, which keeps the chance of *any* false finding at 5%.
- **How small a difference it can see:** with 2,000 runs per setting (chosen on 13 Nov, before any results), the test can detect a difference of about 5.5 percentage points (80% power, 13 tests, shares near 50%), or about 4.7 with 3 tests. With 1,000 runs it would be about 8. The number of runs is fixed; none are added after the results are seen. (`metrics.detectable_difference`)
- **Independent samples (S7):** each setting has its own block of random seeds (changed on 17 Nov, before any experiment ran), so no two settings share a seed and the two groups in every test really are independent, which the test assumes. Seed = base seed + 100,000 × setting number + run number (`experiments.run.seed_for`); the baseline keeps base seed + run number.
- Averages come with normal-approximation 95% confidence intervals (`metrics.mean_ci95`).
- **H2 (note added 4 Dec 2026, after the results).** This plan named no formal test for H2. Rather than choose one now that the results are known, H2 is reported descriptively in **Table E**: each ceiling's average Δ_c, its difference from the no-ceiling Δ with a 95% interval, and the binding share and share at the ceiling, which show how much of a difference is mechanical. No p-values are given for H2.
- **H1 coverage (note added 4 Dec 2026).** As fixed above, the H1 test runs at all 13 ceiling levels with the Holm correction over 13 tests. An earlier version of the figure code tested only ceilings 4–13; it was corrected to match this plan before any result was written up. Section 4 still applies: only ceilings 11–13 give a clean test, and Table B marks them.

## 4. How much each ceiling bites (S2)

Instead of a yes/no "binding" label, each ceiling gets a number, its **binding share**: the share of no-ceiling runs whose cycle uses a price above that ceiling (`metrics.binding_share`).

From a 300-run pilot with no ceiling (13 Nov). This is only a guide; the article uses the 2,000-run baseline.

| Ceiling | 1–4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|
| Price | 1.47–1.58 | 1.62 | 1.66 | 1.70 | 1.74 | 1.78 | 1.82 | 1.85 | 1.89 | 1.93 |
| Binding share | 100% | 99.7% | 98.3% | 94.0% | 86.7% | 70.7% | 55.0% | 39.7% | 24.0% | 10.3% |

That means **H1 can only be tested cleanly at ceilings 11–13**, where most runs aren't touched by the ceiling. At lower ceilings, any rise in the share at or near the ceiling is mostly mechanical, and the article says so.

## 5. When Δ_c can be trusted (S5)

`market.delta_c_status` decides this by rule, checking in this order:

| Status | Rule | Ceilings |
|---|---|---|
| Not applicable | π_M(c) ≤ π_N, so the bottom of the fraction is zero or negative | 1 |
| Not meaningful | The best outcome the ceiling allows is itself a one-shot competitive outcome on the allowed prices | 2 |
| Unreliable | π_M(c) − π_N is under 30% of its no-ceiling size (config `delta_c_unreliable_below`) | 3 |
| OK | Anything else | 4–13, none |

On the 15-price grid, both firms at grid point 1, and both at grid point 2, are one-shot competitive (Nash) outcomes (`market.grid_nash_indices`).

## 6. The training effect: a limitation, and a check (S4)

A ceiling shrinks each program's table of situations × prices:

| Ceiling | none | 13 | 11 | 9 | 7 | 5 | 3 |
|---|---|---|---|---|---|---|---|
| Table entries | 3,375 | 2,744 | 1,728 | 1,000 | 512 | 216 | 64 |

Exploration fades on the same schedule at every ceiling, so under a low ceiling each entry gets practised more often. Extra practice on its own changes how much the programs collude, so part of any ceiling effect at low ceilings could be a training effect. The article reports the table sizes and the rounds needed to settle at each ceiling, and names this limitation.

**The check (experiment `training_check`, added 13 Nov).** At ceilings 7, 11 and 13, exploration fades *faster*, so that each entry gets the same practice as with no ceiling: β_c = β × (entries with no ceiling) / (entries at the ceiling). At ceiling 7, for example, that is β × 3,375 / 512 ≈ 6.6 β. (A smaller table already gives each entry more practice, so evening it out means less exploration, not more.) That adds 6,000 runs (2,000 per ceiling), with their own seeds. Each setting is compared with the same ceiling in the sweep on average price, profit, share below the ceiling and share at it. If these barely move, the training effect is small. If they move a lot, the article says the low-ceiling results partly reflect training. Ceiling 7 clearly bites; 11 and 13 sit in the focal-point test zone.

The comparison is **Table D** (`results/tables/training_check.csv`): each measure under the check and in the sweep, and the difference with a 95% interval.

## 7. The punishment test (S6)

The test lives in `model/impulse.py` and replays each run's saved best choices, so it covers **every ceiling** at almost no cost.

- From every point of the run's cycle, firm 1 is forced for one round to its best one-round reply to firm 2's current price, chosen from the **allowed** prices. Both prices are then followed for 15 rounds.
- If that best reply is the price firm 1 would have charged anyway, there's no cheat to test, and the case is **skipped and counted**.
- **Did the cheat pay off?** Firm 1's discounted profit over the 16 rounds with the cheat, minus its profit without it. A positive number means the punishment didn't deter.

**One measure (note added 5 Dec 2026).** "The share that paid off" always means the share of all tests at a setting that paid off, pooled over its runs (cuts that paid off ÷ cuts tested, skipped cases left out). Its 95% interval treats each run as one unit, because one run's tests are not independent (`metrics.pooled_share_ci95`). Table A, Figures 7 and S4 and `summary.csv` all use it. Before 5 Dec, Table A, S4 and `summary.csv` averaged each run's own share instead (5.5% with no ceiling against 7.2% pooled), and Figure 7 pooled only the runs that settle on one steady price (4.2%).

Pilot check, 300 no-ceiling runs (13 Nov): 513 tests, 9 skipped, and **5.6% paid off**. Among runs that settle on one steady price, the rival answers in round 1 with a cut to 1.55, and both prices climb back to about 1.80 by rounds 7–11. That matches Schildknecht's (2026) Figure 2, where the rival cuts to about 1.56 and prices are back at 1.80 by about round 11.

## 8. The control: programs without memory

Programs without memory can't punish, yet in the pilot they still priced high (Δ = 0.96). So the control is read as "high prices without a punishment strategy". For these programs, ceiling effects are compared as **changes from their own no-ceiling level**, not as levels. The runner's `summary.csv` has `market_price_change` and `profit_mean_change` columns for this: each setting's mean minus the same programs' no-ceiling mean (tested). The ceiling sweep has no no-ceiling row of its own, so its changes are measured from the baseline experiment.

## 9. Website data (S10)

`python -m model.export_web` writes the price grid, the benchmarks, the profit table and the ceiling statuses to `web/data/market.json`, and a test fails if that file falls out of step with the Python model. A second check (added 17 Nov, `tests/test_web_model.py`) feeds the website's JavaScript model (`web/js/model.js`) and the Python model the same 30,000 price choices, with and without a ceiling and with and without memory, and requires identical tables, best prices, repeating pattern and punishment test. Speed: about 8 million rounds a second in Node and 3 million in a browser, so a full run takes a few seconds.

---

## 10. Figures and tables (matplotlib)

`python -m analysis.make_figures` draws every figure and table from the saved results in `results/`, so new results redraw everything. It writes Tables A to E to `results/tables/` and the supporting figures alongside the article figures. All of this was built and tested on small test results on 17 November (review item S8). Figure 7 needs the raw files, so point `--results` at the Google Drive folder. The design choices behind each figure, with sources, are in [figure-style.md](figure-style.md).

### Shared style (`analysis/style.py`)

- The same colours as the website, picked to stay distinct for every kind of colour blindness (decision 13 Nov): **Firm A blue, solid line**; **Firm B rose, dashed line**; competitive price indigo, dotted; monopoly price slate, dotted; ceiling red, dash-dot.
- Programs with memory (k = 1) are filled circles and programs without memory (k = 0) are hollow squares, so you can tell them apart without colour.
- Ceilings on the horizontal axis are labelled by **price** (1.47 … 1.93), with "none" at the right.
- Every figure is saved twice into `figures/`: a 300 dpi PNG for the article and website, and a PDF for printing.
- Each caption says where the figure came from: which experiment, how many runs and which seeds.

### Article figures

Every picture holds one chart (4 Dec 2026), and each title states the chart's finding, as the style guide asks. Charts that belong together share identical axes.

| # | Figure | What it shows | Chart type | Data | Answers |
|---|---|---|---|---|---|
| 1 | Learning loop | How a program sees prices, chooses, earns profit and updates its table | Four-step diagram, drawn in matplotlib in the figure style (changed 4 Dec from hand-drawn) | – | Background |
| 2 | Market price line | The 15 grid prices, p_N, p_M and every ceiling, each ceiling marked with its Δ_c status and labelled with its binding share | One horizontal axis with markers and labels | Benchmarks and baseline binding shares | Setup |
| 3a, 3b | One run over time | Both firms' prices from the first round until they settle, 3a without a ceiling and 3b under ceiling 11, same seed, smoothed over 20,000-round windows | Two separate line charts on identical axes (changed 4 Dec: one chart per picture) | One saved run per chart, with its price path recorded | Intuition |
| 4a, 4b | **Main result** | 4a average market price and 4b average profit per firm at each ceiling, with and without memory, with 95% intervals and the focal-point zone shaded; reference lines for "price = ceiling" and the best profit each ceiling allows. Δ_c goes in appendix Table A (changed 13 Nov so plain price and profit lead, as section 1 says) | Two separate dot-and-whisker charts with the same horizontal layout (changed 4 Dec: one chart per picture) | Experiments 2 and 3 | H2, overall effect |
| 5 | **Focal-point test** | For each of the 13 ceilings: the share of runs settling below it, with the ceiling and without; Holm-adjusted significance (over 13 tests) marked; ceilings 11–13 highlighted as the clean test | Paired dots joined by an arrow for each ceiling ("dumbbell") | Experiments 1 and 2 | **H1** |
| 6 | Where prices settle | Market prices with no ceiling and at ceilings 9, 11 and 13. Each row has 40 dots, each 2.5% of runs, placed at the price where they settled; runs at the ceiling in red (changed 13 Nov from histograms, so rows with different run counts compare fairly) | Quantile dot plot, four rows on one price axis | Experiments 1 and 2 | H1, visually |
| 7a–7d | Punishment response | Average prices over the 15 rounds after the forced cut, 7a with no ceiling and 7b–7d at ceilings 9, 11 and 13 | One line chart per setting on identical axes, the no-ceiling response repeated in grey (changed 4 Dec: one chart per picture) | Experiment 4 | Is it real collusion? |

### Tables

| Table | Contents | Answers |
|---|---|---|
| A. Main results | For each ceiling and memory setting: runs, share settled, mean rounds, average market price, Δ and Δ_c (with status), share at the ceiling, share below it, binding share, share cycling, table entries, and for the punishment test the share skipped and the share that paid off | Everything in one place |
| B. Focal-point test | For each ceiling: the share below with and without the ceiling, z, raw p and Holm-adjusted p | H1 |
| C. Checkpoint | This project next to Calvano et al. and Schildknecht | Replication |
| D. Training-effect check (added 4 Dec) | At ceilings 7, 11 and 13: average price, profit, share below and share at the ceiling, with faster-fading exploration and in the sweep, and the difference with a 95% interval | Section 6 |
| E. H2 (added 4 Dec) | For each ceiling with a reliable Δ_c: average Δ_c, its difference from the no-ceiling Δ with a 95% interval, the binding share and the share at the ceiling. Descriptive, no p-values | H2 |

### Supporting figures (appendix or website)

| Figure | Shows | Why |
|---|---|---|
| S1. Rounds to settle at each ceiling | A box plot for each ceiling | Evidence for or against the training effect (S4) |
| S2. Change for programs without memory | How far each ceiling moves the average price from that setting's own no-ceiling level, k = 1 against k = 0 | Compares changes, not levels (section 8) |
| S3. How runs end | Share of runs with one steady price, a two-step cycle or a longer cycle, at each ceiling | Context for the averages |
| S4. Did the cut pay off? | Share of forced cuts that paid off, at each ceiling | Is punishment still a deterrent under a ceiling? |

### What the runner saves

One row per run in `results/<experiment>/runs.csv` (the summaries are committed; the raw files aren't):

seed, ceiling, memory, rounds, whether it settled, the cycle (as a short piece of text), cycle length, market price, average profit for each firm, Δ, Δ_c, whether it ended at or below the ceiling, and a punishment summary (tests, skipped, share that paid off).

Each run's best choices (450 small numbers) are kept in the raw files in Google Drive, so any punishment test can be redone. For Figure 3, the price path of a chosen run is recorded by rerunning its seed (a tenth of a second), so it isn't stored.
