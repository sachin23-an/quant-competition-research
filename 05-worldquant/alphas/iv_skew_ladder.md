# `30d IV Skew` — +10% Sharpe Submission Ladder (`58A8JPe6` Peak: `2.84 / 3.60`)

Saved separately from `alpha_catalog.md` to execute a multi-day **`+10%` Sharpe Ladder** on **WorldQuant BRAIN** (`1 alpha / EST day`, resetting daily at `10:30 AM IST`).  
Submit strictly in **ascending Sharpe order** (Day 1 → Day 5) so each step clears `Self-Correlation` via **either `<= 0.70` OR `New Sharpe >= 1.10 × Previous Sharpe`**.

---

## Optimal 5-Day Low-SC Submission Ladder

| Day | Alpha ID | Sharpe | Min Needed (`1.10× prev`) | Fitness | Turnover | Returns | Margin | Existing SC | Settings |
|---|---|---|---|---|---|---|---|---|---|
| **Day 1** | **`6XoXdOaK` → `58Ao6aqJ` (SUBMITTED)** | **`1.70`** | `1.25` | `1.35` | `20.12%` | `12.61%` | `12.54 bps` | `0.4969` | `MARKET` \| `Decay 15` \| `Trunc 0.06` |
| **Day 2** | **`Wjoj78aQ` → `npew8N8d` (SUBMITTED)** *(replaced `9qdqVlWe`, `SubU 0.51 < 0.84`)* | **`2.03`** | `1.87` (`1.10×1.70`) | **`1.99`** | `16.73%` | `16.03%` | `19.15 bps` | `0.9604` (`+10%` PASS) | `MARKET` \| `Decay 20` \| `Trunc 0.05` |
| **Day 3** | **`le5egJoA` → `1YlnXWkm` (SUBMITTED)** *(replaced `58A8jmno`, `2.24 >= 2.233`)* | **`2.24`** | `2.233` (`1.10×2.03`) | **`2.61`** | `2.90%` | `16.91%` | `116.55 bps` | **`0.4079`** | `INDUSTRY` \| `Decay 25` \| `Trunc 0.07` |
| **Day 4** | **`88E8vn3a` → `O0M9qegp` (SUBMITTED)** | **`2.47`** | `2.464` (`1.10×2.24`) | **`2.52`** | `15.64%` | `16.30%` | `20.85 bps` | `0.7734` (`+10%` PASS) | `INDUSTRY` \| `Decay 25` \| `Trunc 0.07` |
| **Day 5** | **`58A8JPe6`** (SUBMITTED `33rd`, `12/20`) | **`2.84`** | `2.717` (`1.10×2.47`) | **`3.60`** | `4.20%` | `20.11%` | `95.70 bps` | `0.2968` | `INDUSTRY` \| `Decay 20` \| `Trunc 0.07` |

*(Backup Rung 2 if needed: `Wjoj78aQ` `S=2.03, F=1.99, SC=0.5352` → then Day 3 `88E8NJjv` / `le5egJoA` `2.24` → Day 4 `88E8vn3a` `2.47` → Day 5 `58A8JPe6` `2.84`.)*

---

## Copy-Paste Expressions & Settings (Common: `USA` | `TOP3000` | `Delay 1` | `Pasteurization On` | `Unit Verify` | `NaN Off`)

### Day 1: `6XoXdOaK` (`S=1.70` | `F=1.35` | `SC=0.4969`)
* **Settings:** `Market` | `Decay 15` | `Truncation 0.06`
```text
iv_skew = ts_delay(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 3);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(iv_skew, cap_group);
scale(winsorize(sig, std=2.5))
```

### Day 2: `9qdqVlWe` (`S=1.94` | `F=1.23`)
* **Settings:** `Subindustry` | `Decay 20` | `Truncation 0.06`
```text
iv_skew = rank(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15));
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(iv_skew, cap_group);
scale(winsorize(sig, std=2.5))
```

### Day 3: `58A8jmno` (`S=2.15` | `F=1.94` | `SC=0.5112`)
* **Settings:** `Subindustry` | `Decay 25` | `Truncation 0.07`
```text
iv_skew = ts_delay(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 4);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(iv_skew, cap_group);
scale(winsorize(sig, std=2.5))
```

### Day 4: `P0Y05Gmq` (`S=2.40` | `F=2.78` | `SC=0.4274`)
* **Settings:** `Industry` | `Decay 20` | `Truncation 0.07`
```text
iv_skew = ts_mean(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 40);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(iv_skew, cap_group);
scale(winsorize(sig, std=2.5))
```

### Day 5: `58A8JPe6` (`S=2.84` | `F=3.60` | `SC=0.2968`)
* **Settings:** `Industry` | `Decay 20` | `Truncation 0.07`
```text
iv_skew = ts_mean(ts_backfill(implied_volatility_call_30 - implied_volatility_put_30, 15), 80);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(iv_skew, cap_group);
scale(winsorize(sig, std=2.5))
```

---

## Extra Passing Reserves (Use if Any `ts_mean` Checks `< 0.70` SC Against `ts_delay`!)
Because slow `ts_mean(120..240)` behaves differently from `ts_delay(3..7)`, test `Check Submission` on these after finishing the ladder — any with `SC <= 0.70` are extra bonus submissions!
- **`88E8NJjv`** (`ts_mean(..., 120)`, `INDUSTRY`, `D=20`, `T=0.07`): `Sharpe 2.77` | `Fit 3.54` | `SC 0.2754`
- **`A1r1LYJl`** (`ts_mean(..., 120)`, `SUBINDUSTRY`, `D=25`, `T=0.07`): `Sharpe 2.73` | `Fit 3.28` | `SC 0.2619`
- **`d535jvEY`** (raw `iv_skew`, `INDUSTRY`, `D=45`, `T=0.09`): `Sharpe 2.56` | `Fit 3.15` | `SC 0.5527`
- **`WjojlZkO`** (`ts_mean(..., 180)`, `INDUSTRY`, `D=25`, `T=0.07`): `Sharpe 2.52` | `Fit 3.11` | `SC 0.2543`
- **`le5egJoA`** (`ts_mean(..., 240)`, `INDUSTRY`, `D=25`, `T=0.07`): `Sharpe 2.24` | `Fit 2.61` | `SC 0.2418`
- **`QPNPYYgr`** (`ts_delay(..., 14)`, `INDUSTRY`, `D=30`, `T=0.06`): `Sharpe 2.14` | `Fit 2.18` | `SC 0.4877`
- **`O0M0AeYb`** (`ts_delay(..., 10)`, `MARKET`, `D=25`, `T=0.05`): `Sharpe 1.74` | `Fit 1.66` | `SC 0.4916`
