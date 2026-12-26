# Verified `+10%` Sharpe Ladders (`E5NpGGYP` & `mLdmelN5`)

Saved from the 50-possibility-per-alpha PnC run on **2026-12-15** (`8/8 PASS` verified). Submit each ladder strictly in **ascending Sharpe order** (`1 alpha / EST day`).

---

## 1. `E5NpGGYP` Ladder (`30d Call IV + 3d Price Reversal`) — **3 Clean Rungs (`SC <= 0.58`)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`P0Y0b5nJ` (SUBMITTED `48th`)** | **`1.44`** | `1.25` | `1.03` | `15.52%` | `0.4642` | `SUBINDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 2** | **`2rXroZQ5`** | **`1.72`** | `1.584` (`1.10×1.44`) | `1.21` | `18.81%` | `0.4731` | `SUBINDUSTRY` \| `D=40` \| `T=0.06` |
| **Rung 3** | **`E585PP61`** | **`2.01`** | `1.892` (`1.10×1.72`) | **`1.39`** | `23.94%` | `0.5763` | `SUBINDUSTRY` \| `D=40` \| `T=0.06` |

*(Backup Rung 1 if needed: `pwMwkLeo` `S=1.43, F=1.01, SC=0.5258`, or Rung 2: `JjWj1Zal` `S=1.61, F=1.09, SC=0.4990` / `xA2AoQ6m` `S=1.63, F=1.14, SC=0.5103`.)*

### Expressions
* **Rung 1 (`P0Y0b5nJ`):**
  ```text
  scale(winsorize(group_neutralize(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 40) + ts_zscore(-ts_delta(close, 3), 10), subindustry), std=2.5))
  ```
* **Rung 2 (`2rXroZQ5`):**
  ```text
  scale(winsorize(group_neutralize(signed_power(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 20), 0.5) + signed_power(ts_zscore(-ts_delta(close, 3), 10), 0.5), subindustry), std=2.5))
  ```
* **Rung 3 (`E585PP61`):**
  ```text
  scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(implied_volatility_call_30, 15), 20), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))
  ```

---

## 2. `mLdmelN5` Ladder (`ROA: operating_income / assets + 3d Reversal`) — **SUBMITTED (`12/15/2026 EST`)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Status |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`le5pekr8`** | **`1.45`** | `1.25` | `1.01` | `10.65%` | `0.5947` | **SUBMITTED (`22nd`)** |
| **Rung 2** | **`N1Jx1YlE`** | **`1.73`** | `1.595` (`1.10×1.45`) | `1.06` | `22.73%` | `0.7292` (`+10%` PASS) | **SUBMITTED (`23rd`)** |

---

## 3. `0mx5MGr6` (`operating_income / cap` + 3d Reversal) — High-Sharpe `+10%` Breakouts
Because `xAVpGe2n` (`1.74`) and `N1Jx1YlE` (`1.73`) are already submitted, lower `0mx5MGr6` variants (`1.26–1.71`) fail `SELF_CORRELATION` (`0.72–0.89`). Only variants **`>= 1.92` Sharpe** (`1.10 × 1.74`) can clear via the `+10%` Sharpe rule — check these on BRAIN UI:

- **`zq2KEOPK`** (`0.2 * group_rank(oi/cap) + 0.8 * rank(rev3)`, `SUBINDUSTRY`, `D=30`, `T=0.06`): **`Sharpe = 1.96` | `Fitness = 1.27` | `TO = 26.79%`**
  ```text
  scale(winsorize(group_neutralize(0.2 * group_rank(ts_zscore(ts_backfill(operating_income, 15) / cap, 20), subindustry) + 0.8 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))
  ```
- **`A1rj2Mne`** (`0.3 * group_rank(oi/cap) + 0.7 * rank(rev3)`, `INDUSTRY`, `D=25`, `T=0.06`): **`Sharpe = 1.93` | `Fitness = 1.38` | `TO = 24.05%`**
  ```text
  scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(operating_income, 15) / cap, 20), industry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
*(Note: Submit `A1rj2Mne` `1.93` BEFORE `zq2KEOPK` `1.96`? Wait: `1.96 / 1.93` is `< +10%`, so pick whichever passes live Check Submission with better Fitness/Sharpe — `A1rj2Mne` `F=1.38` vs `zq2KEOPK` `S=1.96`!)*

---

## 4. `A1rWPNZE` Ladder (`scl12_buzz` Social Buzz + 3d Reversal) — **18 Passing (`2`-Rung Low-SC Ladder)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`YPEKZE3o` → `j2PbdgP9` (SUBMITTED)** | **`1.58`** | `1.25` | `1.02` | `24.70%` | `0.6604` | `SECTOR` \| `D=45` \| `T=0.04` |
| **Rung 2** | **`3qkrdzqO` (SUBMITTED `43rd`)** | **`1.80`** | `1.738` (`1.10×1.58`) | `1.10` | `25.79%` | `0.6186` | `INDUSTRY` \| `D=45` \| `T=0.04` |

*(Ultra-low-SC standalone alternative: **`omJ5Qz9v`** `S=1.72, F=1.08, SC=0.5893` — `0.6 * buzz + 0.4 * rev3`, `INDUSTRY D=45 T=0.04`; or **`rKNgQEMa`** `S=1.78, F=1.15, SC=0.6836`.)*
* **Rung 1 (`YPEKZE3o`):**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(scl12_buzz, 15), 20), 15) + ts_rank(-ts_delta(close, 3), 10), sector), std=2.5))
  ```
* **Rung 2 (`3qkrdzqO`):**
  ```text
  scale(winsorize(group_neutralize(ts_decay_linear(ts_rank(ts_backfill(scl12_buzz, 15), 20), 15) + ts_rank(-ts_delta(close, 2), 10), industry), std=2.5))
  ```

---

## 5. `j2oAel3W` Ladder (`implied_volatility_put_30 - put_120` Vol Term Structure + 3d Rev) — **3 Passing (`2`-Rung Low-SC Ladder)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`WjoQaNrG`** | **`1.55`** | `1.25` | `1.01` | `19.52%` | `0.5440` | `INDUSTRY` \| `D=40` \| `T=0.05` |
| **Rung 2** | **`XgvQ2geb`** | **`1.76`** | `1.705` (`1.10×1.55`) | `1.18` | `25.86%` | `0.6250` | `INDUSTRY` \| `D=40` \| `T=0.05` |

* **Rung 1 (`WjoQaNrG`):**
  ```text
  scale(winsorize(group_neutralize(0.5 * rank(ts_zscore(ts_backfill(implied_volatility_put_30 - implied_volatility_put_120, 15), 20)) + 0.5 * rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```
* **Rung 2 (`XgvQ2geb`):**
  ```text
  scale(winsorize(group_neutralize(0.3 * rank(ts_zscore(ts_backfill(implied_volatility_put_30 - implied_volatility_put_120, 15), 20)) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))
  ```

---

## 6. `qMY1n3KA` Family (`pv1` Volume Surge + 3d Rev)
- **`qMY1n3KA`** (`0.7 rev + 0.3 vol`, `SUBINDUSTRY D=40 T=0.06`): `S=1.75` | `F=1.06` | `SC=0.6603`
- **`N1JmnXp8`** (`0.8 rev + 0.2 vol`, `SUBINDUSTRY D=45 T=0.05`): `S=1.77` | `F=1.09` | `SC=0.6948`

---

## 7. `ebitda_ev` Family (`ebitda / enterprise_value` + 3d Rev) — **4-Rung Ladder (Rung 1 Submitted)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`rKNgRgX3` → `rKNvJKod` (SUBMITTED)** | **`1.25`** | `1.25` | `1.02` | `11.27%` | `0.6737` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`omJ5PKr2` → `O0M5Jdl7` (SUBMITTED)** | **`1.40`** | `1.375` | `1.16` | `22.27%` | `0.6885` | `MARKET` \| `D=25` \| `T=0.06` |
| **Rung 3** | **`JjWE3ZXE` (SUBMITTED `37th`)** | **`1.84`** | `1.540` | **`1.46`** | `16.64%` | `0.6926` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 4** | **`kqWr83O6` (SUBMITTED `42nd`)** | **`2.05`** | `2.024` | **`1.51`** | `23.53%` | `0.7028` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

* **Rung 1 (`rKNgRgX3`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(ebitda / enterprise_value, 15), 3), 60)) + rank(ts_zscore(-ts_delta(close, 5), 10)), industry), std=2.5))`
* **Rung 2 (`omJ5PKr2`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), market) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))`
* **Rung 3 (`JjWE3ZXE`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`
* **Rung 4 (`kqWr83O6`):** `scale(winsorize(group_neutralize(0.2 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), subindustry) + 0.8 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 8. `nws12_ah` Family (`ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), W)` + 3d Rev) — **3-Rung Ultra-Low-SC Ladder (Rung 1 Submitted)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`vRp3ZpXA` → `blr7Q2Lq` (SUBMITTED)** | **`1.58`** | `1.25` | `1.13` | `9.23%` | `0.6725` | `MARKET` \| `D=25` \| `T=0.06` (`ts_mean 120`) |
| **Rung 2** | **`6XovKdQP` (SUBMITTED `44th`)** | **`1.77`** | `1.738` (`1.10×1.58`) | `1.07` | `7.93%` | **`0.4551`** | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`ts_mean 80`) |
| **Rung 3** | **`Vkmg06AM` (SUBMITTED `51st`)** | **`1.97`** | `1.947` (`1.10×1.77`) | **`1.15`** | `18.28%` | **`0.4741`** | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`ts_mean 20`) |

*(Extra strong reserves from same run: **`9qdLW8R9`** `S=1.94, F=1.25, SC=0.4923` [`ts_mean 40`, `SUBINDUSTRY D=30`], **`vRp32gZb`** `S=1.89, F=1.25, SC=0.5508` [`ts_mean 60`, `INDUSTRY D=25`], **`N1JvVZx8`** `S=1.62, F=1.06, SC=0.6792` [`ts_mean 20`, `MARKET D=25`], plus **`qMYoOYaV`** `S=2.02, F=1.46` [`ts_mean 40`, `SECTOR D=30` — check UI checks].)*
* **Rung 1 (`vRp3ZpXA`):** `scale(winsorize(group_neutralize(rank(ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), 120)) + rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))`
* **Rung 2 (`6XovKdQP`):** `scale(winsorize(group_neutralize(rank(ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), 80)) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`
* **Rung 3 (`Vkmg06AM`):** `scale(winsorize(group_neutralize(rank(ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), 20)) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 9. `iv_120_skew` & `vwap_range` Highlights (`2026-12-17`)
* **`iv_120_skew` (`ts_mean` dials — check `SubUniv` / `CONCENTRATED_WEIGHT` on BRAIN UI before submitting):**
  * **`ZYdev1vZ`** (`ts_mean 40`, `SUBINDUSTRY D=30 T=0.06`): **`S=1.99` | `F=1.69` | `TO=8.08%`**
  * **`Wjo62Kxo`** (`ts_mean 30`, `INDUSTRY D=25 T=0.06`): **`S=1.90` | `F=1.65` | `TO=9.59%`**
  * **`VkmgbR70`** (`ts_mean 120`, `SUBINDUSTRY D=25 T=0.06`): **`S=1.90` | `F=1.64` | `TO=8.79%`**
  * **`88EdW3jV`** (`ts_mean 180`, `INDUSTRY D=30 T=0.06`): **`S=1.72` | `F=1.49` | `TO=7.68%`**
  * **`P0YdLG3M`** (`ts_mean 40`, `SECTOR D=30 T=0.06`): **`S=1.63` | `F=1.40` | `TO=8.17%`**
  * **`omJMjYA5`** (`ts_mean 80`, `SECTOR D=30 T=0.06`): **`S=1.49` | `F=1.25` | `TO=7.82%`**
* **`vwap_range` (`8/8` checks except tight SC `0.7037+` against `P0x7nJLW`):**
  * Best edge candidate: **`YPEqW7zl`** (`S=1.84`, `F=1.08`, `TO=35.04%`, **`SC=0.7037`**, `SUBINDUSTRY D=30 T=0.06`) — `scale(winsorize(group_neutralize(signed_power(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 0.5) + signed_power(ts_zscore(-ts_delta(close, 3), 10), 0.5), subindustry), std=2.5))`

---

## 10. `call_30_120` Family (`implied_volatility_call_30 - implied_volatility_call_120` + 3d Rev) — **6 Passing (`2`-Rung Ultra-Low-SC Ladder)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`9qdAqpoK` (SUBMITTED `39th`)** | **`1.57`** | `1.25` | `1.02` | `21.34%` | **`0.4912`** | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`ZYdWROrQ` (SUBMITTED `45th`)** | **`1.92`** | `1.727` (`1.10×1.57`) | **`1.24`** | `25.87%` | `0.6485` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

*(Alternatives: `1Ylnk1x6` `S=1.62, F=1.06, SC=0.5208`, `0mNQV0wK` `S=1.63, F=1.04, SC=0.5307`, `O0M51J2J` `S=1.81, F=1.20, SC=0.7012`.)*
* **Rung 1 (`9qdAqpoK`):** `scale(winsorize(group_neutralize(signed_power(ts_zscore(ts_backfill(implied_volatility_call_30 - implied_volatility_call_120, 15), 20), 0.5) + signed_power(ts_zscore(-ts_delta(close, 3), 10), 0.5), industry), std=2.5))`
* **Rung 2 (`ZYdWROrQ`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(implied_volatility_call_30 - implied_volatility_call_120, 15), 20), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 11. `cfps_yield` Family (`actual_cashflow_per_share_value_quarterly / close` + 3d Rev) — **18 Passing (Rung 1 Submitted as `JjWdmXlE`)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`xA2mep7b` → `JjWdmXlE` (SUBMITTED)** | **`1.40`** | `1.25` | **`1.26`** | `9.69%` | **`0.5436`** | `MARKET` \| `D=40` \| `T=0.06` (`delay=10`) |
| **Rung 2** | **`RRlkNbe1` (SUBMITTED `34th`)** | **`1.66`** | `1.540` (`1.10×1.40`) | **`1.25`** | `9.78%` | `0.6212` | `SUBINDUSTRY` \| `D=40` \| `T=0.06` (`delay=7`) |
| **Rung 3** | **`blrWdl96` (SUBMITTED `38th`)** | **`1.86`** | `1.826` (`1.10×1.66`) | **`1.21`** | `22.30%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`w20_80`) |

*(Ultra-low-SC Market/Subindustry options: **`xA2mep7b`** `1.40/1.26, SC=0.5436`, **`pwM18Xro`** `1.47/1.36, SC=0.5847`, **`1YlnowKK`** `1.55/1.51, SC=0.5965`! Alternative 3-rung path: `xA2mep7b` `1.40` → `RRlkNbe1` `1.66` → `blrWdl96` `1.86`.)*
* **Rung 1 (`9qdAJadV`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 4), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), sector), std=2.5))`
* **Rung 2 (`58AqakjN`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 1), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))`
* **Rung 3 (`RRlkNbe1`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 7), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`
* **Rung 4 (`blrWdl96`):** `scale(winsorize(group_neutralize(0.2 * group_rank(ts_zscore(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 60), subindustry) + 0.8 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

*(Note: `eps_yield` hit `GrK38zOP` `S=1.84, F=1.22, SC=0.7492` [`0.2/0.8`, `SUBINDUSTRY D=30`], and `vrp_30_60` timed out on all 50 sims because dividing call IV by `parkinson_volatility_60 + 0.01` hung/timed out in BRAIN.)*

---

## 12. `put_60_120` Family (`implied_volatility_put_60 - implied_volatility_put_120` + 3d Rev) — **15 Passing (`3`-Rung Ultra-Low-SC Ladder)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`58AvM0Zn`** | **`1.50`** | `1.25` | `1.10` | `20.46%` | `0.5678` | `MARKET` \| `D=30` \| `T=0.06` (`delay=2`) |
| **Rung 2** | **`kqWKnrql`** | **`1.66`** | `1.650` (`1.10×1.50`) | `1.06` | `21.55%` | **`0.5191`** | `INDUSTRY` \| `D=25` \| `T=0.05` (`delay=1`) |
| **Rung 3** | **`npeWgXLx`** | **`1.88`** | `1.826` (`1.10×1.66`) | `1.18` | `25.80%` | `0.6640` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`w30_70`) |

*(Ultra-low-SC alternatives: **`akQONQG2`** `1.65/1.01, SC=0.4562`, **`78vdxzoZ`** `1.77/1.19, SC=0.4788`, **`A1r3ngoe`** `1.74/1.17, SC=0.4810`, **`2rXKKMbY`** `1.75/1.27, SC=0.5337`.)*
* **Rung 1 (`58AvM0Zn`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(implied_volatility_put_60 - implied_volatility_put_120, 15), 2), 20)) + rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))`
* **Rung 2 (`kqWKnrql`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(implied_volatility_put_60 - implied_volatility_put_120, 15), 1), 20)) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))`
* **Rung 3 (`npeWgXLx`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(implied_volatility_put_60 - implied_volatility_put_120, 15), 20), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 13. `sales_cap` Family (`actual_sales_value_quarterly / cap` + 3d Rev) — **3 Passing (`2`-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`omJYL3mv`** | **`1.36`** | `1.25` | `1.06` | `20.45%` | `0.6346` | `INDUSTRY` \| `D=25` \| `T=0.06` (`w30_70`) |
| **Rung 2** | **`O0M9Nlgv`** | **`1.60`** | `1.496` (`1.10×1.36`) | `1.15` | `23.54%` | `0.6468` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`w20_80`) |

*(Alternative: `MPexa2X9` `S=1.59, F=1.14, SC=0.6799`.)*

---

## 14. `cfps_disp` Family (`anl4_afv4_cfps_high - cfps_low` + 3d Rev) — **Ultra-Low SC (`0.45–0.51`)**
* **`2rXKoE75` (SUBMITTED `40th`)** (`w20_80`, `INDUSTRY D=25 T=0.06`): **`S=1.90` | `F=1.27` | `TO=28.74%` | `SC=0.5168`**
* **`MPexnr66`** (`w30_70`, `INDUSTRY D=25 T=0.06`): **`S=1.82` | `F=1.26` | `TO=21.50%` | `SC=0.4561`**
* *(Check UI on **`mL0XnEk2`** `S=1.48, F=1.06` [`grp_rank`, `INDUSTRY D=25`] — if it passes, `mL0XnEk2` `1.48` → `2rXKoE75` `1.90` makes a 2-rung ladder!)*


---

## 15. `fwd_eps_yield` Family (`anl4_afv4_eps_mean / close` + 3d Rev) — **36 Passing (6-Rung Ladder, Rung 1 Submitted)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`O0M7v3Rv` (SUBMITTED `35th`)** | **`1.25`** | `1.16` | `8.94%` | `0.6248` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`YPE7dnNv` (SUBMITTED `36th`)** | **`1.38`** | `1.31` | `8.80%` | `0.5804` | `MARKET` \| `D=35` \| `T=0.06` |
| **Rung 3** | **`6XolbX0O` (SUBMITTED `41st`)** | **`1.57`** | `1.63` | `12.12%` | `0.6473` | `MARKET` \| `D=25` \| `T=0.05` |
| **Rung 4** | **`78vjV60x` (SUBMITTED `46th`)** | **`1.76`** | `1.43` | `8.98%` | `0.5536` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 5** | **`QPN7rNXK` (SUBMITTED `49th`)** | **`1.94`** | `1.79` | `10.00%` | `0.6176` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 6** | **`npe7wLeE` (SUBMITTED `50th`)** | **`2.32`** | `1.75` | `23.05%` | `0.6869` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

## 16. `call_60_120` Family (`implied_volatility_call_60 - call_120` + 3d Rev) — **14 Passing (4-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`akQ7ZwE9`** | **`1.42`** | `1.01` | `21.49%` | `0.5289` | `MARKET` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`blrjYgnq`** | **`1.57`** | `1.04` | `19.66%` | `0.4334` | `INDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 3** | **`e7Vz7l5g`** | **`1.74`** | `1.17` | `21.39%` | `0.4631` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 4** | **`QPN7JWJW`** | **`2.00`** | `1.30` | `25.72%` | `0.6398` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

## 17. `div_yield` Family (`actual_dividend_value_quarterly / close` + 3d Rev) — **6 Passing (2-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`3qkpOvj0`** | **`1.25`** | `1.02` | `10.57%` | `0.4808` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`E58GdAoL`** | **`1.45`** | `1.04` | `18.94%` | `0.5632` | `INDUSTRY` \| `D=25` \| `T=0.06` |


## `fwd_cfps_yield` Family (`anl4_afv4_cfps_mean`) — **29 Passing (4-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`e7VQ5Ynz`** | **`1.25`** | `1.07` | `9.31%` | `0.4916` | `INDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 2** | **`akQxKn5W`** | **`1.38`** | `1.25` | `10.35%` | `0.5748` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 3** | **`9qdWlale`** | **`1.58`** | `1.4` | `11.69%` | `0.5945` | `SUBINDUSTRY` \| `D=25` \| `T=0.05` |
| **Rung 4** | **`ZYdAzZz8`** *(upgraded over `zq2b23P8` `1.74`)* | **`1.90`** | `1.39` | `22.14%` | `0.6559` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Alt Rung 4** | **`zq2b23P8`** | **`1.74`** | `1.43` | `15.37%` | `0.5943` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

## `fwd_ni_yield` Family (`adj_net_income_avg`) — **31 Passing (5-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`88EP2gg7`** | **`1.25`** | `1.07` | `8.70%` | `0.6655` | `MARKET` \| `D=35` \| `T=0.06` |
| **Rung 2** | **`j2P8OZeZ`** | **`1.4`** | `1.04` | `8.82%` | `0.6951` | `INDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 3** | **`vRp2ojRG`** | **`1.55`** | `1.24` | `10.44%` | `0.7377` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 4** | **`E58RxLZG`** | **`1.71`** | `1.3` | `9.82%` | `0.7458` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 5** | **`wp2bPNZv`** | **`1.91`** | `1.67` | `13.22%` | `0.7566` | `INDUSTRY` \| `D=20` \| `T=0.05` |

## `sales_annual_cap` Family (`actual_sales_value_annual`) — **1 Passing (1-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`qMYErOzP`** | **`1.28`** | `1.02` | `20.69%` | `0.6448` | `INDUSTRY` \| `D=25` \| `T=0.06` |

## `eps_coverage` Family (`anl4_afv4_eps_number`) — **3 Passing (1-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`78vovMNL`** | **`1.61`** | `1.03` | `7.18%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

## `cfps_coverage` Family (`anl4_afv4_cfps_number`) — **1 Passing (1-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`E58VjPRK` (SUBMITTED `47th`)** | **`1.56`** | `1.04` | `28.03%` | `0.391` | `INDUSTRY` \| `D=25` \| `T=0.06` |

## `ni_ft_yield` Family (`anl4_adjusted_netincome_ft`) — **4 Passing (2-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`QPNvJGdX`** | **`1.27`** | `1.03` | `17.33%` | `0.6606` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 2** | **`2rXA0g0J`** | **`1.54`** | `1.12` | `24.70%` | `0.6705` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

## `vrp_120` Family (`implied_volatility_call_120 - parkinson_volatility_120`) — **20 Passing (3-Rung Ultra-Low-SC Ladder, `SC 0.42–0.56`)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`2rX9mMZw` (SUBMITTED `52nd`)** | **`1.51`** | `1.01` | `19.77%` | `0.5566` | `INDUSTRY` \| `D=25` |
| **Rung 2** | **`LLmEdxEM` (SUBMITTED `54th`)** | **`1.73`** | `1.23` | `16.62%` | `0.5005` | `SUBINDUSTRY` \| `D=35` |
| **Rung 3** | **`A1rePm8Q` (SUBMITTED `55th`)** | **`2.17`** | **`1.81`** | `17.47%` | **`0.4268`** | `INDUSTRY` \| `D=35` |

*(Alt high-SC-safe singles: `1YlOd27k` `S=2.03, F=1.66, SC=0.4448` | `RRl9173g` `S=1.98, F=1.52, SC=0.4200` | `2rX9pzA5` `S=1.58, F=1.38, SC=0.5008`)*

## `fwd_div_yield` Family (`anl4_afv4_div_mean / close`) — **6 Passing (`SC 0.75–0.81` vs existing portfolio)**

| Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---:|---:|---:|---:|---|
| **`O0MRj2q7`** | **`1.46`** | `1.08` | `18.96%` | `0.7719` | `INDUSTRY` \| `D=25` |
| **`KP5v5Qwj`** | **`1.33`** | `1.13` | `13.39%` | `0.7769` | `INDUSTRY` \| `D=20` |
| **`9qd83k7d`** | **`1.32`** | `1.08` | `21.92%` | `0.8107` | `MARKET` \| `D=25` |
| **`wp22ggrQ`** | **`1.29`** | `1.12` | `9.98%` | `0.7552` | `INDUSTRY` \| `D=25` |
| **`78vvE2jv`** | **`1.28`** | `1.11` | `9.66%` | `0.7554` | `INDUSTRY` \| `D=25` |
| **`9qdd0o09`** | **`1.28`** | `1.08` | `10.68%` | `0.7536` | `INDUSTRY` \| `D=25` |

## `open_close_gap` Family (`(open - close) / close`) — **4 Passing (`SC 0.78–0.83` vs existing portfolio)**

| Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---:|---:|---:|---:|---|
| **`LLmmqEAe`** | **`1.72`** | `1.02` | `34.80%` | `0.8285` | `SUBINDUSTRY` \| `D=30` |
| **`d533glLY`** | **`1.71`** | `1.00` | `35.21%` | `0.8128` | `SUBINDUSTRY` \| `D=30` |
| **`58AA9EZ6`** | **`1.67`** | `1.00` | `35.65%` | `0.7851` | `SUBINDUSTRY` \| `D=30` |
| **`XgvvPY6m`** | **`1.64`** | `1.01` | `36.00%` | `0.8300` | `INDUSTRY` \| `D=25` |


## `af_cfps_yield` Family (`anl4_af_cfps_value / close`) — **30 Passing (High-IS `+10%` Breakouts up to `2.55 / 2.10`!)**

| Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---:|---:|---:|---:|---|
| **`kqWYvePL`** | **`2.55`** | **`2.1`** | `22.02%` | `0.8267` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **`ZYd1gkQd`** | **`2.41`** | **`1.99`** | `27.22%` | `0.8143` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **`qMYw5xzE`** | **`2.37`** | **`2.19`** | `19.50%` | `0.7823` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **`P0YAgO17`** | **`2.25`** | **`2.27`** | `11.73%` | `0.8005` | `SUBINDUSTRY` \| `D=25` \| `T=0.05` |
| **`kqWYJerz`** | **`2.13`** | **`2.08`** | `10.03%` | `0.7994` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **`P0YA27Jw`** | **`2.13`** | **`2.23`** | `13.53%` | `0.8017` | `INDUSTRY` \| `D=20` \| `T=0.05` |
| **`e7VWG7ag` (SUBMITTED `53rd`)** | **`2.07`** | **`1.91`** | `9.28%` | `0.7579` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **`LLm2zP21`** | **`2.03`** | **`2.09`** | `10.93%` | `0.7854` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **`XgvOJG8a`** | **`2.03`** | **`2.13`** | `11.10%` | `0.7845` | `INDUSTRY` \| `D=25` \| `T=0.05` |

## `af_eps_yield` Family (`anl4_af_eps_value / close`) — **19 Passing (Top Breakouts up to `1.99 / 1.62`)**

| Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---:|---:|---:|---:|---|
| **`kqWO6NRl`** | **`1.99`** | **`1.62`** | `19.48%` | `0.8841` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **`wp2Pk9wp`** | **`1.87`** | **`1.47`** | `15.70%` | `0.9055` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |


## `eps_median_yield` Family (`anl4_afv4_median_eps / close`) — **33 Passing (5-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`MPenVv5o`** | **`1.25`** | `1.16` | `8.91%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`kqWMz2Vl`** | **`1.45`** | `1.38` | `10.34%` | `Check UI` | `MARKET` \| `D=25` \| `T=0.06` |
| **Rung 3** | **`3qkO5eO6`** | **`1.64`** | `1.51` | `8.54%` | `Check UI` | `SECTOR` \| `D=35` \| `T=0.06` |
| **Rung 4** | **`P0YbgRjL`** | **`1.85`** | `1.69` | `11.19%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.05` |
| **Rung 5** | **`wp2A7noY`** | **`2.16`** | `1.63` | `27.71%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.06` |

Top Sharpe hits: `omJXbGX2` (`2.29/1.71`), `kqWMp1Vz` (`2.22/1.83`), `E58MPbwR` (`2.17/1.81`), `wp2A7noY` (`2.16/1.63`), `zq2EA39O` (`2.01/1.76`)


## `ni_median_yield` Family (`adj_net_income_median / cap`) — **31 Passing (5-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`QPNA56rQ`** | **`1.27`** | `1.11` | `9.77%` | `0.8477` | `MARKET` \| `D=30` \| `T=0.06` |
| **Rung 2** | **`akQ8XNgv`** | **`1.4`** | `1.04` | `8.82%` | `Check UI` | `INDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 3** | **`omJXzllk`** | **`1.55`** | `1.23` | `10.44%` | `0.7814` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 4** | **`ZYd9wdE1`** | **`1.72`** | `1.31` | `9.82%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 5** | **`1YlR5ZjX`** | **`1.92`** | `1.67` | `13.22%` | `0.7964` | `INDUSTRY` \| `D=20` \| `T=0.05` |

Top Sharpe hits: `6XoQ9XkE` (`2.05/1.42`), `pwMk8Gqq` (`2.04/1.59`), `zq2E9lJK` (`2.02/1.44`), `9qd3JMZd` (`1.96/1.47`), `1YlR5ZjX` (`1.92/1.67`)


## `af_div_yield` Family (`anl4_af_div_value / close`) — **21 Passing (3-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`P0YAVQXW`** | **`1.26`** | `1.0` | `8.20%` | `0.6194` | `SUBINDUSTRY` \| `D=40` \| `T=0.06` |
| **Rung 2** | **`rKNwpZpE`** | **`1.39`** | `1.08` | `7.38%` | `0.6547` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 3** | **`kqWMEjrg`** | **`1.6`** | `1.24` | `14.42%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

Top Sharpe hits: `58A1nd8N` (`1.69/1.11`), `2rXx8pNN` (`1.63/1.12`), `kqWMEjrg` (`1.6/1.24`), `RRlojQOj` (`1.52/1.19`), `1YlREEE6` (`1.45/1.15`)


## `sales_ev` Family (`actual_sales_value_quarterly / enterprise_value`) — **3 Passing (2-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`XgvAkjlx`** | **`1.39`** | `1.06` | `21.06%` | `0.7138` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`zq2n5JXV`** | **`1.56`** | `1.08` | `24.25%` | `0.6748` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

Top Sharpe hits: `mL0WqxMX` (`1.65/1.17`), `zq2n5JXV` (`1.56/1.08`), `XgvAkjlx` (`1.39/1.06`)


## `oi_ev` Family (`operating_income / enterprise_value`) — **11 Passing (3-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`A1rX6evW`** | **`1.38`** | `1.17` | `13.38%` | `Check UI` | `SECTOR` \| `D=30` \| `T=0.06` |
| **Rung 2** | **`1Yl31kZM`** | **`1.67`** | `1.29` | `16.12%` | `Check UI` | `INDUSTRY` \| `D=15` \| `T=0.04` |
| **Rung 3** | **`O0MdY0n1`** | **`1.84`** | `1.29` | `26.71%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.06` |

Top Sharpe hits: `N1JE90VX` (`1.87/1.28`), `KP5Aa3k1` (`1.86/1.24`), `O0MdY0n1` (`1.84/1.29`), `e7VMpKAE` (`1.78/1.22`), `qMY2ZPLE` (`1.78/1.28`)


## `ebitda_cap` Family (`ebitda / cap`) — **43 Passing (5-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`1Yl3xYrR`** | **`1.29`** | `1.05` | `9.18%` | `Check UI` | `INDUSTRY` \| `D=35` \| `T=0.06` |
| **Rung 2** | **`d53JY6VJ`** | **`1.43`** | `1.19` | `7.91%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 3** | **`A1rXE0wd`** | **`1.59`** | `1.28` | `9.55%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 4** | **`vRp77jVr`** | **`1.75`** | `1.5` | `11.92%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 5** | **`1Yl3A5Xm`** | **`2.04`** | `1.6` | `23.42%` | `Check UI` | `INDUSTRY` \| `D=25` \| `T=0.06` |

Top Sharpe hits: `xA27oKbb` (`2.15/1.52`), `omJjPo7v` (`2.12/1.58`), `XgvZN9m5` (`2.06/1.54`), `xA27p0vg` (`2.05/1.6`), `1Yl3A5Xm` (`2.04/1.6`)


## `div_median_yield` Family (`anl4_afv4_div_median / close`) — **14 Passing (1-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`ZYd8PJn0`** | **`1.34`** | `1.14` | `13.40%` | `Check UI` | `INDUSTRY` \| `D=20` \| `T=0.05` |

Top Sharpe hits: `wp2dzQx6` (`1.61/1.25`), `A1rpaV7g` (`1.61/1.19`), `LLmvbwGn` (`1.53/1.07`), `le5nZnOl` (`1.47/1.09`), `2rXgnw7N` (`1.47/1.32`)


## `ret_cap` Family (`retained_earnings / cap`) — **2 Passing (2-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`9qdNKRxV`** | **`1.48`** | `1.0` | `22.51%` | `0.7955` | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`blreM9xq`** | **`1.69`** | `1.08` | `26.55%` | `0.8195` | `SUBINDUSTRY` \| `D=30` \| `T=0.05` |

Top Sharpe hits: `blreM9xq` (`1.69/1.08`), `9qdNKRxV` (`1.48/1.0`)


## `eps_growth_gap` Family (`(anl4_afv4_eps_mean - anl4_af_eps_value) / close`) — **14 Passing (2-Rung Ladder)**

| Rung | Alpha ID | Sharpe | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|
| **Rung 1** | **`kqWzQ8KO`** | **`1.25`** | `1.06` | `9.58%` | `0.4698` | `MARKET` \| `D=30` \| `T=0.06` |
| **Rung 2** | **`le5o79Z2`** | **`1.39`** | `1.0` | `8.97%` | `0.4849` | `INDUSTRY` \| `D=35` \| `T=0.06` |

Top Sharpe hits: `npeL78Oq` (`1.76/1.09`), `le5o3Zxl` (`1.69/1.07`), `1YlrwEJJ` (`1.67/1.05`), `1YlrdOrm` (`1.64/1.06`), `78vej1J8` (`1.59/1.05`)
