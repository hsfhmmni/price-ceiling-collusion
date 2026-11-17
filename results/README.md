# Results

What is committed here, per experiment (`baseline`, `ceiling_sweep`, `memoryless`, `training_check`):

- `<experiment>/runs.csv`: one row per run, with its random seed, so any run can be repeated exactly.
- `<experiment>/summary.csv`: one row per setting (averages with 95% confidence intervals).
- `tables/focal_test.csv`: the focal-point test at each ceiling, written by `python -m analysis.make_figures`.
- `pilot_*.md` and `checkpoint_*.md`: dated notes on the small pilot runs and the replication checkpoint.

Not committed (kept in Google Drive, and reproducible from the seeds): batch files, manifests and the raw files with both agents' final choices (`raw/*.npz`). The punishment figure needs those raw files.

How results get here: run the Colab notebook (see `docs/cloud-setup.md`), then copy each experiment's `runs.csv` and `summary.csv` from Google Drive into this folder.
