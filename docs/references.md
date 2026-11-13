# References

Checked on 11 November 2026. Recheck the novelty question (has anyone published Q-learning results under a price cap?) just before submission, including the llmarket toolkit and Google Scholar.

1. Calvano, E., Calzolari, G., Denicolò, V. and Pastorello, S. (2020). Artificial Intelligence, Algorithmic Pricing, and Collusion. *American Economic Review*, 110(10), 3267–3297.
   The baseline model this project reproduces. A free accepted manuscript is available.
2. Knittel, C. R. and Stango, V. (2003). Price Ceilings as Focal Points for Tacit Collusion: Evidence from Credit Cards. *American Economic Review*, 93(5), 1703–1729.
   Real-world evidence that a legal ceiling can become a meeting point.
3. Assad, S., Clark, R., Ershov, D. and Xu, L. (2024). Algorithmic Pricing and Competition: Empirical Evidence from the German Retail Gasoline Market. *Journal of Political Economy*, 132(3), 723–771.
   The 28% margin figure comes from the 2020 working paper version.
4. Dhanda, K. (2026). A Price Cap Can Act as a Focal Point for LLM Pricing Agents: Evidence from a Repeated Bertrand Duopoly. Preprint, Research Square (not peer reviewed).
   Closest study; uses large language model (LLM) agents with caps of 1.55–1.90.
5. den Boer, A. V., Meylahn, J. M. and Schinkel, M. P. (2022). Artificial Collusion: Examining Supracompetitive Pricing by Q-learning Algorithms. Tinbergen Institute Discussion Paper TI 2022-067/VII.
   Argues some high prices come from too little exploration rather than strategy.
6. Lopes de Moraes, K. and De Losso, R. (2026). Algorithmic Collusion Without Deterrence: Auditing the Punishment Mechanism in Q-Learning Pricing Agents. ICAIF 2026.
   Questions whether punishments really deter price cuts; reuses the same setup.
7. Schildknecht, J. (2026). Tacit Algorithmic Collusion: A Replication Study of Calvano et al. (American Economic Review, 2020). *Journal of Comments and Replications in Economics*, 5.
   Includes Python code worth comparing against.
8. Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, 2nd edition. MIT Press.
   Standard textbook for Q-learning.
9. llmarket (2026). An open-source market simulation toolkit.
   Lists Calvano-style agents and price regulation among its features; check before submission whether results under a cap have been published with it.

## Related work (added 13 November 2026, each checked against the journal's page)

10. Klein, T. (2021). Autonomous Algorithmic Collusion: Q-Learning under Sequential Pricing. *RAND Journal of Economics*, 52(3), 538–558. doi:10.1111/1756-2171.12383.
    Q-learning agents that take turns setting prices also learn to price above the competitive level.
11. Asker, J., Fershtman, C. and Pakes, A. (2022). Artificial Intelligence, Algorithm Design, and Pricing. *AEA Papers and Proceedings*, 112, 452–456. doi:10.1257/pandp.20221059.
    Shows that how the learning program is designed changes prices a lot, a reminder that results depend on design choices.
12. Abada, I. and Lambin, X. (2023). Artificial Intelligence: Can Seemingly Collusive Outcomes Be Avoided? *Management Science*, 69(9), 5042–5065. doi:10.1287/mnsc.2022.4623.
    Finds that high prices can come from incomplete exploration rather than true collusion; relevant to why memoryless agents also price high here.
13. Johnson, J. P., Rhodes, A. and Wildenbeest, M. (2023). Platform Design When Sellers Use Pricing Algorithms. *Econometrica*, 91(5), 1841–1879. doi:10.3982/ECTA19978.
    A policy angle: a marketplace's rules can reduce algorithmic collusion, as a ceiling might.
