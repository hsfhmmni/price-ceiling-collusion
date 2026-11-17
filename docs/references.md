# References

Written in **APA style, 7th edition** (see [article-guidelines.md](article-guidelines.md)), in alphabetical order. The indented line under each entry is a note for this project and is not part of the reference.

**Deep recheck, 17 November 2026.** Every entry was checked against the publisher's page, the Crossref or DataCite registry (which hold the official record behind each DOI), arXiv, or the source document itself. Corrections made in this recheck are noted under each entry. Before submission, recheck the three 2026 items, which are new and may change (Dhanda, Lopes de Moraes and De-Losso, llmarket), and recheck the novelty question: has anyone published Q-learning results under a price cap?

## Research literature

Abada, I., & Lambin, X. (2023). Artificial intelligence: Can seemingly collusive outcomes be avoided? *Management Science, 69*(9), 5042–5065. https://doi.org/10.1287/mnsc.2022.4623

> Verified in Crossref. High prices can come from incomplete exploration rather than true collusion; relevant to why memoryless agents also price high here.

Asker, J., Fershtman, C., & Pakes, A. (2022). Artificial intelligence, algorithm design, and pricing. *AEA Papers and Proceedings, 112*, 452–456. https://doi.org/10.1257/pandp.20221059

> Verified in Crossref. How the learning program is designed changes prices a lot.

Assad, S., Clark, R., Ershov, D., & Xu, L. (2024). Algorithmic pricing and competition: Empirical evidence from the German retail gasoline market. *Journal of Political Economy, 132*(3), 723–771. https://doi.org/10.1086/726906

> Verified in Crossref. Margins rise only when all stations in a two- or three-station market adopt pricing software. The "about 28%" figure is from the 2020 working-paper version; quote it as such.

Calvano, E., Calzolari, G., Denicolò, V., & Pastorello, S. (2020). Artificial intelligence, algorithmic pricing, and collusion. *American Economic Review, 110*(10), 3267–3297. https://doi.org/10.1257/aer.20190623

> Verified in Crossref. The baseline model this project reproduces.

Cheng, C. (2026). *llmarket* (Version 0.1.2) [Computer software]. GitHub. https://github.com/CharlesChengGithub/llmarket

> Corrected: now names its author, Chao (Charles) Cheng, and the version (October 2026, MIT licence; first released as "tatonnement"). Includes Calvano-style Q-learning agents and price caps; check before submission whether results under a cap have been published with it.

den Boer, A. V., Meylahn, J. M., & Schinkel, M. P. (2026). Artificial collusion: Examining supracompetitive pricing by Q-learning algorithms. *Management Science*. Advance online publication. https://doi.org/10.1287/mnsc.2024.08557

> Corrected: was cited as the 2022 Tinbergen Institute Discussion Paper (TI 2022-067/VII); Crossref shows the journal version published online on 9 June 2026. Cite the journal version. Argues some high prices come from too little exploration rather than strategy.

Dhanda, K. (2026). *A price cap can act as a focal point for LLM pricing agents: Evidence from a repeated Bertrand duopoly* [Preprint]. Research Square. https://doi.org/10.21203/rs.3.rs-10183486/v1

> Corrected: DOI added; Crossref gives the author as Kunal Dhanda and the date as 30 June 2026 (the record's title ends "(Revised)"). Not peer reviewed. The closest study: large language model (LLM) agents settled near an announced cap.

Herkenhoff, K. F., & Raveendranathan, G. (2020). *Who bears the welfare costs of monopoly? The case of the credit card industry* (NBER Working Paper No. 26604). National Bureau of Economic Research. https://doi.org/10.3386/w26604

> New. Source of the fact that between 1975 and 1982 roughly half of US banks charged a common credit-card rate of 18%, which was also their legal cap (p. 1, checked in the paper). Revised May 2021; the NBER page lists a later journal version in the *Review of Economic Studies* (2025).

Johnson, J. P., Rhodes, A., & Wildenbeest, M. (2023). Platform design when sellers use pricing algorithms. *Econometrica, 91*(5), 1841–1879. https://doi.org/10.3982/ECTA19978

> Verified in Crossref. A marketplace's rules can reduce algorithmic collusion.

Klein, T. (2021). Autonomous algorithmic collusion: Q-learning under sequential pricing. *The RAND Journal of Economics, 52*(3), 538–558. https://doi.org/10.1111/1756-2171.12383

> Verified in Crossref. Agents that take turns setting prices also learn to price high.

Knittel, C. R., & Stango, V. (2003). Price ceilings as focal points for tacit collusion: Evidence from credit cards. *American Economic Review, 93*(5), 1703–1729. https://doi.org/10.1257/000282803322655509

> Verified in Crossref. A significant share of card issuers matched a ceiling that was not binding, which the authors read as tacit collusion at the ceiling; this weakened by the end of the 1980s. For the "about half charged 18%" figure, cite Herkenhoff and Raveendranathan (2020).

Lopes de Moraes, K., & De-Losso, R. (2026, November). *Algorithmic collusion without deterrence: Auditing the punishment mechanism in Q-learning pricing agents* [Paper presentation]. 7th ACM International Conference on AI in Finance (ICAIF '26), Milan, Italy. https://arxiv.org/abs/2610.21867

> Corrected: the second author's name is De-Losso (hyphenated); conference details taken from the arXiv record (submitted 15 October 2026). Finds that the standard one-round price-cut test is unprofitable, but a better-chosen deviation would pay, so punishment may not truly deter.

Schelling, T. C. (1960). *The strategy of conflict*. Harvard University Press.

> Added 17 November 2026. The classic source of the focal-point idea: people who can't communicate coordinate on the option that stands out (his example is friends meeting at Grand Central Station at noon). It is the root of hypothesis H1.

Schildknecht, J. (2026). Tacit algorithmic collusion: A replication of Calvano et al. (American Economic Review, 2020). *Journal of Comments and Replications in Economics, 5*. https://doi.org/10.18718/81781.58

> Corrected: the title is "A replication of", not "A replication study of", and the DOI is added (DataCite record; volume 5, issue 2026-7). Source of the checkpoint values (profit gain 0.863, price 1.802), which were read from the article itself; the article page does not repeat them.

Sutton, R. S., & Barto, A. G. (2018). *Reinforcement learning: An introduction* (2nd ed.). MIT Press.

> Standard textbook for Q-learning.

## Official sources for real-world examples

European Commission. (2016, July 19). *Antitrust: Commission fines truck producers € 2.93 billion for participating in a cartel* [Press release IP/16/2582].

> Fines totalling €2,926,499,000 on four producers; MAN, which revealed the cartel, was not fined. The cartel ran from 1997 to 2011 (14 years), and the firms made about 90% of medium and heavy trucks in Europe.

European Commission. (2017). *Final report on the e-commerce sector inquiry* (COM(2017) 229 final). https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52017DC0229

> Paragraph 13, checked in the report: "A majority of retailers track the online prices of competitors. Two thirds of them use automatic software programmes that adjust their own prices". The 53% figure comes from the accompanying staff working document.

Ofgem. (2018, November 6). *Energy price cap will give 11 million a fairer deal from 1 January* [Press release]. https://www.ofgem.gov.uk/press-release/energy-price-cap-will-give-11-million-fairer-deal-1-january

> Checked: about 11 million households; cap of £1,137 a year for a typical dual-fuel customer; estimated average saving about £76 a year (corrected from £75), up to £120 on the most expensive tariffs.

## In-text citation examples (APA)

- One or two authors: (Knittel & Stango, 2003); Klein (2021) found that…
- Three or more authors: (Calvano et al., 2020); Assad et al. (2024) found that…
- Organisation: (European Commission, 2017); (Ofgem, 2018)
- A direct quotation also needs a page or paragraph number: (European Commission, 2017, para. 13).
