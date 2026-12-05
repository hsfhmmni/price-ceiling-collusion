# Results

What is committed here, per experiment (`baseline`, `ceiling_sweep`, `memoryless`, `training_check`):

- `<experiment>/runs.csv`: one row per run, with its random seed, so any run can be repeated exactly.
- `<experiment>/summary.csv`: one row per setting (averages with 95% confidence intervals).
- `tables/`, written by `python -m analysis.make_figures`:
  - `main_results.csv` (Table A): every setting's averages, shares and punishment results in one place;
  - `focal_test.csv` (Table B): the focal-point test (H1) at all 13 ceilings, with Holm-adjusted p-values;
  - `checkpoint.csv` (Table C): this project's baseline beside Calvano et al. and Schildknecht;
  - `training_check.csv` (Table D): the training-effect check against the sweep;
  - `h2_delta_c.csv` (Table E): H2, Δ_c at each ceiling against the no-ceiling Δ.
- `pilot_*.md` and `checkpoint_*.md`: dated notes on the small pilot runs and the replication checkpoint.
- `runs_2026-12-04.md`: the record of the full experiments, including where each one ran.

Not committed (reproducible from the seeds): batch files, manifests and the raw files with both agents' final choices (`raw/*.npz`). The punishment figure needs those raw files. All four experiments' raw and batch files are backed up in Google Drive (`MyDrive/price-ceiling-collusion/results/`).

How results get here: either run the Colab notebook (see `docs/cloud-setup.md`) and copy each experiment's `runs.csv` and `summary.csv` from Google Drive into this folder, or run `python -m experiments.run <experiment>` and then `combine` on a computer, which writes them here directly.
