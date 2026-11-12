# Decision log

Every design decision is recorded here with its date and reason. Newest at the bottom.

| Date | Decision | Reason |
|---|---|---|
| 2026-11-11 | Reproduce the baseline of Calvano et al. (2020) exactly; the price ceiling is the only change. | Any difference in results can then be traced to the ceiling, not to a different setup. |
| 2026-11-11 | Ceiling by **removal**, not clipping: prices above the ceiling are removed from both agents' choices; the 15-price grid never changes. | Clipping maps several options onto the ceiling price, so random exploration lands there more often. That alone could make prices bunch at the ceiling and look like a focal point. |
| 2026-11-11 | Report the ceiling-adjusted profit gain Δ_c = (π̄ − π_N) / (π_M(c) − π_N) alongside the ordinary Δ. | A low ceiling lowers prices just by forbidding high ones. Δ_c measures collusion against the best outcome the ceiling still allows. |
| 2026-11-11 | Label every ceiling as **binding** (below the price reached with no ceiling) or **nonbinding**. | Bunching at a binding ceiling proves nothing; only bunching at a nonbinding ceiling is evidence of a focal point. |
| 2026-11-11 | Four experiments in priority order: baseline, ceiling sweep, memoryless control (k = 0), punishment tests at 4–5 ceilings. | Later experiments shrink first if time runs short. |
| 2026-11-11 | **Ceiling levels = grid points 1 to 13, plus no ceiling (14 settings).** | A benchmark check showed p_N ≈ 1.4729 and p_M ≈ 1.9250 are not grid points. Only 11 grid points (2–12, prices 1.505–1.893) lie strictly between them. Point 1 (1.4665) is just below p_N; point 13 (1.9314) is just above p_M. Including both covers the full range and adds an extra nonbinding test. |
| 2026-11-11 | At grid point 1, Δ_c is reported as "not applicable"; at grid point 2 it is flagged "unreliable". | At point 1 the best allowed profit is below the competitive profit, so the Δ_c denominator is negative. At point 2 the denominator is tiny, so small noise gives huge swings. |
| 2026-11-11 | Dhanda (2026) caps of 1.55–1.90 are compared using grid points 3–4 (1.544, 1.583) and 12 (1.893). | These are the nearest grid points; exact prices differ slightly and this is stated in the article. |
| 2026-11-11 | Every run has a recorded seed (base_seed + run index); results are saved in batches with a record of finished runs. | Anyone can repeat a run exactly, and a stopped Kaggle session can resume. |
| 2026-11-11 | All settings live in `config/baseline.yaml`; p_N and p_M are computed, never hard-coded. | Nothing is written twice, so nothing can disagree. |
| 2026-11-11 | Heavy computing runs on Kaggle (full experiments) and Google Colab (quick-start); the local computer only runs tests that finish in seconds. | The project has no computing budget and the local computer is for storage and light tooling. |
| 2026-11-11 | Licence: MIT for code; CC BY 4.0 for text, figures and data. | Both are permissive and only require credit, which suits an open research project. |
| 2026-11-11 | Website: plain HTML, CSS and JavaScript with no build step, hosted on GitHub Pages. | Free hosting and nothing to compile. |
| 2026-11-12 | Kaggle and Colab clone the public repository; Kaggle results are downloaded from the Output tab and committed from a personal computer, not pushed from Kaggle. | No GitHub token ever needs to be stored in a cloud notebook, which removes the main way a key could leak. |
| 2026-11-12 | p_N is found by solving the logit first-order condition p − c = μ / (1 − q) with a root-finder (Brent's method); p_M by maximising joint profit at a common price. | Both are standard, exact to about 10⁻¹², and checked by tests that no one-firm deviation beats p_N and no nearby price pair beats p_M. |
| 2026-11-12 | π_M(c) is the best per-firm profit over **grid prices** at or below the ceiling, with both firms charging the same price. | Agents can only choose grid prices, so the best outcome a ceiling allows must also be on the grid. At ceiling 13 (1.9314) this equals the no-ceiling value, 0.3375. |
| 2026-11-12 | "Δ_c not applicable" is computed (π_M(c) ≤ π_N), and a test checks it agrees with the config list. | The flag follows the maths rather than a hand-typed list, so the two cannot drift apart. |
| 2026-11-12 | Kaggle sign-in on the personal computer, if ever needed, uses `kaggle auth login` (browser sign-in) rather than a copied key. | The author never handles the key, and it is saved outside the project folder. |
