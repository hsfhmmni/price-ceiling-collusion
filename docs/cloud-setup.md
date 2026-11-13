# Running the project in the cloud: Kaggle and Google Colab

This project does no heavy computing on a personal computer. Two free cloud services do it instead:

| Service | Used for | Free allowance |
|---|---|---|
| **Kaggle Notebooks** | The full experiments | 4 processor cores, sessions of up to 12 hours |
| **Google Colab** | The quick-start notebook | A few hours per session; stops when idle |

**The repository is currently private** (decided 13 November 2026). A private repository can only be downloaded by someone signed in with access, so each cloud notebook needs a **read-only key** to fetch the code. This guide shows how to make one key that can only *read* this one repository, and where to keep it so it never appears in a file or a chat.

---

## Part 0. Make one read-only GitHub key (once)

GitHub calls this a *fine-grained personal access token*.

1. On GitHub, open your profile picture → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Fill in:
   - **Name:** `cloud-read-price-ceiling`
   - **Expiration:** the shortest that covers your work, for example 60 days (past 2 January).
   - **Repository access:** *Only select repositories* → `price-ceiling-collusion`.
   - **Permissions → Repository permissions → Contents:** *Read-only*. Leave everything else as *No access*.
3. Click **Generate token**. GitHub shows it **once**. Do not save it in a file, a note or a chat. Go straight to Part 1 or 2 and paste it into the service's **Secrets** panel.

If you lose it, just make a new one. If it is ever exposed, go back to the same page and click **Delete** (or **Revoke**). Because it can only read one repository, the worst a leaked copy can do is read your code.

---

## Part 1. Google Colab (quick start)

**Store the key once:** in any Colab notebook, click the **key icon** (Secrets) in the left sidebar → **Add new secret** → Name `GITHUB_TOKEN`, Value = the key → switch on **Notebook access**.

**Open the quick-start notebook:** Colab → **File → Open notebook → GitHub** tab → tick **Include private repos** → sign in to GitHub when asked → choose `hsfhmmni/price-ceiling-collusion` → `notebooks/quickstart_colab.ipynb`.

The notebook's first cell will download the code using the stored key, without printing it:

```python
from google.colab import userdata
token = userdata.get("GITHUB_TOKEN")
!git clone -q https://x-access-token:{token}@github.com/hsfhmmni/price-ceiling-collusion.git
%cd price-ceiling-collusion
!git remote set-url origin https://github.com/hsfhmmni/price-ceiling-collusion.git
!pip install -q -r requirements.txt
```

The `set-url` line removes the key from the downloaded copy's settings straight away.

**Note:** the README's *Open in Colab* button only works for people who have access to the repository while it is private.

---

## Part 2. Kaggle (full experiments)

### One-time account setup

1. Sign in at <https://www.kaggle.com>.
2. **Verify your phone number** under *Settings*. Kaggle only lets notebooks use the internet after phone verification.

### Store the key in Kaggle

In a Kaggle notebook: **Add-ons → Secrets → Add a new secret** → Label `GITHUB_TOKEN`, Value = the key → tick the box to **attach it to this notebook**.

### Running an experiment

1. *Create → New Notebook*. In the right-hand panel set **Accelerator: None** (the model runs on processor cores), **Internet: On**, **Persistence: Files only**.
2. First cell:

   ```python
   from kaggle_secrets import UserSecretsClient
   token = UserSecretsClient().get_secret("GITHUB_TOKEN")
   !git clone -q https://x-access-token:{token}@github.com/hsfhmmni/price-ceiling-collusion.git
   %cd price-ceiling-collusion
   !git remote set-url origin https://github.com/hsfhmmni/price-ceiling-collusion.git
   !pip install -q -r requirements.txt
   ```

3. Run the experiments with the ready-made notebook `experiments/kaggle/run_experiments.ipynb` (steps in `experiments/kaggle/README.md`), or by hand:

   ```python
   !python -m experiments.run baseline --out /kaggle/working/results
   !python -m experiments.run combine baseline --out /kaggle/working/results
   ```

4. For long runs, click **Save Version → Save & Run All (Commit)**. It runs in the background, so you can close the browser. Anything written to `/kaggle/working/` appears in the version's **Output** tab.
5. Download the output and commit the result summaries to `results/` from your own computer.

**Sharing a Kaggle notebook:** Kaggle never shares secret values, even if you make a notebook public, but keep experiment notebooks **private** anyway.

**If a session stops:** the experiment runner saves after every batch and records finished runs. Start a new session and run the same command; it continues where it stopped.

### Optional: controlling Kaggle from your computer

Only needed if we later send notebooks to Kaggle from the command line. Use Kaggle's browser sign-in, which saves the login in your home folder (`C:\Users\<you>\.kaggle\`), outside the project:

```bash
.venv\Scripts\kaggle auth login
```

The project's `.gitignore` blocks `kaggle.json`, `access_token`, `.env` and files with "token" or "secret" in their names, as a safety net.

---

## Where results go

```
Kaggle run  ──►  Output tab  ──►  download  ──►  results/ on your computer  ──►  git commit + push
```

Results flow back through your own computer, so the cloud key only ever needs to **read**. Large raw files stay out of Git (see `.gitignore`); only summaries and the seeds used are committed.

## When the repository becomes public again

Delete the GitHub key (Part 0), remove `GITHUB_TOKEN` from the Colab and Kaggle Secrets, and go back to a plain `git clone https://github.com/hsfhmmni/price-ceiling-collusion.git`.
