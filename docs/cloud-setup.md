# Running the project in the cloud: Google Colab

This project does no heavy computing on a personal computer. **Google Colab** runs everything that takes longer than about a minute: the full experiments and the quick-start notebook. Colab is free and needs only a Google account.

| What | Where | Time |
|---|---|---|
| Full experiments (31,000 runs) | `experiments/colab/run_experiments.ipynb` | about 40–50 minutes on Colab's free 2-core machine |
| Quick start | `notebooks/quickstart_colab.ipynb` | about a minute (20 runs at each of 4 settings, plus two figures) |

## How it fits together

Everything lives in one Google Drive folder, **`MyDrive/price-ceiling-collusion/`**:

| File | What it is |
|---|---|
| `run_experiments.ipynb` | the experiment notebook; double-click it in Drive to open it in Colab |
| `code.zip` | a snapshot of the project code (only committed files, no keys); the notebook unpacks it |
| `results/` | created by the notebook: every finished batch, then `runs.csv` and `summary.csv` per experiment |

Because the code comes from your own Drive, **no GitHub key is needed**, even though the repository is private.

---

## Run the experiments

1. Open **Google Drive → My Drive → price-ceiling-collusion** and double-click **`run_experiments.ipynb`**. If Drive asks which app, choose **Google Colaboratory**.
2. In Colab: **Runtime → Change runtime type → CPU → Save**.
3. **Runtime → Run all.**
4. When Colab asks to connect to Google Drive, click **Connect to Google Drive** and allow it. The notebook needs this to read `code.zip` and to save results.
5. Keep the browser tab open. The cells:
   1. connect Drive;
   2. unpack the code and print which version it is;
   3. quick check that the model still matches the paper (seconds);
   4. timed pilot, which prints an estimate for all runs (about a minute);
   5. full experiments (about 40–50 minutes);
   6. status check that every batch finished.

**If Colab disconnects:** reconnect and choose **Runtime → Run all** again. Every finished batch of 50 runs is already in Drive and is skipped.

## Bring the results home

1. In Drive, open `price-ceiling-collusion/results/`. Each experiment folder (`baseline`, `ceiling_sweep`, `memoryless`, `training_check`) contains `runs.csv` and `summary.csv`.
2. Copy those two files per experiment into the project at `results/<experiment>/`, then commit them.
3. The raw files (`raw/`, `batches/`, `manifest.json`) stay in Drive. `.gitignore` keeps them out of Git, and they can be recreated exactly from the seeds.

## When the code changes

`code.zip` is a snapshot. After the code changes, a new snapshot is made from the latest commit and copied into the Drive folder. On this computer, Google Drive for desktop mirrors My Drive at `G:\My Drive`, so copying the file there uploads it:

```bash
git archive --format=zip --prefix=price-ceiling-collusion/ --add-virtual-file="price-ceiling-collusion/BUNDLE.txt:Code snapshot of commit $(git rev-parse --short HEAD)" -o code.zip HEAD
```

```bash
cp code.zip "/g/My Drive/price-ceiling-collusion/code.zip" && rm code.zip
```

The experiment notebook in the Drive folder is a copy of `experiments/colab/run_experiments.ipynb`; copy it again the same way if it changes.

The notebook prints the snapshot's commit, so you can see which version ran.

---

## Fallback: download from GitHub with a read-only key

Only needed if `code.zip` is missing. The notebook then downloads the code from the private repository using a key stored in Colab.

1. **Make the key** (GitHub calls it a *fine-grained personal access token*): profile picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**. Name `colab-read-price-ceiling`; expiry 60 days; **Only select repositories** → `price-ceiling-collusion`; **Contents: Read-only**, everything else *No access*.
2. **Store it in Colab**: key icon in the left sidebar → **Add new secret** → name `GITHUB_TOKEN`, value = the key → **Notebook access** on. Never put it in a file, a cell or a chat.
3. If it is ever exposed, delete it on GitHub and make a new one. It can only read your code.

## Keys: the rules

- With the Drive method, the project uses **no keys at all**.
- Never put a key in the project folder, a notebook cell, an issue or a chat.
- `.gitignore` blocks files named like keys (`.env`, `access_token`, anything with "token" or "secret" in the name) as a safety net.
