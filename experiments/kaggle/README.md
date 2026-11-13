# Running the experiments on Kaggle

Notebook: [`run_experiments.ipynb`](run_experiments.ipynb). Setup (account, phone verification, the read-only GitHub key) is in [docs/cloud-setup.md](../../docs/cloud-setup.md).

## Steps

1. On Kaggle: **Create → New Notebook → File → Import notebook**, and upload `run_experiments.ipynb`.
2. Right-hand panel: **Accelerator None**, **Internet On**, **Persistence Files only**; **Add-ons → Secrets**: attach `GITHUB_TOKEN`.
3. Run cells 1–3 (download, quick check, timed pilot). The pilot prints a time estimate for everything.
4. **Save Version → Save & Run All (Commit)** to run the full experiments in the background.
5. When it finishes, download `results.zip` from the version's **Output** tab and unzip it into the project's `results/` folder.
6. Commit only `results/<experiment>/runs.csv` and `summary.csv`. `.gitignore` already keeps raw files, batches and manifests out.

## What runs

| Experiment | Settings | Runs |
|---|---|---|
| `baseline` | no ceiling, memory 1 | 1,000 |
| `ceiling_sweep` | ceilings at grid points 1–13, memory 1 | 13,000 |
| `memoryless` | ceilings 1–13 and none, memory 0 | 14,000 |

Punishment tests need no separate runs: each run's summary includes them, and the saved choices in `raw/` allow the full average responses to be drawn later.

Measured on a laptop: about 0.14 s per run including the punishment test, so about 65 minutes on one core, roughly 15–20 minutes on Kaggle's 4 cores. The pilot cell measures the real figure.

**If the session stops:** run cell 4 again. Each finished batch of 50 runs is already saved and is skipped.

Credentials are **never** stored in this repository: the notebook reads `GITHUB_TOKEN` from Kaggle Secrets and removes it from the downloaded copy's settings straight away.
