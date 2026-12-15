# WorldQuant BRAIN — Deep Quant Research Playbook

Synthesized from Igor Tulchinsky (*Finding Alphas*), Zura Kakushadze (*101 Formulaic Alphas*), IQC Winner Playbooks, Grandmaster/Master guides, `alexisdpc/WorldQuant-alpha-trading`, `QuantML-Research/wq-alpha-research`, `angel4angelov-glitch/wq-alpha-pipeline`, and `poetony/WorldQuant-factor-optimizer`.

---

## 1. The 5-Step WorldQuant Research Process
1. **Economic Hypothesis ("The Why"):** Ground every signal in a real market mechanism—behavioral underreaction/overreaction, liquidity/order-flow pressure, earnings quality/accruals, volatility risk premium, or supply-chain/analyst diffusion.
2. **Concise Formulaic Expression:** Master-level alphas avoid 15-operator overfits. Combine **Time-Series** (`ts_zscore`, `ts_rank`, `ts_delta`, `ts_corr`, `ts_regression`, `ts_arg_max`) with **Cross-Sectional** (`rank`, `group_rank`, `group_zscore`, `winsorize`, `scale`).
3. **Avoid Scale & Double-Neutralization Traps:**
   * Do **not** blindly multiply `ts_rank(A) * ts_rank(B)` under `Subindustry` + `bucket(rank(cap))`—this compresses values into `[0,1]` and crushes `Returns` to `3–5%`, failing `Fitness >= 1.0`.
   * Prefer `group_rank(x, subindustry)`, `rank(A) - rank(B)` spreads, `ts_zscore(x, d)`, or `Market`/`Industry` neutralization when `Returns` are too flat.
4. **Diagnostic Parameter Sweeping (How Hits Become `8/8 PASS`):**
   $$\text{Fitness} = \text{Sharpe} \times \sqrt{\frac{|\text{Returns}|}{\max(\text{Turnover}, 0.125)}}$$
   * `Sharpe <= -1.1`: Negate (`-1 * expr`).
   * `LOW_FITNESS` with `Turnover > 20%`: Raise `Decay` (`20 → 35 → 60`) or smooth with `ts_decay_linear`.
   * `LOW_FITNESS` with `Turnover < 12.5%` (flat Returns): Lower `Decay` (`20 → 10 → 4`) or switch `Subindustry → Market/Industry`.
   * `LOW_SUB_UNIVERSE_SHARPE`: Switch to `ts_rank`, use `30d`/`60d` tenors instead of `120d`, lower `Truncation` (`0.03–0.05`), or blend `50/50` with a liquid `pv` signal.
   * `SELF_CORRELATION > 0.7`: Blend `15–25%` of an orthogonal category (wrapping both in `rank()` so scales match) or switch datasets.
5. **Portfolio Breadth & Pairwise Correlation:** Keep average pairwise correlation low (~15–40%) across `analyst`, `fundamental`, `option`, `news_sentiment`, and `pv`.

---

## 2. Proven Alpha Archetypes (Beyond `ts_rank * ts_rank`)
1. **Peer-Group Fundamental/Analyst Rank:** `group_rank(ts_zscore(field, 60), subindustry)` or `group_zscore(field1 / field2, industry)`
2. **Cross-Sectional Spread (`A - B`):** `rank(ts_zscore(fast_signal, 20)) - rank(ts_zscore(slow_signal, 120))`
3. **Rolling Correlation / Divergence (*101 Alphas*):** `-1 * ts_corr(rank(close), rank(volume), 10)` or `ts_corr(vwap, adv20, 20)`
4. **Time-Series Regression Residual:** `ts_regression(y, x, 60, rettype=0)` (isolates unexplained alpha residual)
5. **Non-Linear Magnitude (`signed_power`):** `signed_power(ts_zscore(signal, 20), 1.5)` or `signed_power(returns, 2)`
6. **Recency / Extremum Decay (`ts_arg_max`):** `ts_arg_max(high, 20) - ts_arg_min(low, 20)`
7. **Conditional Event Gate (`trade_when`):** `trade_when(volume > adv20, signal, -1)`

---

## 3. Platform Operator Constraints (Challenge Tier)
* **Unavailable Operators:** `vector_neut`, `ts_decay_exp_window`
* **Unknown Field Names:** `adv5` (use `ts_mean(volume, 5)` or `adv20`), `net_income` (use `operating_income` or `adj_net_income_avg`)
* **Vector Fields:** Wrap `nws12_afterhsz_sl` and `scl12_alltype_buzzvec` in `vec_avg(...)` or `vec_sum(...)` first.

---

## 4. Grandmaster / Consultant Alpha-Sharpening Techniques (When Decay Alone Fails)
When `Sharpe >= 1.5` yet `Fitness < 1.0`, cranking `Decay` to `50–60` often kills `Sharpe` and `|Returns|` together. Top Grandmasters fix the *structure* instead:
1. **Fix Flat `|Returns|` (Rank Compression):** Replace outer `rank(...)` with `ts_zscore(...)`, `signed_power(ts_zscore(...), 1.3)`, or `scale(...)` so extreme conviction scores drive higher `|Returns|`; loosen `SUBINDUSTRY → INDUSTRY → MARKET` and raise `truncation` (`0.04 → 0.06–0.08`).
2. **Tame Heavy Tails (`signed_power(..., 0.5)`):** Apply sub-linear root power `0.5` to spiky `scl12` / `nws12` / volume terms before cross-sectional scoring—cuts turnover spikes without flat-lining `rank()`.
3. **Hold Quiet Days with `trade_when`:** `trade_when(volume > adv20, sig, -1)` or `trade_when(abs(ts_zscore(sig, 20)) > 0.75, sig, -1)` cuts turnover 30–50% *without* making the signal stale. *(Never wrap `trade_when` output inside `ts_mean`!)*
4. **Fix `LOW_SUB_UNIVERSE_SHARPE`:** Multiply signal by liquidity (`sig * rank(adv20)` or `sig * rank(cap)`), drop `bucket(rank(cap))`, or test `TOP1000` / `TOP500` universe.
5. **Horizon Stretching:** Expand windows (`5→10`, `20→60`, `60→126`) AND smooth **both** legs internally (`ts_decay_linear` / `ts_mean`) instead of leaving `-ts_delta(close, 3)` raw.
6. **Orthogonalize (`SC > 0.70`):** Regress out price/market component (`ts_regression(leg_a, returns, 60, rettype=0)`) or blend 50/50 with an uncorrelated dataset.
