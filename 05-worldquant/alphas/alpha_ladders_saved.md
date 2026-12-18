# Verified `+10%` Sharpe Ladders (`E5NpGGYP` & `mLdmelN5`)

Saved from the 50-possibility-per-alpha PnC run on **2026-12-15** (`8/8 PASS` verified). Submit each ladder strictly in **ascending Sharpe order** (`1 alpha / EST day`).

---

## 1. `E5NpGGYP` Ladder (`30d Call IV + 3d Price Reversal`) — **3 Clean Rungs (`SC <= 0.58`)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`P0Y0b5nJ`** | **`1.44`** | `1.25` | `1.03` | `15.52%` | `0.4642` | `SUBINDUSTRY` \| `D=35` \| `T=0.06` |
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
| **Rung 2** | **`3qkrdzqO`** | **`1.80`** | `1.738` (`1.10×1.58`) | `1.10` | `25.79%` | `0.6186` | `INDUSTRY` \| `D=45` \| `T=0.04` |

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
| **Rung 3** | **`JjWE3ZXE`** | **`1.84`** | `1.540` | **`1.46`** | `16.64%` | `0.6926` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |
| **Rung 4** | **`kqWr83O6`** | **`2.05`** | `2.024` | **`1.51`** | `23.53%` | `0.7028` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

* **Rung 1 (`rKNgRgX3`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(ebitda / enterprise_value, 15), 3), 60)) + rank(ts_zscore(-ts_delta(close, 5), 10)), industry), std=2.5))`
* **Rung 2 (`omJ5PKr2`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), market) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), market), std=2.5))`
* **Rung 3 (`JjWE3ZXE`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`
* **Rung 4 (`kqWr83O6`):** `scale(winsorize(group_neutralize(0.2 * group_rank(ts_zscore(ts_backfill(ebitda / enterprise_value, 15), 60), subindustry) + 0.8 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 8. `nws12_ah` Family (`ts_mean(ts_decay_linear(vec_avg(nws12_afterhsz_sl), 15), W)` + 3d Rev) — **3-Rung Ultra-Low-SC Ladder (Rung 1 Submitted)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`vRp3ZpXA` → `blr7Q2Lq` (SUBMITTED)** | **`1.58`** | `1.25` | `1.13` | `9.23%` | `0.6725` | `MARKET` \| `D=25` \| `T=0.06` (`ts_mean 120`) |
| **Rung 2** | **`6XovKdQP`** | **`1.77`** | `1.738` (`1.10×1.58`) | `1.07` | `7.93%` | **`0.4551`** | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`ts_mean 80`) |
| **Rung 3** | **`Vkmg06AM`** | **`1.97`** | `1.947` (`1.10×1.77`) | **`1.15`** | `18.28%` | **`0.4741`** | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`ts_mean 20`) |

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
| **Rung 1** | **`9qdAqpoK`** | **`1.57`** | `1.25` | `1.02` | `21.34%` | **`0.4912`** | `INDUSTRY` \| `D=25` \| `T=0.06` |
| **Rung 2** | **`ZYdWROrQ`** | **`1.92`** | `1.727` (`1.10×1.57`) | **`1.24`** | `25.87%` | `0.6485` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` |

*(Alternatives: `1Ylnk1x6` `S=1.62, F=1.06, SC=0.5208`, `0mNQV0wK` `S=1.63, F=1.04, SC=0.5307`, `O0M51J2J` `S=1.81, F=1.20, SC=0.7012`.)*
* **Rung 1 (`9qdAqpoK`):** `scale(winsorize(group_neutralize(signed_power(ts_zscore(ts_backfill(implied_volatility_call_30 - implied_volatility_call_120, 15), 20), 0.5) + signed_power(ts_zscore(-ts_delta(close, 3), 10), 0.5), industry), std=2.5))`
* **Rung 2 (`ZYdWROrQ`):** `scale(winsorize(group_neutralize(0.3 * group_rank(ts_zscore(ts_backfill(implied_volatility_call_30 - implied_volatility_call_120, 15), 20), subindustry) + 0.7 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

---

## 11. `cfps_yield` Family (`actual_cashflow_per_share_value_quarterly / close` + 3d Rev) — **18 Passing (`4`-Rung Ladder!)**

| Rung | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | SC | Settings |
|---|---|---|---|---|---|---|---|
| **Rung 1** | **`9qdAJadV`** | **`1.32`** | `1.25` | `1.02` | `9.68%` | `0.6500` | `SECTOR` \| `D=35` \| `T=0.06` (`delay=4`) |
| **Rung 2** | **`58AqakjN`** | **`1.46`** | `1.452` (`1.10×1.32`) | `1.12` | `12.01%` | `0.6643` | `INDUSTRY` \| `D=25` \| `T=0.05` (`delay=1`) |
| **Rung 3** | **`RRlkNbe1`** | **`1.66`** | `1.606` (`1.10×1.46`) | **`1.25`** | `9.78%` | `0.6212` | `SUBINDUSTRY` \| `D=40` \| `T=0.06` (`delay=7`) |
| **Rung 4** | **`blrWdl96`** | **`1.86`** | `1.826` (`1.10×1.66`) | **`1.21`** | `22.30%` | `Check UI` | `SUBINDUSTRY` \| `D=30` \| `T=0.06` (`w20_80`) |

*(Ultra-low-SC Market/Subindustry options: **`xA2mep7b`** `1.40/1.26, SC=0.5436`, **`pwM18Xro`** `1.47/1.36, SC=0.5847`, **`1YlnowKK`** `1.55/1.51, SC=0.5965`! Alternative 3-rung path: `xA2mep7b` `1.40` → `RRlkNbe1` `1.66` → `blrWdl96` `1.86`.)*
* **Rung 1 (`9qdAJadV`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 4), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), sector), std=2.5))`
* **Rung 2 (`58AqakjN`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 1), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), industry), std=2.5))`
* **Rung 3 (`RRlkNbe1`):** `scale(winsorize(group_neutralize(rank(ts_zscore(ts_delay(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 7), 60)) + rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`
* **Rung 4 (`blrWdl96`):** `scale(winsorize(group_neutralize(0.2 * group_rank(ts_zscore(ts_backfill(actual_cashflow_per_share_value_quarterly / close, 15), 60), subindustry) + 0.8 * rank(ts_zscore(-ts_delta(close, 3), 10)), subindustry), std=2.5))`

*(Note: `eps_yield` hit `GrK38zOP` `S=1.84, F=1.22, SC=0.7492` [`0.2/0.8`, `SUBINDUSTRY D=30`], and `vrp_30_60` timed out on all 50 sims because dividing call IV by `parkinson_volatility_60 + 0.01` hung/timed out in BRAIN.)*
