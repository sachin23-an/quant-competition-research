# WorldQuant BRAIN — Alpha Discovery & Submission Catalog

**Account:** `SK13724` (SACHIN KUMAR) — **Challenge - India**  
**Last Updated:** 2026-12-19  
**Timing Rules:** Daily EST rollover at **10:30 AM IST** (`12:00 AM EST`); leaderboard refreshes daily at **1:30 PM IST** (`3:00 AM EST`).

---

## 1. Unsubmitted & Ready (`8 / 8 Submission Checks PASS`)

### `A1rWPNZE` — `scl12_buzz` Social Buzz + 3d Price Reversal (`industry`, `Decay 45`, `Trunc 0.04`)
* **Category:** Social Sentiment + Price (`scl12` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`, tuned from `pwxRalXX`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(scl12_buzz, 15), 20), 15) + ts_rank(-ts_delta(close, 3), 10), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 45` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.77` | Fitness `1.13` | Turnover `24.30%` | Returns `9.99%` | Drawdown `4.62%` | Margin `8.22 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `1.38 >= 0.77` | Self-Correlation `0.6513 <= 0.70` (vs `6XGK1O6p`)
* **Yearly Sharpe:** `2019: 0.49` | `2020: 2.06` | `2021: 2.09` | `2022: 2.43` | `2023: 1.28`

### `qMY1n3KA` — Volume Surge + 3d Price Reversal (`pv1`, `subindustry`, `Decay 40`)
* **Category:** Price / Volume (`pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`, converted from `3q1VG1mX` via Potential PnC)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(0.7 * rank(rank(ts_zscore(-ts_delta(close, 3), 10))) + 0.3 * rank(rank(ts_zscore(ts_decay_linear(volume / ts_mean(volume, 20), 10), 5))), subindustry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 40` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.75` | Fitness `1.06` | Turnover `30.06%` | Returns `10.94%` | Self-Correlation `0.6603 <= 0.70`

### `0mx5MGr6` — `operating_income / cap` + 3d Price Reversal (`industry`, `Decay 20`)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(ts_backfill(operating_income, 15) / cap, 20)) + rank(ts_zscore(-ts_delta(close, 3), 5)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 20` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.70` | Fitness `1.23` | Turnover `18.50%` | Self-Correlation `0.6567 <= 0.70`

### `mLdmaVo1` — `operating_income / close` + 3d Price Reversal (`industry`, `Decay 8`)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_zscore(ts_backfill(operating_income / close, 15), 20) + ts_zscore(-ts_delta(close, 3), 5), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 8` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.65` | Fitness `1.01` | Turnover `26.76%` | Self-Correlation `0.5481 <= 0.70`

### `E5NpGGYP` — 30d Call IV (`group_rank`) + 3d Price Reversal (`subindustry`, `Decay 40`)
* **Category:** Options / Volatility + Price (`option8` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(group_rank(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 20), subindustry) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 40` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.72` | Fitness `1.20` | Turnover `18.59%` | Returns `8.99%` | Drawdown `7.60%` | Margin `9.67 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `PASS` | Self-Correlation `0.5107 <= 0.70`

### `YP8voaov` (Tuned, `Decay 40`) — 30d Call IV + 3d Price Reversal (Additive Rank)
* **Category:** Options / Volatility + Price (`option8` + `pv1`)
* **Status:** Unsubmitted — **Saved for tomorrow (`12/11/2026 EST`, after 10:35 AM IST)**
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 20)) + rank(ts_zscore(-ts_delta(close, 3), 10)), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 40` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Notes:** Derived from `YP8voaov` (`Decay 15`, `S=1.71`, `Fit=0.96`); raising `Decay` to `40` confirmed passing as a submittable alpha by user on `2026-12-10`.

### `zqgkkmAR` — 30d Call IV + 3d Price Reversal (`subindustry` Group Neutralized)
* **Category:** Options / Volatility + Price (`option8` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 20)) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 40` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.68` | Fitness `1.18` | Turnover `18.97%` | Returns `9.32%` | Drawdown `8.38%` | Margin `9.83 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `PASS` | Self-Correlation `0.5183 <= 0.70`

### `3q1l911X` — ROA (`operating_income / assets`) + 3d Price Reversal (`market` Group Neutralized)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(operating_income / assets, 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 40` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.49` | Fitness `1.18` | Turnover `10.70%` | Returns `7.81%` | Drawdown `5.25%` | Margin `14.60 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `PASS` | Self-Correlation `0.4525 <= 0.70`

### `e7NbOw1z` — `operating_income / close` × 5d Price Reversal (`market`, `Decay 10`)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_rank(ts_backfill(operating_income / close, 15), 60) * ts_rank(-ts_delta(close, 5), 10), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 10` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.45` | Fitness `1.11` | Turnover `20.95%` | Self-Correlation `0.4892 <= 0.70`

### `2r9w7d5P` — `operating_income / close` × 3d Price Reversal (`industry`, `Decay 8`)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS` via `+10%` Sharpe rule)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(operating_income / close, 15), 40) * ts_rank(-ts_delta(close, 3), 5), 8), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 8` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.72` | Fitness `1.25` | Turnover `15.38%` | Self-Correlation `0.7358`

### `mLdmelN5` — ROA (`operating_income / assets`) + 3d Price Reversal (`industry`, `Decay 30`)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(operating_income / assets, 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 30` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.57` | Fitness `1.06` | Turnover `12.11%` | Self-Correlation `0.4351 <= 0.70`

### `XgV7xvp0` — ROA (`operating_income / assets`) + 3d Price Reversal (`industry` Group Neutralized)
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(operating_income / assets, 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 40` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.56` | Fitness `1.03` | Turnover `11.12%` | Returns `5.50%` | Drawdown `3.63%` | Margin `9.89 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `PASS` | Self-Correlation `0.4518 <= 0.70`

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

### `rK0eoEL8` (`mL0Mzvd5`) — News + Price Regime Switcher
* **Category:** News / Sentiment + Price (`nws12` + `pv1`)
* **Status:** Blocked (`SELF_CORRELATION = 0.9313 > 0.70` vs `ZYgZAJ6x` when checked as `mL0Mzvd5` on `2026-12-16`)
* **Expression:**
  ```text
  rank(ts_sum(vec_avg(nws12_afterhsz_sl), 40)) > 0.6 ? 1 : rank(-ts_delta(vwap, 3))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 10` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.75` | Fitness `1.01` | Turnover `18.28%` | Returns `6.06%` | Drawdown `3.07%` | Margin `6.63 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `1.56 >= 0.76` | Self-Correlation `0.6314 <= 0.7`
* **Yearly Sharpe:** `2019: 1.48` | `2020: 4.13` | `2021: 1.61` | `2022: 0.85` | `2023: 1.00`

### `xAVQd0dq` (Tuned) — `operating_income / assets` × 3d Price Reversal
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_rank(ts_backfill(operating_income / assets, 15), 40) * ts_rank(-ts_delta(close, 3), 5), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 30` | `Truncation 0.01` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.51` | Fitness `1.10` | Turnover `17.07%` | Returns `9.00%` | Drawdown `7.13%` | Margin `10.55 bps`
* **Yearly Sharpe:** `2019: 2.13` | `2020: 1.55` | `2021: 2.39` | `2022: 1.67` | `2023: 0.32`

### `E5NbwxV0` (Tuned) — `operating_income / sharesout` × 3d Price Reversal
* **Category:** Fundamental + Price (`fnd` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_rank(ts_backfill(operating_income / sharesout, 15), 60) * ts_rank(-ts_delta(close, 3), 5), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 10` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.60` | Fitness `1.00` | Turnover `26.30%` | Returns `10.22%` | Drawdown `6.44%` | Margin `7.77 bps`
* **Checks (7/8 PASS):** Sub-universe Sharpe `1.42 > 0.69`
* **Yearly Sharpe:** `2019: 1.66` | `2020: 2.13` | `2021: 1.78` | `2022: 1.66` | `2023: 0.90`

### `ZYX131Zx` (`P1i`) — 60d IV Skew + U1a Blend
* **Category:** Options / Volatility + Price/Volume (`option8` + `pv1`)
* **Status:** Unsubmitted (`8 / 8 PASS`)
* **Expression:**
  ```text
  s1 = ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15);
  event = volume > ts_mean(volume, 20);
  s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(0.5 * rank(s1) + 0.5 * rank(s2), cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 15` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.66` | Fitness `1.16` | Turnover `19.43%` | Returns `9.49%` | Drawdown `7.74%` | Margin `9.77 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `0.73 > 0.72` | Self-Correlation `0.7051` (PASS via 10%+ Sharpe)
* **Yearly Sharpe:** `2019: 1.14` | `2020: 1.18` | `2021: 1.94` | `2022: 2.31` | `2023: 1.66`

---


### `58A8JPe6` (`iv_skew` Rung 5/5 Finale) — Submitted `33rd` (`2026-12-20 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 20` | `Truncation 0.07`
* **Metrics (2019–2023):** Sharpe `2.84` | Fitness `3.60` | Turnover `4.20%` | Returns `20.11%` | Drawdown `5.72%` | Margin `95.70 bps` | Sub-Univ `1.61 >= 1.23` | SC `0.7539` (`+10%` PASS)

### `RRlkNbe1` (`cfps_yield` Rung 2/3) — Submitted `34th` (`2026-12-20 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `cfps_yield` Rung 2
* **Metrics (2019–2023):** Sharpe `1.66` | Fitness `1.25` | Turnover `9.78%` | Returns `7.11%` | Drawdown `4.39%` | Margin `14.54 bps` | Sub-Univ `1.36 >= 0.72` | SC `0.7929` (`+10%` PASS)

### `O0M7v3Rv` (`fwd_eps_yield` Rung 1/6) — Submitted `35th` (`2026-12-20 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.25` | Fitness `1.16` | Turnover `8.94%` | Returns `10.76%` | Drawdown `11.96%` | Margin `24.07 bps` | Sub-Univ `0.79 >= 0.54` | SC `0.6248 <= 0.70`

### `YPE7dnNv` (`fwd_eps_yield` Rung 2/6) — Submitted `36th` (`2026-12-21 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 35` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.38` | Fitness `1.31` | Turnover `8.80%` | Returns `11.34%` | Drawdown `9.16%` | Margin `25.78 bps` | Sub-Univ `1.23 >= 0.60` | SC `0.5804 <= 0.70`

### `JjWE3ZXE` (`ebitda_ev` Rung 3/4) — Submitted `37th` (`2026-12-21 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.84` | Fitness `1.46` | Turnover `16.64%` | Returns `10.46%` | Drawdown `5.72%` | Margin `12.57 bps` | Sub-Univ `1.22 >= 0.80` | SC `0.9316` (`+10%` PASS)

### `blrWdl96` (`cfps_yield` Rung 3/3 Finale) — Submitted `38th` (`2026-12-21 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.86` | Fitness `1.21` | Turnover `22.30%` | Returns `9.48%` | Drawdown `4.52%` | Margin `8.50 bps` | Sub-Univ `1.16 >= 0.81` | SC `0.7043` (`+10%` PASS)

### `9qdAqpoK` (`call_30_120` Rung 1/2) — Submitted `39th` (`2026-12-21 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.57` | Fitness `1.02` | Turnover `21.34%` | Returns `8.95%` | Drawdown `11.65%` | Margin `8.39 bps` | Sub-Univ `0.81 >= 0.68` | SC `0.4912 <= 0.70`

### `2rXKoE75` (`cfps_disp` Analyst CFPS Dispersion + 3d Rev) — Submitted `40th` (`2026-12-21 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.90` | Fitness `1.27` | Turnover `28.74%` | Returns `12.94%` | Drawdown `8.56%` | Margin `9.00 bps` | Sub-Univ `1.22 >= 0.82` | SC `0.5214 <= 0.70`

### `6XolbX0O` (`fwd_eps_yield` Rung 3/6) — Submitted `41st` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 25` | `Truncation 0.05`
* **Metrics (2019–2023):** Sharpe `1.57` | Fitness `1.63` | Turnover `12.12%` | Returns `13.54%` | Drawdown `7.03%` | Margin `22.33 bps` | Sub-Univ `1.27 >= 0.68` | SC `0.9055` (`+10%` PASS)

### `kqWr83O6` (`ebitda_ev` Rung 4/4 Finale) — Submitted `42nd` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `2.05` | Fitness `1.51` | Turnover `23.53%` | Returns `12.79%` | Drawdown `5.77%` | Margin `10.87 bps` | Sub-Univ `1.30` PASS | SC `0.9649` (`+10%` PASS)

### `3qkrdzqO` (`A1rWPNZE` `scl12_buzz` Rung 2/2 Finale) — Submitted `43rd` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 45` | `Truncation 0.04`
* **Metrics (2019–2023):** Sharpe `1.80` | Fitness `1.10` | Turnover `25.79%` | Returns `9.56%` | Drawdown `4.57%` | Margin `7.41 bps` | Sub-Univ `1.67` PASS | SC `0.9321` (`+10%` PASS)

### `6XovKdQP` (`nws12_ah` Rung 2/3) — Submitted `44th` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.77` | Fitness `1.07` | Turnover `7.93%` | Returns `4.53%` | Drawdown `2.44%` | Margin `11.42 bps` | Sub-Univ `1.48` PASS | SC `0.7088` (`+10%` PASS)

### `ZYdWROrQ` (`call_30_120` Rung 2/2 Finale) — Submitted `45th` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.92` | Fitness `1.24` | Turnover `25.87%` | Returns `10.82%` | Drawdown `9.64%` | Margin `8.36 bps` | Sub-Univ `0.94` PASS | SC `0.8976` (`+10%` PASS)

### `78vjV60x` (`fwd_eps_yield` Rung 4/6) — Submitted `46th` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.76` | Fitness `1.43` | Turnover `8.98%` | Returns `8.22%` | Drawdown `6.35%` | Margin `18.31 bps` | Sub-Univ `1.25` PASS | SC `0.8496` (`+10%` PASS)

### `E58VjPRK` (`cfps_coverage` Rung 1) — Submitted `47th` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.56` | Fitness `1.04` | Turnover `28.03%` | Returns `12.54%` | Drawdown `9.40%` | Margin `8.95 bps` | Sub-Univ `1.44` PASS | SC `0.3910 <= 0.70`

### `P0Y0b5nJ` (`E5NpGGYP` 30d Call IV Rung 1/3) — Submitted `48th` (`2026-12-22 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 35` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.44` | Fitness `1.03` | Turnover `15.52%` | Returns `7.99%` | Drawdown `6.71%` | Margin `10.29 bps` | Sub-Univ `0.97 >= 0.62` | SC `<= 0.70` PASS

### `QPN7rNXK` (`fwd_eps_yield` Rung 5/6) — Submitted `49th` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.94` | Fitness `1.79` | Turnover `10.00%` | Returns `10.61%` | Drawdown `6.56%` | Margin `21.21 bps` | Sub-Univ `1.32 >= 0.84` | SC `0.9096` (`+10%` PASS)

### `npe7wLeE` (`fwd_eps_yield` Rung 6/6 Finale) — Submitted `50th` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `2.32` | Fitness `1.75` | Turnover `23.05%` | Returns `13.09%` | Drawdown `4.12%` | Margin `11.36 bps` | Sub-Univ `1.55 >= 1.00` | SC `0.8146` (`+10%` PASS)

### `Vkmg06AM` (`nws12_ah` Rung 3/3 Finale) — Submitted `51st` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.97` | Fitness `1.15` | Turnover `18.28%` | Returns `6.21%` | Drawdown `3.63%` | Margin `6.79 bps` | Sub-Univ `1.57 >= 0.85` | SC `0.5730 <= 0.70`

### `2rX9mMZw` (`vrp_120` Rung 1/3) — Submitted `52nd` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.51` | Fitness `1.01` | Turnover `19.77%` | Returns `8.80%` | Drawdown `4.56%` | Margin `8.90 bps` | Sub-Univ `0.84 >= 0.65` | SC `0.6146 <= 0.70`

### `e7VWG7ag` (`af_cfps_yield` Breakout) — Submitted `53rd` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `2.07` | Fitness `1.91` | Turnover `9.28%` | Returns `10.59%` | Drawdown `5.12%` | Margin `22.82 bps` | Sub-Univ `1.41 >= 0.90` | SC `0.7579` (`+10%` PASS)

### `LLmEdxEM` (`vrp_120` Rung 2/3) — Submitted `54th` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 35` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.73` | Fitness `1.23` | Turnover `16.62%` | SC `0.5005` (`+10%` PASS)

### `A1rePm8Q` (`vrp_120` Rung 3/3 Finale) — Submitted `55th` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 35` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `2.17` | Fitness `1.81` | Turnover `17.47%` | SC `0.4268` (`+10%` PASS)

### `rKNwpZpE` (`70% af_div_yield + 30% rev3`) — Submitted `56th` (`2026-12-23 EST`)
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 30` | `Truncation 0.06`
* **Metrics (2019–2023):** Sharpe `1.39` | Fitness `1.08` | Turnover `7.38%` | SC `<= 0.70` PASS

## 2. Submitted Alphas (Recent Session)

### `JjWdmXlE` (`xA2mep7b`) — `actual_cashflow_per_share_value_quarterly / close` + 3d Reversal (`market`, `Decay 40`)
* **Submitted:** `12/19/2026 EST` (`4:39 PM IST` Dec 19 — **32nd** total submitted Alpha, `cfps_yield` Ladder Rung 1)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 10), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 40` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.40` | Fitness `1.26` | Turnover `9.69%` | Returns `10.11%` | Drawdown `9.05%` | Margin `20.86 bps`
* **Checks (8/8 PASS):** Sub-univ `1.17 >= 0.61` | Self-Corr `0.5436 <= 0.70`
* **Yearly Sharpe:** `2019: 0.09` | `2020: 2.47` | `2021: 1.15` | `2022: 2.38` | `2023: 0.18`

### `O0M9qegp` (`88E8vn3a`) — 30d IV Skew `ts_delay(..., 7)` Cap-Group Neutralized (`industry`, `Decay 25`)
* **Submitted:** `12/19/2026 EST` (`4:35 PM IST` Dec 19 — **31st** total submitted Alpha, 30d IV Skew Ladder Rung 4/5)
* **Expression:**
  ```text
  iv_skew = ts_delay(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 7);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(iv_skew, cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.07` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.47` | Fitness `2.52` | Turnover `15.64%` | Returns `16.30%` | Drawdown `8.70%` | Margin `20.85 bps`
* **Checks (8/8 PASS):** Sub-univ `1.22` | Self-Corr `0.7734` (PASS via `+10.0%` Sharpe rule over `1YlnXWkm` `2.24`)
* **Yearly Sharpe:** `2019: 3.20` | `2020: 2.07` | `2021: 1.53` | `2022: 4.56` | `2023: 1.06`

### `O0M5Jdl7` (`omJ5PKr2`) — `ebitda / enterprise_value` + 3d Reversal (`market`, `Decay 25`)
* **Submitted:** `12/18/2026 EST` (`8:51 PM IST` Dec 18 — **30th** total submitted Alpha, `ebitda_ev` Ladder Rung 2/4)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), market) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 25` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.40` | Fitness `1.16` | Turnover `22.27%` | Returns `15.23%` | Drawdown `15.02%` | Margin `13.68 bps`
* **Checks (8/8 PASS):** `CONCENTRATED_WEIGHT` PASS | Self-Corr `PASS`
* **Yearly Sharpe:** `2019: 1.59` | `2020: 2.00` | `2021: 0.67` | `2022: 1.79` | `2023: 1.18`

### `1YlnXWkm` (`le5egJoA`) — 30d IV Skew `ts_mean(..., 240)` Cap-Group Neutralized (`industry`, `Decay 25`)
* **Submitted:** `12/18/2026 EST` (`8:31 PM IST` Dec 18 — **29th** total submitted Alpha, 30d IV Skew Ladder Rung 3/5)
* **Expression:**
  ```text
  iv_skew = ts_mean(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 240);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(iv_skew, cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.07` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.24` | Fitness `2.61` | Turnover `2.90%` | Returns `16.91%` | Drawdown `6.72%` | Margin `116.55 bps`
* **Checks (8/8 PASS):** Sub-univ `1.14 >= 0.97` | Self-Corr `0.4079 <= 0.70` (vs `npew8N8d`)
* **Yearly Sharpe:** `2019: 2.63` | `2020: 1.87` | `2021: 1.20` | `2022: 4.20` | `2023: 1.20`

### `blr7Q2Lq` (`vRp3ZpXA`) — `nws12_afterhsz_sl` (`ts_mean 120`) + 3d Reversal (`market`, `Decay 25`)
* **Submitted:** `12/17/2026 EST` (`5:06 PM IST` Dec 17 — **28th** total submitted Alpha, `nws12_ah` Ladder Rung 1)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), 120)) + rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 25` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.58` | Fitness `1.13` | Turnover `9.23%` | Returns `6.42%` | Drawdown `3.37%` | Margin `13.92 bps`
* **Checks (8/8 PASS):** Sub-univ `1.40 >= 0.68` | Self-Corr `0.6725 <= 0.70`
* **Yearly Sharpe:** `2019: 1.16` | `2020: 2.41` | `2021: 1.26` | `2022: 2.08` | `2023: 0.72`

### `npew8N8d` (`Wjoj78aQ`) — 30d IV Skew Cap-Group Neutralized (`market`, `Decay 20`)
* **Submitted:** `12/17/2026 EST` (`5:00 PM IST` Dec 17 — **27th** total submitted Alpha, 30d IV Skew Ladder Rung 2)
* **Expression:**
  ```text
  iv_skew = ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(iv_skew, cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 20` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.03` | Fitness `1.99` | Turnover `16.73%` | Returns `16.03%` | Drawdown `10.30%` | Margin `19.15 bps`
* **Checks (8/8 PASS):** Sub-univ `1.01 >= 0.88` | Self-Corr `0.9604` (PASS via `+10.0%` Sharpe rule over `58Ao6aqJ` `1.70`)
* **Yearly Sharpe:** `2019: 2.18` | `2020: 1.63` | `2021: 1.36` | `2022: 4.20` | `2023: 0.57`

### `rKNvJKod` (`rKNgRgX3`) — `ebitda / enterprise_value` + 5d Reversal (`industry`, `Decay 25`)
* **Submitted:** `12/16/2026 EST` (`5:59 PM IST` Dec 16 — **26th** total submitted Alpha, `ebitda_ev` Ladder Rung 1)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(ebitda / enterprise_value, 15), 3), 60)) + rank(ts_zscore(-ts_delta(close, 5), 10)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.25` | Fitness `1.02` | Turnover `11.27%` | Returns `8.39%` | Drawdown `8.84%` | Margin `14.88 bps`
* **Checks (8/8 PASS):** Sub-univ `0.84 >= 0.54` | Self-Corr `0.6737 <= 0.70` (vs `LLE8w9L6`)
* **Yearly Sharpe:** `2019: 2.02` | `2020: 2.31` | `2021: 0.43` | `2022: 1.32` | `2023: 0.63`

### `j2PbdgP9` (`YPEKZE3o`) — `scl12_buzz` + 3d Price Reversal (`sector`, `Decay 45`)
* **Submitted:** `12/16/2026 EST` (`5:56 PM IST` Dec 16 — **25th** total submitted Alpha, `A1rWPNZE` Ladder Rung 1)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(scl12_buzz, 15), 20), 15) + ts_rank(-ts_delta(close, 3), 10), sector), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Sector` | `Decay 45` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.58` | Fitness `1.02` | Turnover `24.70%` | Returns `10.38%` | Drawdown `5.59%` | Margin `8.41 bps`
* **Checks (8/8 PASS):** Sub-univ `1.32 >= 0.68` | Self-Corr `0.6604 <= 0.70`
* **Yearly Sharpe:** `2019: 0.55` | `2020: 1.70` | `2021: 2.04` | `2022: 2.22` | `2023: 0.88`

### `58Ao6aqJ` (`6XoXdOaK`) — 30d IV Skew `ts_delay(..., 3)` (`market`, `Decay 15`)
* **Submitted:** `12/16/2026 EST` (`5:49 PM IST` Dec 16 — **24th** total submitted Alpha, 30d IV Skew Ladder Rung 1)
* **Expression:**
  ```text
  iv_skew = ts_delay(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 3);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(iv_skew, cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 15` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.70` | Fitness `1.35` | Turnover `20.12%` | Returns `12.61%` | Drawdown `10.85%` | Margin `12.54 bps`
* **Checks (8/8 PASS):** Self-Corr `0.4969 <= 0.70`
* **Yearly Sharpe:** `2019: 1.80` | `2020: 1.47` | `2021: 0.87` | `2022: 3.83` | `2023: 0.32`

### `N1Jx1YlE` — `0.3 * rank(ROA) + 0.7 * rank(3d Reversal)` (`industry`, `Decay 25`)
* **Submitted:** `12/15/2026 EST` (`8:46 PM IST` Dec 15 — **23rd** total submitted Alpha, `+10%` Sharpe ladder over `le5pekr8`)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(0.3 * rank(ts_zscore(operating_income / assets, 60)) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 25` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.73` | Fitness `1.06` | Turnover `22.73%` | Returns `8.52%` | Drawdown `4.75%` | Margin `7.50 bps`
* **Checks (8/8 PASS):** Sub-univ `0.91 >= 0.75` | Self-Corr `0.7292` (PASS via `+10%` Sharpe rule over `le5pekr8`)
* **Yearly Sharpe:** `2019: 0.36` | `2020: 2.10` | `2021: 1.05` | `2022: 3.07` | `2023: 1.93`

### `le5pekr8` — `group_rank(ROA, industry) + rank(3d Reversal)` (`industry`, `Decay 20`)
* **Submitted:** `12/15/2026 EST` (`8:44 PM IST` Dec 15 — **22nd** total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(group_rank(ts_zscore(operating_income / assets, 120), industry) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 20` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.45` | Fitness `1.01` | Turnover `10.65%` | Returns `6.04%` | Drawdown `5.62%` | Margin `11.34 bps`
* **Checks (8/8 PASS):** Sub-univ `1.25 >= 0.63` | Self-Corr `0.5947 <= 0.70`
* **Yearly Sharpe:** `2019: -0.12` | `2020: 0.43` | `2021: 2.41` | `2022: 3.15` | `2023: 1.26`

### `xAVpGe2n` — `operating_income / close` + 3d Price Reversal (50/50 Decayed Blend, `industry`, `Decay 12`)
* **Submitted:** `12/14/2026 EST` (`12:38 PM IST` Dec 14 — 21st total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(0.5 * ts_decay_linear(ts_rank(ts_backfill(operating_income / close, 15), 40), 8) + 0.5 * ts_decay_linear(ts_zscore(-ts_delta(close, 3), 5), 8), industry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 12` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.74` | Fitness `1.29` | Turnover `18.67%` | Returns `10.22%` | Drawdown `3.97%` | Margin `10.95 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `1.32 >= 0.75` | Self-Correlation `0.6135 <= 0.70`
* **Yearly Sharpe:** `2019: 2.40` | `2020: 2.68` | `2021: 1.78` | `2022: 1.81` | `2023: 0.96`

### `0mx6YvK6` (`np6Xb0Rw` / `P1m`) — 50/50 P1 (120d PCR + IV Skew) + U1a Blend
* **Submitted:** `12/13/2026 EST` (`1:13 PM IST` Dec 13 — 20th total submitted Alpha)
* **Expression:**
  ```text
  s1 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15);
  event = volume > ts_mean(volume, 20);
  s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(0.50 * rank(s1) + 0.50 * rank(s2), cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 15` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.75` | Fitness `1.36` | Turnover `15.68%` | Returns `9.46%` | Drawdown `5.10%` | Margin `12.07 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `0.76 >= 0.76` | Self-Correlation `0.6642 < 0.7`
* **Yearly Sharpe:** `2019: 1.48` | `2020: 1.59` | `2021: 2.09` | `2022: 2.03` | `2023: 1.61`

### `LLE8w9L6` — `operating_income / close` (Decayed) + 3d Price Reversal (`subindustry`, `Decay 35`)
* **Submitted:** `12/12/2026 EST` (19th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(rank(ts_zscore(ts_backfill(operating_income / close, 15), 60)), 35) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 35` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.39` | Fitness `1.02` | Turnover `9.00%` | Returns `6.68%` | Drawdown `4.31%` | Margin `14.84 bps`
* **Checks (8/8 PASS):** Self-Correlation `0.6006 <= 0.70`

### `KPvrYPop` (`npmdNJwE`) — `operating_income / sharesout` + 3d Price Reversal (`market`, `Decay 15`)
* **Submitted:** `12/11/2026 EST` (`3:30 PM IST` Dec 11 — 18th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(rank(ts_rank(ts_backfill(operating_income / sharesout, 15), 60)) + rank(ts_zscore(-ts_delta(close, 3), 5)), market), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Market` | `Decay 15` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.71` | Fitness `1.30` | Turnover `15.50%` | Returns `9.00%` | Drawdown `5.56%` | Margin `11.61 bps`
* **Checks (8/8 PASS):** Self-Correlation `0.3724 <= 0.70`
* **Yearly Sharpe:** `2019: 2.30` | `2020: 1.96` | `2021: 2.10` | `2022: 1.84` | `2023: 0.94`

### `P0x7nJLW` (`vRYo05mG`) — Intraday `vwap - close` 90d Z-Score (Decay 60)
* **Submitted:** `12/10/2026 EST` (`7:33 PM IST` Dec 10 — 17th total submitted Alpha)
* **Expression:**
  ```text
  sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 90);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(sig0, cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 60` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.78` | Fitness `1.06` | Turnover `26.30%` | Returns `9.28%` | Drawdown `3.84%` | Margin `7.05 bps`
* **Yearly Sharpe:** `2019: 1.89` | `2020: 3.48` | `2021: 1.16` | `2022: 1.39` | `2023: 1.70`

### `MPdpP50a` — Negated `ZYgWoOg8` (Analyst Revision × Returns, +10% Sharpe Rule)
* **Submitted:** `12/09/2026 EST` (`6:55 PM IST` Dec 9 — 16th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(-1 * ts_rank(ts_backfill(analyst_revision_rank_derivative, 20) * ts_rank(returns, 5), 20), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 20` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.46` | Fitness `1.14` | Turnover `54.08%` | Returns `11.55%` | Drawdown `4.98%` | Margin `4.27 bps`
* **Checks (8/8 PASS):** Sub-univ `2.07 > 1.07` | Self-Corr `0.9243` (PASS via +10% Sharpe rule)
* **Yearly Sharpe:** `2019: 0.26` | `2020: 3.01` | `2021: 3.36` | `2022: 2.34` | `2023: 2.80`

### `LLE6N212` — `QPOj9Krg` Tuned (`operating_income / close` × `implied_volatility_call_30`, Decay 10)
* **Submitted:** `12/07/2026 EST` (`7:15 AM IST` Dec 8 — 16th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(operating_income / close, 15), 40) * ts_rank(ts_backfill(implied_volatility_call_30, 15), 20), 10), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Subindustry` | `Decay 10` | `Truncation 0.06` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.52` | Fitness `1.10` | Turnover `12.67%` | Returns `6.66%` | Drawdown `4.16%` | Margin `10.51 bps`
* **Yearly Sharpe:** `2019: 1.91` | `2020: 2.38` | `2021: 1.13` | `2022: 2.22` | `2023: 0.13`

### `MPdqXvJa` — Negated `gJXwpGGg` (Analyst Revision × 5d Close Delta)
* **Logged:** `12/07/2026 EST` (`10:18 PM IST` Dec 7 — check Self-Correlation & Submit)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(-1 * ts_rank(analyst_revision_rank_derivative, 20) * ts_rank(ts_delta(close, 5), 10), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 15`
* **Metrics (2019–2023):** Sharpe `1.75` | Fitness `1.05` | Turnover `27.04%` | Returns `9.72%` | Drawdown `5.59%` | Margin `7.19 bps`
* **Yearly Sharpe:** `2019: 0.07` | `2020: 1.49` | `2021: 2.62` | `2022: 2.38` | `2023: 1.27`

### `ZYgZAJ6x` — Submitted (`12/06/2026 EST`)
* **Submitted:** `12/06/2026 EST` (`8:39 AM IST` Dec 7 — 14th total submitted Alpha)
* **Metrics (2019–2023):** Sharpe `1.91` | Fitness `1.26` | Turnover `15.57%` | Returns `6.81%` | Drawdown `2.89%` | Margin `8.74 bps`
* **Yearly Sharpe:** `2019: 2.03` | `2020: 4.63` | `2021: 2.13` | `2022: 0.43` | `2023: 0.99`

### `j2ovl7X9` — Analyst Revision × Returns + VWAP Reversal Blend
* **Submitted:** `12/05/2026 EST` (13th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(-0.85 * rank(ts_decay_linear(ts_rank(ts_backfill(analyst_revision_rank_derivative, 20) * ts_rank(returns, 5), 20), 20)) + 0.15 * rank(-ts_delta(vwap, 3)), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 14` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`

### `9qG21mEd` (`P1h`) — 120d IV Skew + U1a Blend
* **Submitted:** `12/04/2026 EST` (`8:06 AM IST` Dec 5 — 12th total submitted Alpha)
* **Expression:**
  ```text
  s1 = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15);
  event = volume > ts_mean(volume, 20);
  s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
  cap_group = bucket(rank(cap), range="0.1,1,0.2");
  sig = group_neutralize(0.45 * rank(s1) + 0.55 * rank(s2), cap_group);
  scale(winsorize(sig, std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Industry` | `Decay 15` | `Truncation 0.05` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `1.57` | Fitness `1.13` | Turnover `17.93%` | Returns `9.22%` | Drawdown `6.28%` | Margin `10.29 bps`
* **Checks (8/8 PASS):** Sub-universe Sharpe `0.70 > 0.68` | Self-Correlation `0.6765 < 0.7`
* **Yearly Sharpe:** `2019: 1.16` | `2020: 1.18` | `2021: 1.82` | `2022: 2.03` | `2023: 1.72`

### `omPbp28n` — Analyst Revision Rank Derivative × Returns Reversal (Discovered by `brain_miner.py`)
* **Submitted:** `12/03/2026 EST` (`8:30 AM IST` Dec 4 — 11th total submitted Alpha)
* **Expression:**
  ```text
  scale(winsorize(group_neutralize(-1 * ts_rank(ts_backfill(analyst_revision_rank_derivative, 20) * ts_rank(returns, 5), 20), bucket(rank(cap), range="0.1,1,0.2")), std=2.5))
  ```
* **Settings:** `USA` | `TOP3000` | `Delay 1` | `Sector` | `Decay 35` | `Truncation 0.04` | `Pasteurization On` | `Unit Handling Verify` | `NaN Handling Off`
* **Metrics (2019–2023):** Sharpe `2.19` | Fitness `1.14` | Turnover `53.37%` | Returns `14.36%` | Drawdown `6.57%` | Margin `5.38 bps`
* **Yearly Sharpe:** `2019: -0.36` | `2020: 2.67` | `2021: 3.19` | `2022: 2.49` | `2023: 2.06`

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
| `3qG2WrKZ` | `s1 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15); event = volume > ts_mean(volume, 20); s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(0.65 * rank(s1) + 0.35 * rank(s2), cap_group); scale(winsorize(sig, std=2.5))` | Industry / 15 / 0.05 | **1.94** | **1.61** | 13.63% | 9.43% | 4.85% | 13.85 bps | All 5 yrs >= `1.58` Sharpe; missed Sub-univ (`0.68 < 0.84`), rescued in `np6Xb0Rw` |
| `pwWpgQdV` | `sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 90); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 26 / 0.05 | **1.81** | 0.92 | 34.80% | 9.01% | 3.81% | 5.18 bps | Sub-univ `1.09` PASS; Fitness `0.92 < 1.0` |
| `78G2ER62` | `sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 90); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 22 / 0.05 | **1.91** | 0.96 | 37.33% | 9.51% | 3.80% | 5.09 bps | All 5 yrs positive (`2023: 1.02`), Sub-univ `1.21` PASS; missed Fitness by `0.04` |
| `6XG2V2VL` | `iv_skew = ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(iv_skew, cap_group); scale(winsorize(sig, std=2.5))` | Sector / 15 / 0.02 | **2.25** | **2.24** | 17.56% | 17.34% | 10.76% | 19.75 bps | Sub-univ `0.87 < 0.97` |
| `wpNvMA3p` | `sig0 = ts_decay_linear(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 3); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 22 / 0.05 | 1.53 | 0.83 | 24.28% | 7.20% | 6.40% | 5.93 bps | Sub-univ `0.94` PASS; Fitness `0.83 < 1.0` |
| `N1K2vYog` | `s1 = ts_decay_linear(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 3); event = volume > ts_mean(volume, 20); s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(0.5 * rank(s1) + 0.5 * rank(s2), cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 25 / 0.05 | 1.35 | 0.87 | 17.44% | 7.30% | 4.27% | 8.37 bps | Sub-univ `1.14` PASS; Fitness `0.87 < 1.0` |
| `N1K29w2g` | `event = volume > 1.15 * adv20; sig0 = ts_decay_linear(trade_when(event, -ts_zscore(vwap / ts_mean(vwap, 10), 20), -1), 4); cap_group = bucket(rank(cap), range="0.1,1,0.2"); sig = group_neutralize(sig0, cap_group); scale(winsorize(sig, std=2.5))` | Subindustry / 12 / 0.05 | 0.86 | 0.42 | 15.89% | 3.85% | 4.82% | 4.85 bps | Sub-univ PASS; Sharpe/Fitness below cutoff |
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
