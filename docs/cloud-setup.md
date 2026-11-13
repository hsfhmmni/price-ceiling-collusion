# Running the project in the cloud: Google Colab

This project does no heavy computing on a personal computer. **Google Colab** runs everything that takes longer than about a minute: the full experiments and the quick-start notebook. (Kaggle was dropped from the plan on 13 November 2026; see the decision log.)

| What | Where | Time |
|---|---|---|
| Full experiments (28,000 runs) | `experiments/colab/run_experiments.ipynb` | about 35–45 minutes on Colab's free 2-core machine |
| Quick start | `notebooks/quickstart_colab.ipynb` | minutes (content coming) |

Colab is free, needs only a Google account, and needs **no phone verification**.

**The repository is private** (decided 13 November 2026), so Colab needs a **read-only key** to download the code. Part 0 makes one key that can only *read* this one repository; Part 1 stores it where it never appears in a file or a chat.

---

## Part 0. Make one read-only GitHub key (once)

GitHub calls this a *fine-grained personal access token*.

1. On GitHub: profile picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Fill in:
   - **Name:** `colab-read-price-ceiling`
   - **Expiration:** 60 days (past 2 January).
   - **Repository access:** *Only select repositories* → `price-ceiling-collusion`.
   - **Permissions → Repository permissions → Contents:** *Read-only*. Leave everything else as *No access*.
3. Click **Generate token**. GitHub shows it **once**. Do not save it in a file, a note or a chat: go straight to Part 1 and paste it into Colab's Secrets panel.

If you lose it, make a new one. If it is ever exposed, **Delete** it on the same GitHub page. It can only read your code, so a leaked copy cannot change anything.

---

## Part 1. Store the key in Colab (once)

1. Open <https://colab.research.google.com> and sign in with your Google account.
2. Open any notebook, then click the **key icon** (Secrets) in the left sidebar.
3. **Add new secret** → Name `GITHUB_TOKEN`, Value = the key → switch **Notebook access** on.

Colab keeps secrets with your Google account, so every notebook you open can use the key after you switch on its notebook access.

---

## Part 2. Run the experiments

1. **Open the notebook.** Either:
   - Colab → **File → Open notebook → GitHub** tab → tick **Include private repos** → sign in to GitHub if asked → choose `hsfhmmni/price-ceiling-collusion` → `experiments/colab/run_experiments.ipynb`; or
   - Colab → **File → Upload notebook** → choose `experiments/colab/run_experiments.ipynb` from your computer.
2. **Runtime → Change runtime type → CPU.** A graphics card does not help this model.
3. In the key panel, make sure `GITHUB_TOKEN` has **Notebook access** on for this notebook.
4. Run the cells in order:
   1. **Connect Google Drive.** Colab asks for permission; allow it. Results are saved in `MyDrive/price-ceiling-collusion/results/`.
   2. **Download the code** using the key. The key is never printed and is removed from the downloaded copy's settings straight away.
   3. **Quick check** (seconds): the model still matches the paper.
   4. **Timed pilot** (about a minute): prints an estimate for all 28,000 runs.
   5. **Full experiments**: about 35–45 minutes. **Keep the browser tab open.**
   6. **Status check**: confirms every batch finished.

**If Colab disconnects:** reconnect, run cells 1 and 2 again, then cell 5. Every finished batch of 50 runs is already in your Drive and is skipped.

## Part 3. Bring the results home

The results are in Google Drive: `MyDrive/price-ceiling-collusion/results/<experiment>/`.

1. From each experiment folder (`baseline`, `ceiling_sweep`, `memoryless`), download `runs.csv` and `summary.csv`.
2. Put them in the project at `results/<experiment>/`.
3. Commit those two files per experiment. The raw files (`raw/`, `batches/`, `manifest.json`) stay in Drive; `.gitignore` keeps them out of Git, and they can be recreated exactly from the seeds.

---

## Keys: the rules

- The only key this project uses is the **read-only GitHub key**, kept in Colab's Secrets panel.
- Never put a key in the project folder, a notebook cell, an issue or a chat.
- `.gitignore` blocks files named like keys (`.env`, `access_token`, anything with "token" or "secret" in the name) as a safety net.
- **If a key is ever exposed:** delete it on GitHub and make a new one. Deleting a committed file does not remove it from Git history, so deleting the key itself is the real fix.

## When the repository becomes public again

Delete the GitHub key (Part 0), remove `GITHUB_TOKEN` from Colab's Secrets, and download the code with a plain `git clone https://github.com/hsfhmmni/price-ceiling-collusion.git`.
