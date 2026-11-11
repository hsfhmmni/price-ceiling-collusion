"""Run an experiment config in resumable batches.

Planned usage:  python experiments/run.py experiments/configs/ceiling_sweep.yaml

TODO (25 Nov-4 Dec):
- Load config/baseline.yaml, then apply the experiment config's overrides.
- Split runs into batches; seed of run i = base_seed + i.
- After each batch, save results and append finished run ids to a progress file,
  so a stopped Kaggle session resumes where it left off.
- Use all processor cores.
"""
