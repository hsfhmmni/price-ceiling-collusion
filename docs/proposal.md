# “Meet Me at the Ceiling?” Said No AIs EVER, Price Ceilings and Tacit Collusion Between AI Pricing Programs

**Research proposal**

Author: Hasif Hammani
Field: Arts (Economics)
Date: 17 November 2026
Submission of the finished article: 2 January 2027

## Abstract

A lot of the prices we pay today are set by software, and some of that software learns. Researchers have shown that two learning programs can end up keeping prices high together without ever talking to each other. Economists call this tacit collusion. The law bans price-fixing deals, but here there is no deal, so there is little a regulator can point to. A price ceiling, a maximum price set by law, works without proving any deal, which makes it an obvious remedy to try. It might also backfire. Evidence from credit cards suggests a ceiling can hand sellers a price to meet at. In this project I test which of the two happens. I rebuild a well-known simulation in which two Q-learning programs learn to collude (Calvano et al., 2020) and add one thing: a price ceiling, at 13 levels between the competitive price and the monopoly price. I run each setting 2,000 times, 62,000 simulated markets in all. My main test asks whether fewer runs end up below the ceiling than without one. If they do, the ceiling is pulling prices up. The project ends in a research article, code anyone can rerun, and an interactive website.

## 1. Introduction

Picture two petrol stations facing each other across a road. If one raises its price, drivers just cross over, so each station keeps shaving its price to win them back. Prices end up close to what it costs to run the stations. Now suppose both stations hand their pricing over to programs that learn from experience. After a while, each program may work out that cutting its price only sets off a price war. So both keep prices high, and drivers pay more. Nobody agreed to anything.

This already happens in simulations. Calvano et al. (2020) showed that two simple learning programs in a simulated market learn to charge well above the competitive price, and to hit back when the other one cuts. Something similar shows up in real data: in German towns with only two petrol stations, margins rose once both stations started using pricing software (Assad et al., 2024).

Governments already have a tool that doesn't need anyone to prove a deal: the price ceiling. The UK, for example, has capped default energy prices since January 2019, which covered about 11 million households when it started (Ofgem, 2018). What nobody has tested is whether a ceiling helps or hurts when the sellers are learning programs. That is what I want to find out. The study is in Economics (computational): it answers an economics question about competition policy, using computer simulation as its method.

## 2. Background and key terms

I'm writing for readers who haven't studied economics, so here are the terms I use, in plain words.

- **Competitive price.** The low price sellers end up at when they have to fight for customers. Here it is the Bertrand-Nash price: the price at which neither seller can earn more by changing only its own price.
- **Monopoly price.** The price one owner of both sellers would charge to make the most combined profit.
- **Collusion.** Rival sellers working together to keep prices above the competitive price. A group of firms that agrees to do this is a cartel.
- **Tacit collusion.** Keeping prices high together with no agreement and no communication. "Tacit" means unspoken.
- **Punishment.** A price cut made in answer to a rival's price cut. The threat of it is what holds tacit collusion together.
- **Price ceiling.** A maximum price set by law. Sellers can charge less, never more.
- **Focal point.** An obvious choice that everyone expects everyone else to make, like heading for the main entrance when you lose your friends in a shopping centre (Schelling, 1960).
- **Q-learning.** A simple kind of artificial intelligence (AI) that learns by trial and error. It keeps a table of scores, one for each price it could charge in each situation, and updates the scores from the profit it actually makes (Sutton & Barto, 2018).

## 3. Literature review

**Programs that learn to collude.** In Calvano et al. (2020), two Q-learning programs set prices in a market with logit demand, a standard model where the cheaper product wins more customers but not all of them. The programs learned to price well above the competitive level, earning on average about 85% of the extra profit a monopoly would make. When one program was forced to cut its price, the other answered with a short price war, and then both climbed back up. That reward-and-punishment pattern is what makes it collusion rather than luck. Klein (2021) found much the same when the programs take turns setting prices, and an independent replication written from scratch got very close to the original numbers (Schildknecht, 2026).

**What happens in real markets.** Assad et al. (2024) looked at German petrol stations after pricing software spread in 2017. In markets with two or three stations, margins went up only once every station had the software. An earlier version of their study put the rise in two-station markets at about 28%. This kind of software is common. In a European Commission (2017) survey, most online retailers said they tracked their rivals' prices, and two thirds of those used software that adjusts their own prices automatically.

**Reasons for doubt.** Not everyone accepts that these high prices are real collusion. Some of them may come from programs that stopped exploring too early, not from any strategy (Abada & Lambin, 2023; den Boer et al., 2026). Lopes de Moraes and De-Losso (2026) point out that the usual punishment test only checks one kind of price cut, and that a smarter cut would often pay off, so the punishment may scare off less than it seems. Asker et al. (2022) show that small design choices in the program can move prices a lot. I took these doubts seriously when planning the method. I include a control group of programs that can't punish, and I run the punishment test at every ceiling.

**Ceilings as meeting points.** The idea goes back to Schelling (1960), who showed that people who can't talk to each other can still coordinate by picking the choice that stands out, which he called a focal point. Knittel and Stango (2003) studied credit-card interest rates in the US in the 1980s, when many states set a legal maximum. A large share of card issuers charged exactly that maximum, even where competition should have pushed the rate lower, and the authors read this as tacit collusion at the ceiling. Between 1975 and 1982, roughly half of US banks charged the same 18% rate, which was also their legal cap (Herkenhoff & Raveendranathan, 2020). On the policy side, Johnson et al. (2023) show that a marketplace's own rules can cut collusion between pricing programs.

**The closest study, and the gap.** Dhanda (2026), in a preprint that hasn't been peer reviewed yet, put large language model (LLM) agents in the same market. When a price cap was announced to them, it became a focal point and the agents settled just below it. A cap that simply blocked higher prices, without being announced, didn't have that effect. A Q-learning program can't read an announcement, so the only kind of cap it can ever meet is the second kind. The open question is whether a learning program still drifts towards a ceiling it can't read. I haven't found a published study that tests a price ceiling on Q-learning pricing programs. An open-source toolkit released in 2026 does include both Calvano-style programs and price caps (Cheng, 2026), so before I submit I'll check it, and the wider literature, again for any published results like mine.

## 4. Research question, objective and hypotheses

**Research question.** How does a price ceiling, set at different levels between the competitive price and the monopoly price, change tacit collusion between two Q-learning pricing programs?

**Objective (thesis).** I want to find out whether a government price ceiling makes it easier or harder for AI pricing programs to keep prices high without any agreement, and at which ceiling levels. By the end of the article, a reader should know whether this popular consumer protection is safe to use against AI collusion.

**Sub-questions.**

1. At which ceiling levels does a ceiling change how the programs behave, and does it ever pull prices up instead of pushing them down?
2. Under a ceiling, do the programs still protect high prices with punishment?
3. Is any effect real coordination, or just the result of taking price options away?

**Hypotheses.** There's a trap here. A ceiling at price X forces every run that would have ended above X to end at X or lower, so "more runs end at the ceiling" would happen even with no focal point at all. I therefore state the focal-point hypothesis in a form that only a ceiling pulling prices up can satisfy.

- **H1, focal point.** Under a ceiling at price X, a smaller share of runs ends below X than with no ceiling.
- **H2, restriction.** At ceilings close to the competitive price, collusion measured against the best outcome the ceiling allows is lower than with no ceiling.
- **H0, no effect.** Neither of the above.

## 5. Method

**The market.** I copy the baseline market of Calvano et al. (2020) exactly and change only one thing, the ceiling. Two identical firms sell similar products. Each round both pick a price, and customers split between them by logit demand. The settings are a cost of 1 per unit, product quality 2, an appeal of 0 for buying nothing, and 0.25 for how easily customers switch. My code works out the competitive price (about 1.47) and the monopoly price (about 1.92) for itself, and both match the published values.

**The programs.** Each program picks from 15 prices, about 1.43 to 1.97 in equal steps of roughly 0.04. It remembers both prices from the last round, which is what lets it punish. Each round it either explores, picking a random price with a chance that starts at 1 and slowly falls towards 0, or picks the price with the best score so far. Then it updates one score in its table, with a learning rate of 0.15 and a discount factor of 0.95 (how much it cares about future profit compared with profit now). A run stops once neither program's best choices have changed for 100,000 rounds in a row.

**How the ceiling works.** Prices above the ceiling are simply taken off both programs' menus; the 15 prices themselves never change. I chose removing over clipping (turning any higher price into the ceiling price) for a reason. Clipping would make several choices land on the ceiling price, so random exploration would hit it more often, and that alone could look like a focal point. The ceilings I test are the 13 grid prices from just below the competitive price to just above the monopoly price, plus no ceiling, which makes 14 settings.

**Checking the model.** I don't trust any ceiling result until the model reproduces the published baseline. It passed that check on 13 November 2026. Over 300 runs with no ceiling, the average profit gain was 0.858 (0 means competitive profit, 1 means monopoly profit) and the average price was 1.799. The independent replication reports 0.863 and 1.802 (Schildknecht, 2026).

**Repeatability.** Every run uses a recorded random seed, so anyone can repeat it and get exactly the same result. Each setting gets its own block of seeds, so runs at different settings are independent of each other. More than 100 automatic tests check the model against the published values every time I change the code.

## 6. Experiments and sources of data

My data are my own simulation results, compared against the published studies above. I will run four experiments on Google Colab, a free cloud computing service.

| Experiment | Settings | Runs |
| --- | --- | --- |
| 1. Baseline | No ceiling | 2,000 |
| 2. Ceiling sweep (main result) | 13 ceiling levels | 26,000 |
| 3. Control: programs without memory | 13 ceiling levels and no ceiling | 28,000 |
| 4. Training-effect check | 3 ceiling levels with adjusted exploration | 6,000 |
| **Total** | | **62,000** |

- **Experiment 3** uses programs that can't remember the last round, so they can't punish. If a ceiling moves their prices in the same way, the effect is mechanical, not coordination. These programs already price high without any ceiling, so I compare how much each ceiling moves them from their own starting level, not their levels directly.
- **Experiment 4** checks a side effect. Taking prices away makes each program's table smaller, so every entry gets more practice. Here I make exploration fade faster to match, so each entry gets the same practice as with no ceiling. If the results barely change, extra practice isn't what's driving them.
- **Punishment test.** For every run I save both programs' final choices. Then I force one program to cut its price for a single round and follow both prices for 15 rounds, to see whether the rival hits back and whether the cut paid off.

I fixed the number of runs, 2,000 per setting, before seeing any results, and I won't add more afterwards.

## 7. Analysis plan

I wrote down how I'll judge the results on 13 November 2026, before running the main experiments, so the results can't shape the rules.

- **Plain numbers first.** For each setting I report the average market price and the average profit per firm, with 95% confidence intervals, and then the profit gain.
- **Collusion under a ceiling.** A low ceiling lowers prices just by banning high ones. So I also measure collusion against the best profit each ceiling still allows, an adjusted profit gain. At the three lowest ceilings this measure can't be calculated or isn't reliable, and I flag those.
- **Main test (H1).** For each ceiling, I compare the share of runs ending below the ceiling price with the share of no-ceiling runs ending below that same price, using a one-sided two-proportion z-test. Because I test 13 ceilings, I correct the results with the Holm method, which keeps the chance of any false finding at 5%. With 2,000 runs per setting, the test can pick up a difference of about 5.5 percentage points.
- **How much each ceiling bites.** For each ceiling I report the share of no-ceiling runs that used a price above it, so readers can see which ceilings actually take away prices the programs were using.

## 8. Expected results and significance

I'm not assuming an answer. Each outcome means something different for policy.

- **If H1 holds,** a ceiling set above where the programs would otherwise settle pulls prices up towards it. A rule meant to protect consumers would end up helping the programs keep prices high, and regulators would need to set ceilings carefully, or avoid presenting them as a target.
- **If H2 holds without H1,** ceilings push prices down and weaken collusion without anyone having to prove a deal. That would make them a practical tool against AI collusion.
- **If neither holds,** ceilings only work by removing prices, and you could predict their effect without modelling the programs at all.

Whatever the result, the article will show where competition law, built around agreements between people, may not reach programs that learn.

## 9. Limitations

- **One market.** My results come from one standard market with two identical sellers and 15 prices. Real markets have more sellers, different costs and demand that changes.
- **Simulated programs, not real firms.** Real pricing software is more complex than Q-learning, and real firms keep an eye on their software.
- **Learning settings.** Results depend on the learning rate, how fast exploration fades and the discount factor. I use only the published baseline values.
- **Training effect.** A ceiling changes how much practice each program gets. Experiment 4 checks this, but only at three ceilings.
- **What counts as collusion.** The punishment test checks one kind of price cut (Lopes de Moraes & De-Losso, 2026), and some high prices may come from incomplete exploration (Abada & Lambin, 2023). I'll report these doubts next to the results.

## 10. Ethics

No people or personal data are involved. All the data come from simulation, and I'll publish the code and results so anyone can check them. I'll report the results as they come out, including any that go against my hypotheses, and I'll describe real companies and court cases only from official sources.

## 11. Outputs

1. **Research article.** A long article (over 1,500 words), written in Google Docs in Ubuntu size 11, with APA references. My planned structure:
   - **Introduction**: competition, collusion and tacit collusion explained, and my research question.
   - **The experiment and the main results**: what ceilings do to prices, profits and punishment.
   - **Other explanations and limits**: the control and training-effect experiments, and the doubts raised in the literature.
   - **What the findings mean** for regulators and for competition law.
2. **Code and data.** A repository with the model, the experiments, the saved results and the code that redraws every figure, so anyone can repeat the study.
3. **Interactive website.** A site in plain HTML, CSS and JavaScript where readers can watch two programs learn prices in their browser, pick a ceiling and force a price cut. Its model is tested against the Python results.

## 12. Timeline

| Work | Dates | Status |
| --- | --- | --- |
| Market model and tests | 11–12 Nov | Done |
| Pricing programs and baseline check | 12–13 Nov | Done (check passed 13 Nov) |
| Analysis plan fixed before results | 13 Nov | Done |
| Batch runner, figure code and live website simulator | 13–17 Nov | Done |
| Full experiments on Google Colab (about 1.5 hours) | Late Nov | Done 4 Dec (baseline on Colab, the rest on a laptop, since Colab needed about 5 hours) |
| Figures, tables and analysis | 22–28 Dec | Figures and tables done 4–5 Dec; written analysis in progress |
| Remaining website pages (results and replays) | By 21 Dec | To do |
| Writing the article | 29 Dec–1 Jan | To do |
| **Submission** | **2 Jan 2027** | |

## 13. Resources

The project costs nothing. The experiments run on Google Colab's free computers and save their results to Google Drive, the code lives on GitHub, and I use Python with NumPy, Numba and Matplotlib. The only support I'm asking for is an economics mentor.

## References

Abada, I., & Lambin, X. (2023). Artificial intelligence: Can seemingly collusive outcomes be avoided? *Management Science, 69*(9), 5042–5065. https://doi.org/10.1287/mnsc.2022.4623

Asker, J., Fershtman, C., & Pakes, A. (2022). Artificial intelligence, algorithm design, and pricing. *AEA Papers and Proceedings, 112*, 452–456. https://doi.org/10.1257/pandp.20221059

Assad, S., Clark, R., Ershov, D., & Xu, L. (2024). Algorithmic pricing and competition: Empirical evidence from the German retail gasoline market. *Journal of Political Economy, 132*(3), 723–771. https://doi.org/10.1086/726906

Calvano, E., Calzolari, G., Denicolò, V., & Pastorello, S. (2020). Artificial intelligence, algorithmic pricing, and collusion. *American Economic Review, 110*(10), 3267–3297. https://doi.org/10.1257/aer.20190623

Cheng, C. (2026). *llmarket* (Version 0.1.2) [Computer software]. GitHub. https://github.com/CharlesChengGithub/llmarket

den Boer, A. V., Meylahn, J. M., & Schinkel, M. P. (2026). Artificial collusion: Examining supracompetitive pricing by Q-learning algorithms. *Management Science*. Advance online publication. https://doi.org/10.1287/mnsc.2024.08557

Dhanda, K. (2026). *A price cap can act as a focal point for LLM pricing agents: Evidence from a repeated Bertrand duopoly* [Preprint]. Research Square. https://doi.org/10.21203/rs.3.rs-10183486/v1

European Commission. (2017). *Final report on the e-commerce sector inquiry* (COM(2017) 229 final). https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52017DC0229

Herkenhoff, K. F., & Raveendranathan, G. (2020). *Who bears the welfare costs of monopoly? The case of the credit card industry* (NBER Working Paper No. 26604). National Bureau of Economic Research. https://doi.org/10.3386/w26604

Johnson, J. P., Rhodes, A., & Wildenbeest, M. (2023). Platform design when sellers use pricing algorithms. *Econometrica, 91*(5), 1841–1879. https://doi.org/10.3982/ECTA19978

Klein, T. (2021). Autonomous algorithmic collusion: Q-learning under sequential pricing. *The RAND Journal of Economics, 52*(3), 538–558. https://doi.org/10.1111/1756-2171.12383

Knittel, C. R., & Stango, V. (2003). Price ceilings as focal points for tacit collusion: Evidence from credit cards. *American Economic Review, 93*(5), 1703–1729. https://doi.org/10.1257/000282803322655509

Lopes de Moraes, K., & De-Losso, R. (2026, November). *Algorithmic collusion without deterrence: Auditing the punishment mechanism in Q-learning pricing agents* [Paper presentation]. 7th ACM International Conference on AI in Finance (ICAIF '26), Milan, Italy. https://arxiv.org/abs/2610.21867

Ofgem. (2018, November 6). *Energy price cap will give 11 million a fairer deal from 1 January* [Press release]. https://www.ofgem.gov.uk/press-release/energy-price-cap-will-give-11-million-fairer-deal-1-january

Schelling, T. C. (1960). *The strategy of conflict*. Harvard University Press.

Schildknecht, J. (2026). Tacit algorithmic collusion: A replication of Calvano et al. (American Economic Review, 2020). *Journal of Comments and Replications in Economics, 5*. https://doi.org/10.18718/81781.58

Sutton, R. S., & Barto, A. G. (2018). *Reinforcement learning: An introduction* (2nd ed.). MIT Press.
