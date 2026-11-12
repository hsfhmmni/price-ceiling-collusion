# Running the project in the cloud: Kaggle and Google Colab

This project does no heavy computing on a personal computer. Two free cloud services do it instead:

| Service | Used for | Free allowance |
|---|---|---|
| **Kaggle Notebooks** | The full experiments (hours of computing) | 4 processor cores, sessions of up to 12 hours |
| **Google Colab** | The quick-start notebook anyone can open in one click | A few hours per session; stops when idle |

Both read the code straight from the public GitHub repository, so **neither needs a GitHub password or token**.

---

## Part 1. Google Colab (quick start)

Colab opens notebooks directly from GitHub. Nothing to install and no keys.

**Open the quick-start notebook:**

<https://colab.research.google.com/github/hsfhmmni/price-ceiling-collusion/blob/main/notebooks/quickstart_colab.ipynb>

The README has an **Open in Colab** button with the same link. The notebook's first cell will download the code:

```python
!git clone https://github.com/hsfhmmni/price-ceiling-collusion.git
%cd price-ceiling-collusion
!pip install -q -r requirements.txt
```

**Saving your changes to the notebook:** Colab edits are not saved back to GitHub automatically. Use *File → Save a copy in Drive* for experiments, and make lasting changes to `notebooks/quickstart_colab.ipynb` in the repository.

**Keys in Colab (only if ever needed):** use the **Secrets** panel (the key icon in the left sidebar). Add a secret by name, switch on *Notebook access*, and read it in code with:

```python
from google.colab import userdata
value = userdata.get("NAME_OF_SECRET")
```

The quick start needs no secrets.

---

## Part 2. Kaggle (full experiments)

### One-time account setup

1. Sign in at <https://www.kaggle.com>.
2. **Verify your phone number** under *Settings*. Kaggle only lets notebooks use the internet after phone verification, and our notebook needs the internet to download the code from GitHub.

### Running an experiment from the Kaggle website (no keys needed)

1. Go to *Create → New Notebook*.
2. In the right-hand panel, under *Session options*:
   - **Accelerator:** None. The model runs on processor cores; a graphics card (GPU) does not help.
   - **Internet:** On.
   - **Persistence:** *Files only*, so finished batches survive a restart.
3. In the first cell, download the code and install it:

   ```python
   !git clone https://github.com/hsfhmmni/price-ceiling-collusion.git
   %cd price-ceiling-collusion
   !pip install -q -r requirements.txt
   ```

4. Run an experiment (available from 25 November):

   ```python
   !python experiments/run.py experiments/configs/ceiling_sweep.yaml
   ```

5. For long runs, click **Save Version → Save & Run All (Commit)**. This runs the notebook in the background, so you can close the browser. Anything written to `/kaggle/working/` appears in the version's **Output** tab.
6. Download the output and commit the result summaries to `results/` from your own computer.

**If a session stops:** the experiment runner saves after every batch and records finished runs. Start a new session and run the same command; it continues where it stopped.

### Optional: controlling Kaggle from your computer

This is only needed later if we want to send notebooks to Kaggle from the command line (`kaggle kernels push`). Skip it until then.

The safest way to sign in is Kaggle's browser sign-in. You never see or copy a key:

```bash
.venv\Scripts\kaggle auth login
```

Kaggle stores the sign-in in your home folder (`C:\Users\<you>\.kaggle\`), which is **outside the project**, so it can never be committed.

If you instead download an API token from *Kaggle → Settings → API*:

- Save it only to `C:\Users\<you>\.kaggle\` (the `kaggle.json` or `access_token` file Kaggle names).
- Never put it in the project folder, and never paste it into a chat, an issue or a notebook cell.
- The project's `.gitignore` already blocks `kaggle.json`, `access_token`, `.env` and files with "token" or "secret" in the name, as a safety net.

**If a key is ever exposed:** go to *Kaggle → Settings → API* and click *Expire Token* (or the equivalent), then create a new one. Deleting a committed file does not remove it from Git history, so expiring the key is the only real fix.

### Keys inside a Kaggle notebook (only if ever needed)

Use *Add-ons → Secrets* in the notebook editor, attach the secret to the notebook, and read it with:

```python
from kaggle_secrets import UserSecretsClient
value = UserSecretsClient().get_secret("NAME_OF_SECRET")
```

Our experiments read public code and write to Kaggle's own output, so they need no secrets.

---

## Where results go

```
Kaggle run  ──►  Output tab  ──►  download  ──►  results/ on your computer  ──►  git commit + push
```

Large raw files stay out of Git (see `.gitignore`); only summaries and the seeds used are committed.
