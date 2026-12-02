# WorldQuant BRAIN — Quant Research Playbook

Synthesized from `alexisdpc/WorldQuant-alpha-trading`, `QuantML-Research/wq-alpha-research`, `angel4angelov-glitch/wq-alpha-pipeline`, `YongHui-X/Quant`, and live Challenge-tier platform diagnostics.

---

## 1. Hypothesis-First Workflow
1. **Economic Intuition:** Define *why* the anomaly exists (informed hedging in options, analyst underreaction, fundamental quality vs. valuation, or short-term liquidity reversion).
2. **Signal Construction Pipeline:**
   * `ts_backfill(x, 15)` for sparse options/news/fundamental series
   * `ts_zscore(x, d)` or `ts_rank(x, d)` so each asset is evaluated relative to its own history
   * `cap_group = bucket(rank(cap), range="0.1,1,0.2"); group_neutralize(sig, cap_group)` to strip size bias
   * `scale(winsorize(sig, std=2.5))` to suppress outlier tail dominance
3. **Neutralization Matching:** `Subindustry` for price/fundamental signals; `Industry` or `Sector` for options/sentiment signals.

---

## 2. Diagnostic Rules (Fixing Failures Without Guessing)
* **Fitness Failure (`Sharpe >= 1.25` but `Fitness < 1.0`):**
  $$\text{Fitness} = \text{Sharpe} \times \sqrt{\frac{|\text{Returns}|}{\max(\text{Turnover}, 0.125)}}$$
  Raise `Decay`, smooth with `ts_decay_linear`, or gate noisy flips with `trade_when(...)`.
* **Sub-Universe Sharpe Failure (`LOW_SUB_UNIVERSE_SHARPE`):**
  Occurs when edge is concentrated in smaller/sparse `TOP3000` names (e.g., `120d` options). Fix by using shorter tenors (`30d`), blending with broad-coverage `pv1` signals (e.g., `0.45 * rank(s1) + 0.55 * rank(s2)`), or lowering `Truncation`.
* **Self-Correlation Failure (`> 0.7`):**
  Switch to an orthogonal data category (`analyst4`, `news`, `fundamental`, `option8`) rather than tweaking windows.

---

## 3. Platform Operator Constraints (Challenge Tier)
* **Unavailable / Inaccessible Operators Observed:** `vector_neut`, `ts_decay_exp_window`
* **Unknown Field Names Observed:** `adv5` (use `ts_mean(volume, 5)` or `adv20`), `net_income` (use `operating_income` or `income`)
