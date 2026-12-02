# WorldQuant BRAIN — Alpha Discovery & Submission Catalog

**Account:** `SK13724` (SACHIN KUMAR) — **Challenge - India**  
**Last Updated:** 2026-12-02  
**Timing Rules:** Daily EST rollover at **10:30 AM IST** (`12:00 AM EST`); leaderboard refreshes daily at **1:30 PM IST** (`3:00 AM EST`).

---

## 1. Unsubmitted & Ready (`8 / 8 Submission Checks PASS`)

### `zqA6rpdE` — Options 30d IV Skew (Cap-Bucket Neutralized)
* **Category:** Options / Volatility (`option8` + `cap`)
* **Status:** Unsubmitted (Reserved for Consultant status)
* **Expression:**
  ```text
  iv_skew = ts_backfill(
      implied_volatility_call_30 - implied_volatility_put_30, 15
  );

  cap_group = bucket(rank(cap), range="0.1,1,0.2");

  sig = group_neutralize(iv_skew, cap_group);

  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 20` | `Truncation 0.09` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.43` | Fitness `2.34` | Turnover `17.48%` | Returns `16.24%` | Drawdown `9.60%` | Margin `18.58 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `1.05 >= 1.05` | Self-Correlation `0.4033 <= 0.7`
* **Yearly Sharpe:** `2019: 2.31` | `2020: 1.70` | `2021: 1.94` | `2022: 4.90` | `2023: 1.20`

### `rK0eoEL8` — News + Price Regime Switcher
* **Category:** News / Sentiment + Price (`nws12` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  rank(ts_sum(vec_avg(nws12_afterhsz_sl), 40)) > 0.6 ? 1 : rank(-ts_delta(vwap, 3))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 10` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.75` | Fitness `1.01` | Turnover `18.28%` | Returns `6.06%` | Drawdown `3.07%` | Margin `6.63 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `1.56 >= 0.76` | Self-Correlation `0.6314 <= 0.7`
* **Yearly Sharpe:** `2019: 1.48` | `2020: 4.13` | `2021: 1.61` | `2022: 0.85` | `2023: 1.00`

---

## 2. Submitted Alphas (Recent Session)

### `3qGV7ZqX` — Fundamental Operating Income / VWAP
* **Submitted:** `12/01/2026 EST` (10th total submitted Alpha)
* **Expression:** `ts_zscore(rank(operating_income / vwap), 120)`
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 4` | `Truncation 0.08` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics:** Sharpe `1.47` | Fitness `1.01` | Turnover `10.39%` | Returns `5.92%` | Drawdown `5.18%` | Margin `11.40 bps` | Sub-univ `1.47` | Self-Corr `0.3139`

### `6XGK1O6p` — Multi-Factor Blend (Price/Volume + Analyst EPS + Options IV Skew)
* **Submitted:** `11/30/2026 EST` (9th total submitted Alpha)
* **Expression:**
  ```text
  -0.45 * rank(ts_zscore(close / ts_mean(vwap, 10), 60)) - 0.35 * rank(ts_decay_linear((close - vwap) / (high - low + 0.001 * close), 5)) + 0.25 * rank(ts_mean(actual_eps_value_quarterly / close, 20)) + 0.20 * rank(ts_mean(implied_volatility_call_60 - implied_volatility_put_60, 10))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 10` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics:** Sharpe `1.49` | Fitness `1.04` | Turnover `22.42%` | Returns `10.88%` | Drawdown `7.43%` | Margin `9.70 bps` | Sub-univ `0.66` | Self-Corr `0.4338`

---

## 3. High-Potential Near-Misses (Tuning Pipeline)

Base settings unless noted: `USA`, `TOP3000`, `Delay 1`, `Pasteurization: On`, `Unit Handling: Verify`, `NaN Handling: Off`.

| Alpha ID | Expression | Neut / Decay / Trunc | Sharpe | Fitness | Turnover | Returns | Drawdown | Margin | Failure / Next Fix |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `3qGVKLJN` | `sig0 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Industry / 15 / 0.08 | **2.55** | **3.01** | 11.52% | 17.38% | 7.54% | 30.16 bps | Sub-univ `0.79 < 1.1` |
| `E5mN1mKR` | Same as `3qGVKLJN` | Subindustry / 15 / 0.08 | **2.51** | **2.84** | 12.12% | 15.95% | 7.30% | 26.31 bps | Sub-univ `0.74 < 1.09` |
| `P0PzmbrM` | `iv_skew = ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(iv_skew, cap_group); scale(winsorize(sig, std=2.5))` | Industry / 15 / 0.05 | **2.40** | **2.34** | 18.07% | 17.16% | 10.42% | 18.99 bps | Sub-univ `0.88 < 1.04` |
| `Jj3oE2gA` | `iv_skew = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(iv_skew, cap_group); scale(winsorize(sig, std=2.5))` | Industry / 15 / 0.03 | **2.29** | **2.48** | 14.31% | 16.79% | 9.52% | 23.46 bps | Sub-univ `0.68 < 0.99` |
| `VkMZg7nG` | `s1 = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15); event = volume > ts_mean(volume, 20); s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(0.6 * rank(s1) + 0.4 * rank(s2), cap_group); scale(winsorize(sig, std=2.5))` | Industry / 15 / 0.05 | **1.77** | **1.34** | 16.98% | 9.72% | 6.36% | 11.45 bps | Sub-univ `0.63 < 0.77` (`0.45/0.55` blend sweet spot) |
| `rK0GMM1E` | Same as `VkMZg7nG` with `0.35 * rank(s1) + 0.65 * rank(s2)` | Industry / 15 / 0.05 | 1.42 | 0.97 | 18.42% | 8.51% | 6.01% | 9.24 bps | Sub-univ `0.72 > 0.61` PASS; missed Fitness by `0.03` |
| `78G65R0x` | `sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 18 / 0.08 | **1.91** | 0.91 | 41.20% | 9.34% | 3.88% | 4.53 bps | Sub-univ `1.23` PASS; Fitness `0.91 < 1.0` |
| `legGPw2l` | Same as `78G65R0x` | Subindustry / 24 / 0.05 | 1.75 | 0.84 | 36.54% | 8.50% | 4.30% | 4.65 bps | Sub-univ `1.1` PASS; Fitness `0.84 < 1.0` |
| `QPWOkRZg` | `s1 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60); event = volume > ts_mean(volume, 20); s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(0.5 * rank(s1) + 0.5 * rank(s2), cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 18 / 0.05 | 1.41 | 0.83 | 22.12% | 7.67% | 3.93% | 6.94 bps | Sub-univ `1.12` PASS; Fitness `0.83 < 1.0` |
| *(Saved)* | `event = volume > adv20; alpha = -ts_delta(close, 5); trade_when(event, alpha, -1)` | Subindustry / 2 / 0.01 (`Past: Off`) | 1.48 | 0.87 | 32.76% | 11.22% | 7.60% | — | Fitness `< 1.0` & Max Self-Corr `0.9018` |
| `6XGZ8XkK` | `event = volume > ts_mean(volume, 20); sig0 = -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(trade_when(event, sig0, -1), cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 10 / 0.05 | 1.11 | 0.56 | 23.37% | 5.86% | 4.87% | 5.01 bps | Steady 5 yrs (`2023: 1.86`); Sub-univ `0.80` PASS |
