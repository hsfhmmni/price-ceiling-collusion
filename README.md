# Price Ceilings and Algorithmic Collusion

*Meet Me at the Ceiling? Price Ceilings as Focal Points for Tacit Collusion Between Q-Learning Pricing Agents*

**Author:** Hasif Hammani

> **Status:** setup stage. The market model, agents, experiments and website are being built. See [docs/timeline.md](docs/timeline.md).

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
| `experiments/` | Scripts that run the four experiments in resumable batches, plus Kaggle notebooks |
| `notebooks/` | A Google Colab quick-start that runs a small version in minutes and redraws figures |
| `analysis/` | Code that redraws every article figure from saved results |
| `results/` | Saved experiment summaries and the random seeds used |
| `figures/` | Every figure in the article |
| `web/` | The interactive website (plain HTML, CSS and JavaScript) |
| `tests/` | Automatic checks that the model matches the paper |
| `docs/` | Proposal, website blueprint, decision log, timeline and references |

## How to run each part

**Quick start (no installation):** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hsfhmmni/price-ceiling-collusion/blob/main/notebooks/quickstart_colab.ipynb) *(notebook content coming soon)*

**Cloud setup:** how to run the project on Kaggle and Colab, and how to keep keys safe, is in [docs/cloud-setup.md](docs/cloud-setup.md).

**On your own computer (light work only):**

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest                # runs the fast checks
```

**Full experiments:** these take hours and run on Kaggle Notebooks. See [docs/cloud-setup.md](docs/cloud-setup.md). *(Experiment code coming soon.)*

**Website:** <https://hsfhmmni.github.io/price-ceiling-collusion/>, published with GitHub Pages from the `web/` folder.

**Redraw figures from saved results:** `python analysis/make_figures.py`. *(Coming soon.)*

## Reproducibility

Every run uses a recorded random seed, so anyone can repeat it and get identical results. All settings are in `config/baseline.yaml`, and every design choice is explained in [docs/decisions.md](docs/decisions.md).

## Licence

Code: MIT. Text, figures and data: CC BY 4.0. See [LICENSE](LICENSE).

## Main reference

Calvano, E., Calzolari, G., Denicolò, V. and Pastorello, S. (2020). Artificial Intelligence, Algorithmic Pricing, and Collusion. *American Economic Review*, 110(10), 3267–3297. Full list: [docs/references.md](docs/references.md).
