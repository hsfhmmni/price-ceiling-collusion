# Running experiments on Kaggle

TODO (25 Nov-4 Dec): add the Kaggle notebook and `kernel-metadata.json`.

Plan: the notebook clones this repository, runs `experiments/run.py` with a config,
and saves batches so that a stopped session can resume. Credentials are NEVER stored here:
use Kaggle's own **Secrets** panel (Add-ons > Secrets), or `~/.kaggle/kaggle.json` on your computer.
