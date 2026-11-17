# Price Ceilings and Algorithmic Collusion

*Meet Me at the Ceiling? Price Ceilings as Focal Points for Tacit Collusion Between Q-Learning Pricing Agents*

**Author:** Hasif Hammani

> **Status (13 November 2026):** the market model and Q-learning agents are built and tested, and the **baseline replication checkpoint has passed**. Next: the full experiments on Google Colab. See [docs/timeline.md](docs/timeline.md).

## Progress so far

| Part | Status |
|---|---|
| Market model | Done. Competitive price 1.4729 and monopoly price 1.9250, matching Calvano et al. (2020) |
| Q-learning agents | Done. Compiled with Numba for speed, about 0.1 seconds per run |
| Baseline checkpoint | **Passed on 13 Nov.** Over 300 runs: average profit gain 0.858, average price 1.799, all runs converged. Schildknecht's (2026) independent replication reports 0.863 and 1.802. See [results/checkpoint_2026-11-13.md](results/checkpoint_2026-11-13.md) |
| First pilots | Done. See [results/pilot_2026-11-12.md](results/pilot_2026-11-12.md) |
| Website | Live simulator working (17 Nov): choose a ceiling, watch two programs learn in your browser, then force a price cut. The browser model is tested against the Python model. The Story page has drawn pictures; Replay and Results wait for the experiment results. Not online while the repository is private |
| Batch runner and Colab notebook | Done 13 Nov: resumable, parallel, tested |
| Ceiling sweep, memoryless control, training-effect check, punishment tests | Ready to run on Colab |
| Figure script | Done 17 Nov: `python -m analysis.make_figures` draws Figures 2–7 and the focal-point table from saved results (tested on small test results) |
| Article | Not started. Guidelines noted in [docs/article-guidelines.md](docs/article-guidelines.md); references in APA 7th style |
| Automatic tests | 102 tests, run on every upload |

## What this project asks

Can a government **price ceiling** (a maximum legal price) make it easier or harder for two pricing programs to keep prices high together without ever communicating? That is called **tacit collusion**.

The programs are **Q-learning agents**: they learn by trial and error which prices earn the most profit. Calvano, Calzolari, Denicolò and Pastorello (2020) showed that two such agents learn to charge prices well above the competitive level. This project reproduces their setup exactly and adds one change: a price ceiling, tested at every level between the competitive price and the monopoly price.

Two outcomes are possible:
- A low ceiling may squeeze prices down and break the collusion.
- A ceiling set *above* what the agents were charging may hand them an obvious target to move up to, called a **focal point**, so prices rise.

## What is in this repository

| Folder | Contents |
|---|---|
| `config/` | Every model setting, in one file (`baseline.yaml`) |
| `model/` | The market, Q-learning agents, price ceiling, simulation and measurements, in Python |
| `experiments/` | Scripts that run the four experiments in resumable batches, plus the Colab notebook that runs them |
| `notebooks/` | A Google Colab quick-start that runs a small version in minutes and redraws figures |
| `analysis/` | Code that redraws every article figure from saved results |
| `results/` | Saved experiment summaries and the random seeds used; pilot and checkpoint reports |
| `figures/` | Every figure in the article |
| `web/` | The interactive website (plain HTML, CSS and JavaScript) |
| `tests/` | Automatic checks that the model matches the paper |
| `docs/` | Proposal, website blueprint, **analysis plan** (rules and figures fixed before the experiments), decision log, timeline, article guidelines and references (APA style) |

## How to run each part

**Quick start (no installation):** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hsfhmmni/price-ceiling-collusion/blob/main/notebooks/quickstart_colab.ipynb) *(about a minute: a small real experiment and two figures; while the repository is private, the button works only for people with access)*

**Cloud setup:** how to run the project on Google Colab while the repository is private, and how to keep keys safe, is in [docs/cloud-setup.md](docs/cloud-setup.md).

**On your own computer (light work only):**

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest                # runs the fast checks (a few seconds)
python -m model.market          # prints the benchmark prices and the ceiling table
python -m experiments.pilot     # 100-run baseline pilot (about 10 seconds)
python -m experiments.pilot --ceiling 9 --runs 200   # pilot under a ceiling
python -m experiments.pilot --memory 0               # memoryless agents
```

**Full experiments:** 62,000 runs (2,000 per setting) in four experiments (baseline, ceiling sweep, memoryless control, training-effect check), run on Google Colab with the resumable batch runner:

```bash
python -m experiments.run baseline            # or ceiling_sweep, memoryless, training_check
python -m experiments.run status baseline     # progress
python -m experiments.run combine baseline    # results/baseline/runs.csv and summary.csv
```

On Colab, use [experiments/colab/run_experiments.ipynb](experiments/colab/run_experiments.ipynb), which saves every batch to Google Drive (steps in [docs/cloud-setup.md](docs/cloud-setup.md)). If a session stops, the same command resumes from the last finished batch.

**Website:** plain HTML, CSS and JavaScript in `web/`, to be published with GitHub Pages. Publishing is paused while the repository is private. To preview it on your computer, run `python -m http.server 8765 --directory web` and open <http://localhost:8765>. Press F1–F5, or 1–5, to switch pages.

**Redraw figures from saved results:** `python -m analysis.make_figures` (add `--results <folder>` to read results from somewhere else, such as the Google Drive folder).

## Reproducibility

Every run uses a recorded random seed, set inside the compiled code, and every setting has its own block of seeds so no two settings share one, so anyone can repeat it and get identical results; a test checks this. All settings are in `config/baseline.yaml`, and every design choice is explained in [docs/decisions.md](docs/decisions.md).

## Licence

Code: MIT. Text, figures and data: CC BY 4.0. See [LICENSE](LICENSE).

## Main reference

Calvano, E., Calzolari, G., Denicolò, V., & Pastorello, S. (2020). Artificial intelligence, algorithmic pricing, and collusion. *American Economic Review, 110*(10), 3267–3297. https://doi.org/10.1257/aer.20190623 Full list: [docs/references.md](docs/references.md).
