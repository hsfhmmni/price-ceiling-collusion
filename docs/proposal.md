# Project Proposal on Price Ceilings and Algorithmic Collusion

11 November 2026 · Hasif Hammani

> Exported from the proposal document on 11 November 2026. Later change: all cloud computing runs on Google Colab (see the decision log). The timeline chart is summarised as a table.

## Summary

**Working title**

Meet Me at the Ceiling? Said No AI Ever

*Price Ceilings as Focal Points for Tacit Collusion Between Q-Learning Pricing Agents*

This project tests whether a government price ceiling makes it easier or harder for two artificial intelligence (AI) pricing programs to keep prices high without communicating. Two Q-learning agents (programs that learn which prices earn the most profit by trial and error) compete in a simulated market, first with no ceiling and then under every allowed ceiling level between the competitive price and the monopoly price.

The project delivers three things by 2 January 2027, namely a research article, a public GitHub repository (an online folder of code that anyone can download and rerun), and an interactive website that animates the agents learning prices in real time.

## A simple example

Imagine a city where only two cola brands are sold, say Coca-Cola and Pepsi, and each lets a pricing program set the price of a can every day. This is a made-up scenario to explain the idea, not a claim about either company.

1. **Competition.** Each program keeps undercutting the other to win customers, until a can costs close to the competitive price.
2. **Tacit collusion.** Both programs learn by trial and error that undercutting only starts a price war. They keep prices high together without ever exchanging a message.
3. **A price ceiling.** The government then sets a maximum price per can. A low maximum forces prices down. A maximum set above what the programs were charging might instead hand them an obvious target to move up to, so customers end up paying more. This project tests which of these happens.

Oil exporters in OPEC (the Organization of the Petroleum Exporting Countries) show the opposite case. Its members meet and openly agree on how much oil to produce, which is explicit coordination. This project studies coordination with no meeting and no message at all.

## Background and research gap

No published study we could find tests a regulatory price ceiling on reinforcement learning pricing agents (programs that learn from rewards by trial and error); that is the gap this project fills. This must be rechecked just before submission, because the field is moving fast (see Risks).

- **Collusion without talking.** Collusion is when competing firms keep prices high together instead of competing them down. Calvano, Calzolari, Denicolò and Pastorello (2020) showed in simulations that two Q-learning pricing agents learn to charge prices well above the competitive level, usually a little below the monopoly price, without ever communicating. When one agent cuts its price, the other answers with a short price war, then both return to high prices. This is tacit collusion, and it is hard to regulate because there is no agreement for the law to punish.
- **Evidence from real markets.** Assad, Clark, Ershov and Xu studied German petrol stations after pricing software spread in 2017. In areas with two stations, profit margins rose by 28% only when both stations adopted the software (working paper version, 2020).
- **Doubts about the evidence.** Not everyone agrees the high prices are true collusion. den Boer, Meylahn and Schinkel (2026) argue that some come from too little exploration rather than strategy, and Lopes de Moraes and De Losso (2026) question whether the punishments really deter price cuts. This project therefore includes a control experiment (see Experiments).
- **Price ceilings as focal points.** A price ceiling is a maximum legal price. A focal point is an obvious meeting point that lets players coordinate without talking. Knittel and Stango (2003) found that in the 1980s US credit card market, many card issuers charged exactly the legal interest-rate ceiling even where competition alone would have produced a lower rate, suggesting the ceiling served as a meeting point.
- **The closest study.** Dhanda (2026, an unreviewed preprint) used the same market as Calvano et al. but with large language model (LLM) pricing agents. When a cap was announced to the agents, they settled just below it and earned close to collusive profits. When an unannounced cap simply blocked higher prices, the effect largely disappeared.
- **Why Q-learning is a different test.** A Q-learning agent cannot read anything, so it can only ever experience the unannounced kind of cap, where higher prices are simply unavailable. Whether a learning algorithm, unlike an LLM, still coordinates on an unannounced ceiling is the open question.

## Research question and hypotheses

**Main question.** How does a price ceiling, set at different levels between the competitive price and the monopoly price, change the degree of tacit collusion between two Q-learning pricing agents?

The main question splits into three sub-questions.

1. At what ceiling level does the ceiling start to change how the agents behave, and does it ever push prices up rather than down?
2. Under a ceiling, are high prices still defended by punishment, which is the test that separates genuine collusion from a learning accident?
3. Is any effect real coordination, or just a mechanical result of removing price options?

Two kinds of ceiling must be kept apart. A **binding** ceiling sits below the price the agents reach with no ceiling, so it forces prices down. A **nonbinding** ceiling sits above that price and removes only options the agents were not using. Prices bunching at a binding ceiling prove nothing, because the agents have nowhere higher to go; only bunching at a nonbinding ceiling is evidence of a focal point. Knittel and Stango's evidence comes from nonbinding ceilings. The no-ceiling baseline (Experiment 1) shows which ceilings are which.

The hypotheses are as follows.

- **H1, focal point.** A nonbinding ceiling pulls prices up towards it. More runs settle at the ceiling price than settle at that same price with no ceiling, and profits rise compared with no ceiling.
- **H2, restriction.** A binding ceiling close to the competitive price leaves too little room above it, so coordination breaks down and Δc (defined below) falls.
- **H0, no effect.** Apart from removing prices, the ceiling changes nothing. The agents coordinate just as they do with no ceiling, and memoryless agents (the control) respond to the ceiling in the same way.

**Fair measurement.** A low ceiling lowers prices simply by forbidding high ones, which is not evidence about coordination. Collusion is therefore measured against the best profit possible under each ceiling, adapting Calvano et al.'s profit gain as shown below.

```latex
\Delta_c = \frac{\bar{\pi} - \pi_N}{\pi_M(c) - \pi_N}
```

Here π̄ is the agents' average profit per round once they have settled (averaged over the repeating pattern when their prices cycle), πN the profit at the competitive price, and πM(c) the highest profit each firm can earn when both charge the same allowed price under ceiling c. A value of 0 means fully competitive; 1 means the agents reach the best collusive outcome the ceiling allows. Calvano et al.'s ordinary profit gain, which uses the uncapped monopoly profit, is reported alongside it. Δc cannot be calculated for a ceiling at the competitive price, and is unreliable just above it because the bottom of the fraction is tiny; results there are reported with that warning.

## Method

The simulation copies Calvano et al.'s baseline market exactly, then adds a ceiling as the only change. The values below were checked against the paper's accepted manuscript and a 2026 study that reuses the same setup (Lopes de Moraes and De Losso).

**The market.** Two identical firms sell similar products. Each round, both choose a price and customers split between them by logit demand, a standard model in which the cheaper product wins more, but not all, customers. In the formula, qᵢ is firm i's share of customers and pᵢ its price; the other symbols are explained in the table below.

```latex
q_i = \frac{e^{(a_i - p_i)/\mu}}{\sum_{j=1}^{2} e^{(a_j - p_j)/\mu} + e^{a_0/\mu}}
```

| Setting | Meaning | Baseline value |
| --- | --- | --- |
| c | Cost of making one unit | 1 |
| a | Product quality | 2 |
| a0 | Appeal of buying nothing | 0 |
| μ | How easily customers switch | 0.25 |
| m | Number of price options | 15 |
| k | Rounds of memory | 1 |
| δ | Discount factor (patience) | 0.95 |
| α | Learning rate | 0.15 |
| β | Exploration decay | 4 × 10⁻⁶ |

**The agents.** Each agent keeps a Q-table, which holds, for every situation (both firms' prices last round) and every price option, an estimate of long-run profit. Each round it updates one entry as shown below.

```latex
Q(s,a) \leftarrow (1-\alpha)\,Q(s,a) + \alpha\left[\pi + \delta \max_{a'} Q(s',a')\right]
```

Here s is the current situation, a the price chosen, π the profit earned that round, s′ the next situation, and the last term is the best long-run profit the agent expects from there.

Each agent starts with Q-values set as if its rival picked prices at random, and the first round's prices are random. In round t, an agent explores (picks a random price) with probability e^(−βt), which starts at 1 and shrinks towards 0; otherwise it picks its best-known price, taking the lowest if two tie. A run ends when neither agent's best choices change for 100,000 rounds in a row, or after 1 billion rounds at most. Calvano et al.'s runs typically needed hundreds of thousands to a few million rounds.

**Adding the ceiling.** Prices above the ceiling are removed from both agents' options; the 15 prices themselves never change. Removing is chosen over clipping (turning any higher price into the ceiling price, as Dhanda's unannounced cap did) because clipping makes several options land on the ceiling price. Random exploration would then hit that price more often, which alone could make prices bunch at the ceiling and be mistaken for a focal point. Because the prices are fixed, the possible ceilings are the price points themselves: 13 grid prices, from the one just below the competitive price to the one just above the monopoly price.

**Benchmarks.** The competitive (Nash) price, where neither firm can gain by changing its price alone, is about 1.47. The monopoly price, which maximises the two firms' combined profit, is about 1.92. The 15 allowed prices run from about 1.43 to 1.97 in steps of about 0.04. Matching these numbers is the first check that the model is built correctly.

## Experiments

Four experiments run in priority order. If time runs short, the later ones shrink first.

1. **Baseline replication (checkpoint).** No ceiling, Calvano et al.'s settings. It passes if the average profit gain is close to their figure of about 0.85 and prices settle between the competitive and monopoly prices. Until this works, no ceiling results are trusted. It also shows which ceilings are binding.
2. **Ceiling sweep (main result).** Each of the 13 grid prices from just below the competitive price to just above the monopoly price is used as a ceiling, plus no ceiling: 14 settings in total. This includes the prices closest to Dhanda's caps of 1.55 to 1.90, so the two studies can be compared directly. 2,000 runs per level, twice the 1,000 in Calvano et al., so that smaller effects can be detected; the first 1,000 runs of each level match a 1,000-run design exactly. Results are Δc and the ordinary profit gain with 95% confidence intervals (the range that very likely contains the true average), the share of runs that settle exactly at the ceiling, and how often runs fall into repeating price cycles instead of one steady price.
3. **Control with memoryless agents.** The same sweep with memory switched off, so each agent cannot see what happened last round. Without memory an agent cannot punish a price cut, so it cannot truly collude. If a ceiling raises prices for these agents too, the effect is mechanical, not coordination. This costs little computing time, because each agent has only one situation to learn.
4. **Punishment tests.** At 4 to 5 ceiling levels, both binding and nonbinding, one agent is forced for one round to the price that earns it the most that round given its rival's price, staying within the ceiling. Both prices are then tracked for 15 rounds, for every run. For runs that cycle, the test starts from each point of the cycle. Retaliation followed by a return to high prices is the evidence of genuine collusion.

Left for further research are sweeping the learning rate and exploration decay, more than two firms, firms with different costs, and deep Q-learning agents.

**Reproducibility.** Every run uses a recorded random seed, so anyone can repeat it and get identical results. Each setting has its own seeds, so runs at different settings are independent.

## Figures and diagrams

Six figures carry the article; figures 3 to 6 are drawn by code, so every new batch of results redraws them automatically.

| # | Figure | What it shows | Made from |
| --- | --- | --- | --- |
| 1 | Learning loop | How an agent sees prices, chooses, earns profit and updates its Q-table | Hand-drawn diagram |
| 2 | Market price line | Competitive price, monopoly price and every ceiling level on one axis | Benchmark calculation |
| 3 | One run over time | Both firms' prices from the first round until they settle, with and without a ceiling | Single run |
| 4 | Main result | Δc and ordinary profit gain against ceiling level, with error bars, for agents with and without memory, and the line between binding and nonbinding ceilings marked | Ceiling sweep |
| 5 | Where prices settle | Dot plot of settled prices with no ceiling and at 3 ceiling levels, each dot standing for the same share of runs; more bunching at a nonbinding ceiling than with no ceiling is evidence of a focal point | Ceiling sweep |
| 6 | Punishment response | Both prices for 15 rounds after a forced price cut, at chosen ceiling levels | Punishment tests |

Figure 4 is the most important in the article; figure 5 is the clearest single test of the focal-point hypothesis.

## Deliverables

Everything lives in one public GitHub repository, linked from the article.

**1. The article.** Written in the official template, which arrives after November. It links to the repository and the website.

**2. The repository**, organised so anyone can find and rerun each part, as listed below.

| Folder | Contents |
| --- | --- |
| `model/` | The market, the Q-learning agents and the ceiling, in Python |
| `notebooks/` | A Google Colab notebook with a quick version that runs in minutes, plus code that loads the saved full results and redraws every figure |
| `results/` | Saved output of the full experiments, with the random seeds used |
| `figures/` | Every figure in the article |
| `web/` | The interactive website |
| `README.md` | What the project is, how to run each part, and a note on AI assistance used |

**3. The interactive website**, built in JavaScript so it runs in any browser, including phones, and hosted free with GitHub Pages. It runs a smaller, faster version of the model and is clearly labelled as illustrative; the article's results come from the full Python runs.

The minimum version is part of the submission and includes the following.

- Animated price chart for both firms, with labelled competitive, monopoly and ceiling lines and a round counter
- Ceiling slider, play, pause, reset and timelapse speed
- A force-a-price-cut button, so readers run a punishment test themselves

Extras are added only after the article draft is done.

- Sliders for learning rate, exploration decay and discount factor, and a seed box
- Live profit gain meter from 0 (competitive) to 1 (monopoly)
- Settled-price dot plot that builds up across repeated runs
- Q-table heatmap showing which prices each agent currently prefers

## Timeline

The article is submitted on 2 January 2027; the baseline checkpoint on 24 November decides whether the full plan goes ahead.

| Work | Dates |
| --- | --- |
| Market model | 11–17 Nov |
| Two agents, first run | 18–24 Nov |
| **Baseline checkpoint** | **24 Nov** |
| Speed-up and pilot | 25 Nov–4 Dec |
| Full experiments | 5–21 Dec |
| Minimum website | 5–21 Dec |
| Figures and analysis | 22–28 Dec |
| Writing | 29 Dec–1 Jan |
| **Submission** | **2 Jan** |

Experiments run on Google Colab by themselves, so the website is built in the same weeks. Any spare days are kept as buffer for reruns, not used for extra experiments.

## Resources, risks and scope

**The project costs RM0, and all computing runs in the cloud.** The full experiments run on Google Colab, whose free machines have 2 processor cores, with results saved to Google Drive after every batch. Code is shared through GitHub, the website is hosted free on GitHub Pages, and results are saved to GitHub or Google Drive. A personal computer is used only to keep a copy of the results. The tools are Python with NumPy (fast calculation), Numba (which speeds up Python loops many times over) and Matplotlib (graphs). With Numba, the whole ceiling sweep is estimated at under 2 hours on Colab; without it, about 18 hours over two or three sessions. The only support requested is an Economics mentor. Paid computing is considered only if a timed pilot run shows the free tools cannot finish the ceiling sweep by 21 December.

| Risk | Early sign | Response |
| --- | --- | --- |
| Baseline does not reproduce collusion | Prices settle at the competitive level by 24 Nov | Check parameters against the paper; if still broken on 1 Dec, drop to a smaller study with 5 ceiling levels and no punishment tests |
| Runs are too slow | Pilot run time × planned runs exceeds 16 days | Use all processor cores, then cut to 200 runs per level, then fewer levels |
| A cloud session ends mid-experiment | Free sessions stop after about 12 hours, or sooner when idle | Save results to Google Drive or GitHub after every batch, and record which runs are finished so the next session continues from there |
| Less working time than planned | Other work takes up the December weeks | Website stays at its minimum version; extras move after 2 Jan |
| Official template does not allow links | Template arrives after November | Repository and website go in references or an appendix |

**Novelty check.** An open-source toolkit released in 2026 (llmarket) lists both Calvano-style Q-learning agents and price regulation among its features. It was not possible to confirm whether anyone has published Q-learning results under a price cap with it. Before submission, the toolkit and Google Scholar are checked again. If such results exist, the article cites them and presents its own work as an independent test and extension.

**Out of scope** are more than two firms, firms with different costs, changing demand, deep Q-learning, and LLM agents. These are named as further research in the article's conclusion.

## References

Checked on 11 November 2026 against each source's publisher or repository page. Colons inside titles are replaced with dashes.

- Assad, S., Clark, R., Ershov, D. and Xu, L. (2024). [Algorithmic pricing and competition – empirical evidence from the German retail gasoline market](https://econpapers.repec.org/RePEc:ucp:jpolec:doi:10.1086/726906). *Journal of Political Economy*, 132(3), 723–771. The 28% figure is from the [2020 working paper version](https://econpapers.repec.org/RePEc:qed:wpaper:1438).
- Calvano, E., Calzolari, G., Denicolò, V. and Pastorello, S. (2020). [Artificial intelligence, algorithmic pricing, and collusion](https://www.aeaweb.org/doi/10.1257/aer.20190623). *American Economic Review*, 110(10), 3267–3297. A [free accepted manuscript](https://cris.unibo.it/handle/11585/773828) is available.
- den Boer, A. V., Meylahn, J. M. and Schinkel, M. P. (2026). [Artificial collusion – examining supracompetitive pricing by Q-learning algorithms](https://doi.org/10.1287/mnsc.2024.08557). *Management Science*, advance online publication (earlier version: Tinbergen Institute Discussion Paper TI 2022-067/VII).
- Dhanda, K. (Kunal) (2026). [A price cap can act as a focal point for LLM pricing agents – evidence from a repeated Bertrand duopoly](https://www.researchsquare.com/article/rs-10183486/v1). Preprint, Research Square, not peer reviewed.
- Knittel, C. R. and Stango, V. (2003). [Price ceilings as focal points for tacit collusion – evidence from credit cards](https://econpapers.repec.org/RePEc:aea:aecrev:v:93:y:2003:i:5:p:1703-1729). *American Economic Review*, 93(5), 1703–1729.
- Lopes de Moraes, K. and De-Losso, R. (2026). [Algorithmic collusion without deterrence – auditing the punishment mechanism in Q-learning pricing agents](https://arxiv.org/pdf/2610.21867). 7th ACM International Conference on AI in Finance (ICAIF '26), Milan.
- Schildknecht, J. (2026). [Tacit algorithmic collusion – a replication of Calvano et al. (American Economic Review, 2020)](https://jcr-econ.org/tacit-algorithmic-collusion-replication/). *Journal of Comments and Replications in Economics*, 5 (2026-7).
- Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning – An Introduction*, 2nd edition. MIT Press.
- Cheng, C. (2026). [llmarket](https://github.com/CharlesChengGithub/llmarket), version 0.1.2. An open-source market simulation toolkit.
