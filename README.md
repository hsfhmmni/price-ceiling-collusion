# Price Ceilings and Algorithmic Collusion

*“Meet Me at the Ceiling?” Said No AIs EVER: Price Ceilings and Tacit Collusion Between AI Pricing Programs*

**Author:** Hasif Hammani

> **Where things stand (5 December 2026):** the market model and the learning programs are built, tested and match the published baseline. All four experiments have been run (62,000 runs, every one settled), and every figure and table is drawn from the results: 16 single-chart figures with titles that state their findings, and Tables A to E. Next come the written analysis and the article. The timeline is in [docs/timeline.md](docs/timeline.md).

## The question

Two pricing programs can learn to keep prices high together without ever exchanging a message. Economists call this **tacit collusion**. This project asks whether a government **price ceiling**, a maximum price set by law, makes that easier or harder.

The programs use **Q-learning**: they try prices, see what profit each one brings, and slowly settle on what works best. Calvano, Calzolari, Denicolò and Pastorello (2020) showed that two of these programs learn to charge well above the competitive price. This project rebuilds their market exactly and changes one thing: it adds a price ceiling, at every level between the competitive price and the monopoly price.

There are two ways it could go:
- A low ceiling might squeeze prices down and break up the collusion.
- A ceiling set *above* what the programs were charging might give them an obvious target to move up to, a **focal point**, and prices would rise.

## Progress so far

| Part | Status |
|---|---|
| Market model | Done. Competitive price 1.4729 and monopoly price 1.9250, the same as Calvano et al. (2020) |
| Learning programs | Done. Compiled with Numba, so one run takes about a tenth of a second |
| Baseline check | **Passed on 13 Nov.** Over 300 runs the average profit gain was 0.858 and the average price 1.799, and every run settled. An independent replication (Schildknecht, 2026) reports 0.863 and 1.802. Details in [results/checkpoint_2026-11-13.md](results/checkpoint_2026-11-13.md) |
| First pilots | Done, see [results/pilot_2026-11-12.md](results/pilot_2026-11-12.md) |
| Batch runner and Colab notebook | Done 13 Nov. Runs in parallel, saves as it goes and picks up where it stopped |
| The four experiments | **Done 4 Dec.** Baseline, ceiling sweep, programs without memory and training-effect check, 62,000 runs (punishment tests come with every run). The baseline ran on Colab and the other three on a laptop, from the same code and seeds; the same seeds give identical results on both. Baseline profit gain 0.848. Details in [results/runs_2026-12-04.md](results/runs_2026-12-04.md) |
| Figures and tables | **Done 4–5 Dec from the full results.** `python -m analysis.make_figures` draws Figures 1–7 and S1–S4 (one chart per picture, in Ubuntu, each title stating its finding) and writes Tables A to E to `results/tables/`. A layout check runs on every figure (no colons, overlaps or text on lines) |
| Website | The live simulator works: pick a ceiling, watch two programs learn in your browser, then force a price cut. Its model is tested against the Python one. The Story page has pictures; Replay and Results are waiting for real results. Not online while the repository is private |
| Article | Proposal written. Guidelines in [docs/article-guidelines.md](docs/article-guidelines.md); references in APA 7th style |
| Automatic tests | 110 tests, run on every upload |

## What's in the repository

| Folder | What you'll find |
|---|---|
| `config/` | Every model setting, in one file (`baseline.yaml`) |
| `model/` | The market, the learning programs, the price ceiling, the simulation and the measurements, in Python |
| `experiments/` | The scripts that run the four experiments in batches, and the Colab notebook that runs them |
| `notebooks/` | A Colab quick start that runs a small version in about a minute and draws two figures |
| `analysis/` | The code that draws every figure and table from saved results |
| `results/` | Experiment summaries with their random seeds, plus the pilot and checkpoint notes |
| `figures/` | The article's figures |
| `web/` | The interactive website (plain HTML, CSS and JavaScript) |
| `tests/` | Automatic checks that the model matches the paper |
| `docs/` | The proposal, the website plan, the **analysis plan** (the rules for judging results, written before the experiments), the decision log, the timeline, the article guidelines and the references |

## How to run it

**Quick start, nothing to install:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hsfhmmni/price-ceiling-collusion/blob/main/notebooks/quickstart_colab.ipynb). It takes about a minute. While the repository is private, the button only works for people with access.

**Running it in the cloud:** [docs/cloud-setup.md](docs/cloud-setup.md) explains how to use Google Colab while the repository is private, and how to keep keys safe.

**On your own computer (light work only):**

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest                # the automatic checks (about 30 seconds)
python -m model.market          # prints the benchmark prices and the ceiling table
python -m experiments.pilot     # a 100-run pilot with no ceiling (about 10 seconds)
python -m experiments.pilot --ceiling 9 --runs 200   # a pilot under a ceiling
python -m experiments.pilot --memory 0               # programs without memory
```

**The full experiments** are 62,000 runs, 2,000 for each setting, across four experiments. They run with the batch runner, either on Google Colab (about 5 hours on its free 2-core machine) or on a computer with many cores (about 15 minutes on 16 threads). The same seeds give the same results on either:

```bash
python -m experiments.run baseline            # or ceiling_sweep, memoryless, training_check
python -m experiments.run status baseline     # how far it has got
python -m experiments.run combine baseline    # writes results/baseline/runs.csv and summary.csv
```

On Colab, open [experiments/colab/run_experiments.ipynb](experiments/colab/run_experiments.ipynb). It saves every batch to Google Drive, so if the session stops, running it again carries on from the last finished batch. The steps are in [docs/cloud-setup.md](docs/cloud-setup.md).

**The website** lives in `web/` and will be published with GitHub Pages once the repository is public. To look at it now, run `python -m http.server 8765 --directory web` and open <http://localhost:8765>. F1–F5 (or 1–5) switch pages.

**Figures from saved results:** `python -m analysis.make_figures`. Add `--results <folder>` to read results from somewhere else, such as the Google Drive folder.

## Repeating the results

Every run uses a recorded random seed, set inside the compiled code, and each setting has its own block of seeds, so no two settings share one. Anyone can repeat a run and get exactly the same numbers, and a test checks that they do. All the settings are in `config/baseline.yaml`, and the reason for every design choice is in [docs/decisions.md](docs/decisions.md).

## Licence

Code: MIT. Text, figures and data: CC BY 4.0. See [LICENSE](LICENSE).

## Main reference

Calvano, E., Calzolari, G., Denicolò, V., & Pastorello, S. (2020). Artificial intelligence, algorithmic pricing, and collusion. *American Economic Review, 110*(10), 3267–3297. https://doi.org/10.1257/aer.20190623. The full list is in [docs/references.md](docs/references.md).
