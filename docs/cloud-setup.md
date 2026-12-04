# Running the project in the cloud: Google Colab

Nothing heavy runs on a personal computer. Anything that takes more than about a minute, meaning the full experiments and the quick-start notebook, runs on **Google Colab**, which is free and only needs a Google account.

| What | Where | How long |
|---|---|---|
| Full experiments (62,000 runs) | `experiments/colab/run_experiments.ipynb` | about 5 hours on Colab's free 2-core machine (measured 4 Dec 2026); about 15 minutes on a 16-thread computer |
| Quick start | `notebooks/quickstart_colab.ipynb` | about a minute (20 runs at each of 4 settings, plus two figures) |

## How the pieces fit

Everything sits in one Google Drive folder, **`MyDrive/price-ceiling-collusion/`**:

| File | What it is |
|---|---|
| `run_experiments.ipynb` | The experiment notebook. Double-click it in Drive to open it in Colab |
| `code.zip` | A snapshot of the project code (committed files only, no keys). The notebook unpacks it |
| `results/` | Made by the notebook: every finished batch, then a `runs.csv` and `summary.csv` for each experiment |

Since the code comes from your own Drive, you **don't need a GitHub key**, even though the repository is private.

---

## Running the experiments

1. Open **Google Drive → My Drive → price-ceiling-collusion** and double-click **`run_experiments.ipynb`**. If Drive asks which app to use, pick **Google Colaboratory**.
2. In Colab, choose **Runtime → Change runtime type → CPU → Save**.
3. Choose **Runtime → Run all**.
4. When Colab asks to connect to Google Drive, click **Connect to Google Drive** and allow it. The notebook needs this to read `code.zip` and save the results.
5. Leave the browser tab open while it works. The cells, in order:
   1. connect to Drive
   2. unpack the code and print which version it is
   3. a quick check that the model still matches the paper (a few seconds)
   4. a timed pilot that estimates how long the whole thing will take (about a minute)
   5. the full experiments (about 5 hours; if Colab disconnects, see below)
   6. a final check that every batch finished

**If Colab disconnects,** reconnect and choose **Runtime → Run all** again. Every finished batch of 50 runs is already saved in Drive, so it gets skipped.

## Getting the results back

1. In Drive, open `price-ceiling-collusion/results/`. Each experiment has its own folder (`baseline`, `ceiling_sweep`, `memoryless`, `training_check`) with a `runs.csv` and a `summary.csv`.
2. Copy those two files for each experiment into the project's `results/<experiment>/` folder, and commit them.
3. Leave the raw files (`raw/`, `batches/`, `manifest.json`) in Drive. `.gitignore` keeps them out of Git, and they can be rebuilt exactly from the seeds.

## When the code changes

`code.zip` is a snapshot, so after any code change it needs replacing with a fresh one made from the latest commit. On this computer, Google Drive for desktop mirrors My Drive at `G:\My Drive`, so copying the file there uploads it:

```bash
git archive --format=zip --prefix=price-ceiling-collusion/ --add-virtual-file="price-ceiling-collusion/BUNDLE.txt:Code snapshot of commit $(git rev-parse --short HEAD)" -o code.zip HEAD
```

```bash
cp code.zip "/g/My Drive/price-ceiling-collusion/code.zip" && rm code.zip
```

The notebook in the Drive folder is a copy of `experiments/colab/run_experiments.ipynb`. If that changes, copy it across the same way.

The notebook prints which commit the snapshot came from, so you can always tell which version ran.

---

## Backup plan: downloading from GitHub with a read-only key

You only need this if `code.zip` is missing. The notebook then downloads the code from the private repository, using a key stored in Colab.

1. **Make the key.** GitHub calls it a *fine-grained personal access token*: profile picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**. Call it `colab-read-price-ceiling`, set it to expire in 60 days, choose **Only select repositories** → `price-ceiling-collusion`, and set **Contents** to **Read-only** with everything else on *No access*.
2. **Store it in Colab.** Click the key icon in the left sidebar → **Add new secret**, name it `GITHUB_TOKEN`, paste the key as the value and switch on **Notebook access**. Never put it in a file, a cell or a chat.
3. If it ever leaks, delete it on GitHub and make a new one. All it can do is read your code.

## Rules for keys

- With the Drive method, the project uses **no keys at all**.
- Never put a key in the project folder, a notebook cell, an issue or a chat.
- As a safety net, `.gitignore` blocks files that look like keys (`.env`, `access_token`, and anything with "token" or "secret" in the name).
