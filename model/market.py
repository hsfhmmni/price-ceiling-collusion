"""Market model: logit demand, profit, price grid, Nash and monopoly prices.

TODO (Stage 3):
- demand(prices, cfg): share q_i = exp((a_i - p_i)/mu) / (sum_j exp((a_j - p_j)/mu) + exp(a_0/mu))
- profit(prices, cfg): pi_i = (p_i - c) * q_i
- nash_price(cfg): competitive (Bertrand-Nash) price, computed numerically (about 1.47)
- monopoly_price(cfg): price maximising joint profit, computed numerically (about 1.92)
- price_grid(cfg): m = 15 equally spaced prices from p_N - xi(p_M - p_N) to p_M + xi(p_M - p_N)
- best_symmetric_profit_under_ceiling(cfg, ceiling_index): pi_M(c), used by Delta_c
- is_binding(ceiling_price, no_ceiling_price): label a ceiling binding or nonbinding
All settings come from config/baseline.yaml.
"""
