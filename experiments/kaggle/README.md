# Running experiments on Kaggle

Step-by-step setup is in [docs/cloud-setup.md](../../docs/cloud-setup.md).

TODO (25 Nov–4 Dec): add the Kaggle notebook and `kernel-metadata.json`.

The notebook clones this public repository (no token needed), runs `experiments/run.py` with a config, and saves after every batch to `/kaggle/working/`, so a stopped session can resume. Results are downloaded from the notebook's Output tab and committed to `results/` from a personal computer.

Credentials are **never** stored in this repository. Use Kaggle's browser sign-in (`kaggle auth login`), which saves to your home folder, or Kaggle's *Add-ons → Secrets* panel inside a notebook.
