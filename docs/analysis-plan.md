# Analysis plan

Fixed on **13 November 2026, before the main experiments**, so that the results cannot shape the rules used to judge them. Changes after this date are logged in [decisions.md](decisions.md) with a reason. It puts into practice items S1–S7 and S10 of the first review (12 Nov).

## 1. Outcome definitions (S3)

Every run ends in a repeating **cycle** of price pairs (length 1 if prices settle at one point). All outcomes use that cycle.

| Name | Definition | Code |
|---|---|---|
| Market price | Both firms' prices averaged over the cycle | `metrics.market_price` |
| Below X | Market price strictly below price X | `metrics.is_below` |
| At the ceiling | Both firms charge the ceiling price in every step of the cycle | `metrics.is_at_ceiling` |
| Profit gain Δ | (π̄ − π_N) / (π_M − π_N), π̄ = per-firm profit averaged over the cycle and both firms | `metrics.profit_gain` |
| Ceiling-adjusted gain Δ_c | (π̄ − π_N) / (π_M(c) − π_N) | `metrics.profit_gain_ceiling` |
| Converged | No greedy price changes in any state for 100,000 rounds; runs hitting the 10⁹ cap are counted, reported and excluded | `agent.learn` |

**Results lead with plain numbers:** average market price and average profit per firm, with 95% confidence intervals. Δ and Δ_c come second.

## 2. Hypotheses, restated (S1)

The original H1 ("more runs settle at the ceiling") is mechanical: under a ceiling at X, runs that would have settled above X are forced to X or below. The test is therefore restated as:

- **H1, focal point:** under a ceiling at price X, a **smaller share of runs settles below X** than with no ceiling. Only a ceiling pulling prices *up* can do this.
- **H2, restriction:** at ceilings close to the competitive price, Δ_c is lower than with no ceiling.
- **H0, no effect:** neither of the above.

## 3. Statistics (S1, S7)

- **Main test (H1):** for each ceiling X (grid points 1–13), a one-sided two-proportion z-test of "share of runs below X under the ceiling" against "share of no-ceiling runs below X". The 13 p-values are adjusted with the **Holm correction**, which keeps the chance of *any* false finding at 5%.
- **Power:** with 2,000 runs per setting (chosen 13 Nov, before any results), a difference of about 5.5 percentage points is detectable (80% power, 13 tests, shares near 50%); about 4.7 with 3 tests. With 1,000 runs it would be about 8. The number is fixed: no runs are added after results are seen. (`metrics.detectable_difference`)
- **Independent samples (S7):** every setting has its own block of random seeds (changed 17 Nov, before any experiment was run), so no two settings share a seed and the two groups in each test are independent, as the test assumes. Seed = base seed + 100,000 × setting number + run number (`experiments.run.seed_for`); the baseline keeps base seed + run number.
- Averages are reported with normal-approximation 95% confidence intervals (`metrics.mean_ci95`).

## 4. How much each ceiling binds (S2)

The yes/no binding label is replaced by a number: the **binding share**, the share of no-ceiling runs whose cycle uses a price above the ceiling (`metrics.binding_share`).

Pilot, 300 no-ceiling runs (13 Nov), as a guide only; the article uses the 2,000-run baseline:

| Ceiling | 1–4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|
| Price | 1.47–1.58 | 1.62 | 1.66 | 1.70 | 1.74 | 1.78 | 1.82 | 1.85 | 1.89 | 1.93 |
| Binding share | 100% | 99.7% | 98.3% | 94.0% | 86.7% | 70.7% | 55.0% | 39.7% | 24.0% | 10.3% |

So **H1 can only be tested cleanly at ceilings 11–13**, where most runs are untouched. At lower ceilings, any rise in the share at or near the ceiling is mostly mechanical. The article says so.

## 5. When Δ_c can be trusted (S5)

Computed by rule in `market.delta_c_status`, checked in this order:

| Status | Rule | Ceilings |
|---|---|---|
| Not applicable | π_M(c) ≤ π_N: the bottom of the fraction is zero or negative | 1 |
| Not meaningful | The best outcome the ceiling allows is itself a one-shot competitive outcome on the allowed grid | 2 |
| Unreliable | π_M(c) − π_N is under 30% of its no-ceiling size (config `delta_c_unreliable_below`) | 3 |
| OK | Otherwise | 4–13, none |

On the 15-price grid, both firms at grid point 1 and both at grid point 2 are one-shot competitive (Nash) outcomes (`market.grid_nash_indices`).

## 6. Training effect: limitation and check (S4)

A ceiling shrinks each agent's table of situations × prices:

| Ceiling | none | 13 | 11 | 9 | 7 | 5 | 3 |
|---|---|---|---|---|---|---|---|
| Q-table entries | 3,375 | 2,744 | 1,728 | 1,000 | 512 | 216 | 64 |

The exploration schedule is the same at every ceiling, so each entry is practised more often under a low ceiling. More practice alone changes how much agents collude, so part of any ceiling effect at low ceilings may be a training effect. The article reports the table sizes and the rounds to converge per ceiling, and states this limitation.

**Training-effect check (experiment `training_check`, added 13 Nov).** At ceilings 7, 11 and 13, exploration fades *faster* so that every entry gets the same practice as with no ceiling: β_c = β × (entries with no ceiling) / (entries at the ceiling), for example β × 3,375 / 512 ≈ 6.6 β at ceiling 7. (A smaller table already gets more practice per entry, so equalising means less exploration, not more.) 6,000 extra runs (2,000 per ceiling), with their own seeds. Each setting is compared with the same ceiling in the sweep: average price, profit, share below the ceiling and share at it. If they barely change, the training effect is small; if they move a lot, the article says the low-ceiling results partly reflect training. Ceiling 7 binds clearly; 11 and 13 are in the focal-point test zone.

## 7. Punishment test (S6)

`model/impulse.py`, replayed from each run's saved greedy choices, so it covers **every ceiling** at almost no cost.

- From every point of the run's cycle, firm 1 is forced for one round to its static best response to firm 2's current price, chosen from **allowed** prices. Both prices are then tracked for 15 rounds.
- If that best response equals the price firm 1 would charge anyway, there is no cheat to test: the case is **skipped and counted**.
- **Did the cheat pay off?** Firm 1's discounted profit over the 16 rounds with the cheat, minus without it. A positive value means the punishment did not deter.

Pilot check, 300 no-ceiling runs (13 Nov): 513 tests, 9 skipped, **5.6% paid off**. Among runs with one steady price, the rival answers in round 1 with a cut to 1.55, and both prices climb back to about 1.80 by rounds 7–11. This matches Schildknecht's (2026) Figure 2: rival cut to about 1.56, back to 1.80 by about round 11.

## 8. Memoryless control

Memoryless agents cannot punish, yet the pilot shows them pricing high (Δ = 0.96). The control is read as "high prices without a punishment strategy". Ceiling effects for memoryless agents are compared as **changes from their own no-ceiling level**, not as levels. The runner's `summary.csv` has `market_price_change` and `profit_mean_change` columns for this: each setting's mean minus the same agents' no-ceiling mean (tested). The ceiling sweep has no no-ceiling row of its own, so its changes are taken from the baseline experiment.

## 9. Website data (S10)

`python -m model.export_web` writes the price grid, benchmarks, profit table and ceiling statuses to `web/data/market.json`. A test fails if that file is out of date with the Python model. A second check (added 17 Nov, `tests/test_web_model.py`) feeds the website's JavaScript model (`web/js/model.js`) and the Python model the same 30,000 price choices, with and without a ceiling and with and without memory, and requires the same tables, best prices, repeating pattern and punishment test. Speed test: about 8 million rounds per second in Node and 3 million in a browser, so a full run takes a few seconds.

---

## 10. Figures and tables (matplotlib)

All figures are drawn by `analysis/make_figures.py` from the saved summaries in `results/`, so every new batch of results redraws them. Concrete design choices for each figure, with sources, are in [figure-style.md](figure-style.md). Run it with `python -m analysis.make_figures`; it also writes Table B to `results/tables/focal_test.csv`. Built and tested on small test results on 17 November (review item S8); Figure 7 needs the raw files, so point `--results` at the Google Drive folder.

### Shared style (`analysis/style.py`)

- Same colours as the website, chosen to stay distinct under every kind of colour blindness (decision 13 Nov): **Firm A blue, solid line**; **Firm B rose, dashed line**; competitive price indigo dotted; monopoly price slate dotted; ceiling red dash-dot.
- Memory k = 1 drawn as filled circles; memoryless k = 0 as hollow squares, so the two are told apart without colour.
- Ceilings on the x-axis are labelled by **price** (1.47 … 1.93), with "none" at the right.
- Every figure saved twice into `figures/`: PNG at 300 dpi for the article and website, PDF for printing.
- The source of every figure is stated in its caption: which experiment, how many runs, which seeds.

### Article figures

| # | Figure | What it shows | Chart type | Data | Answers |
|---|---|---|---|---|---|
| 1 | Learning loop | How an agent sees prices, chooses, earns profit and updates its table | Hand-drawn diagram (not matplotlib) | – | Background |
| 2 | Market price line | The 15 grid prices, p_N, p_M and every ceiling; each ceiling marked by Δ_c status and labelled with its binding share | One horizontal axis with markers and labels | Benchmarks + baseline binding shares | Setup |
| 3 | One run over time | Both firms' prices from the first round until they settle, without a ceiling and under ceiling 11, same seed; smoothed over 1,000-round windows | Two stacked line charts sharing the time axis | 1 saved run per panel, with its price path recorded | Intuition |
| 4 | **Main result** | (a) Average market price and (b) average profit per firm against ceiling, with and without memory, 95% CI error bars, focal-point zone shaded; reference lines for "price = ceiling" and the best profit each ceiling allows. Δ_c is reported in appendix Table A (changed 13 Nov: plain price and profit lead, as section 1 says) | Two stacked dot-and-whisker charts | Experiments 2 and 3 | H2, overall effect |
| 5 | **Focal-point test** | For each ceiling: share of runs settling below the ceiling, under the ceiling vs with no ceiling; Holm-adjusted significance marked | Paired dots joined by a line per ceiling ("dumbbell") | Experiments 1 and 2 | **H1** |
| 6 | Where prices settle | Market prices at no ceiling and ceilings 9, 11, 13; each row has 40 dots, each 2.5% of runs, at the price where they settled; runs at the ceiling in red (changed 13 Nov from histograms, so rows with different run counts compare fairly) | Quantile dot plot, four rows sharing one price axis | Experiments 1 and 2 | H1, visual |
| 7 | Punishment response | Average prices over 15 rounds after the forced cut, at no ceiling and ceilings 9, 11, 13 | Small line charts (cheater vs rival) | Experiment 4 | Is it real collusion? |

### Tables

| Table | Contents | Answers |
|---|---|---|
| A. Main results | Per ceiling and memory setting: runs, converged, mean rounds, average market price, Δ and Δ_c (with status), share at ceiling, share below ceiling, binding share, share cycling, Q-table entries, punishment: share skipped and share paid off | Everything in one place |
| B. Focal-point test | Per ceiling: share below with and without ceiling, z, raw p, Holm-adjusted p | H1 |
| C. Checkpoint | This project vs Calvano et al. vs Schildknecht | Replication |

### Supporting figures (appendix or website)

| Figure | Shows | Why |
|---|---|---|
| S1. Rounds to converge by ceiling | Box plot per ceiling | Evidence for or against the training effect (S4) |
| S2. Memoryless change | Change in average price from each setting's own no-ceiling level, k = 1 vs k = 0 | Compares changes, not levels (section 8) |
| S3. Cycle shares | Share of runs with a steady price, 2-step cycle, longer cycle, per ceiling | Context for the averages |
| S4. Punishment payoff | Share of cheats that paid off, per ceiling | Is punishment still a deterrent under a ceiling? |

### What the runner must save for these (by 4 December)

One row per run in `results/<experiment>/runs.csv` (summaries committed, raw files ignored):

seed, ceiling index, memory, rounds, converged, cycle (as a short text string), cycle length, market price, per-firm average profit, Δ, Δ_c, at ceiling, below ceiling, and the punishment summary (tests, skipped, share paid off, average path).

The greedy choices for every run (450 small numbers each) are kept in the raw files in Google Drive, so any punishment test can be redone. For Figure 3, the price path of a chosen run is recorded by rerunning its seed (0.1 seconds), so it is not stored.
