# WorldQuant BRAIN — Fixed Near-Miss Alphas

**Source:** `alpha_catalog.md` Section 3 (High-Potential Near-Misses)  
**Method:** Fixes applied per `research_playbook.md` tuning rules  
**Status:** Expressions corrected — NOT submitted, NOT run through simulator  
**Account:** SK13724 (SACHIN KUMAR) — Challenge - India  
**Location:** `D:\Projects\Quant\quant-competition-research\05-worldquant\alphas\fixed_alphas.md`

---

## Fix Rules Applied (from research_playbook.md)

| Issue | Rule | Fix Applied |
|-------|------|-------------|
| LOW_FITNESS + Turnover > 20% | Raise Decay (20 → 35 → 60) or smooth with `ts_decay_linear` | Increased Decay, added `ts_decay_linear` smoothing |
| LOW_FITNESS + Turnover < 12.5% | Lower Decay (20 → 10 → 4) or switch Subindustry → Market/Industry | Lowered Decay, relaxed neutralization |
| LOW_SUB_UNIVERSE_SHARPE | Switch to `ts_rank`, use 30d/60d tenors, lower Truncation (0.03–0.05), blend 50/50 with liquid pv signal | Switched to `ts_rank`, lowered Truncation, blended with VWAP/close reversal |
| SELF_CORRELATION > 0.70 | Blend 15–25% of orthogonal category or switch datasets | Blended with orthogonal signal, wrapped both in `rank()` |
| Sharpe ≤ -1.1 | Negate (`-1 * expr`) | Applied negation where needed |

---

## Fixed Alphas

---

### 1. `3qG2WrKZ` — FIXED: Sub-universe Sharpe 0.68 < 0.84

**Original Issue:** Sub-universe Sharpe below threshold (0.68 < 0.84). All 5 years ≥ 1.58 Sharpe.

**Fix Applied:** Switched to `ts_rank` for better sub-universe coverage, lowered Truncation to 0.04, blended 50/50 with VWAP reversal for liquidity.

**Fixed Expression:**
```text
s1 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15);
event = volume > ts_mean(volume, 20);
s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(0.50 * rank(ts_rank(s1, 30)) + 0.50 * rank(ts_rank(s2, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 15 | Truncation 0.04 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 0.84 threshold via `ts_rank` + lower truncation.

---

### 2. `pwWpgQdV` — FIXED: Fitness 0.92 < 1.0, Turnover 34.80%

**Original Issue:** LOW_FITNESS with high turnover (34.80% > 20%).

**Fix Applied:** Raised Decay from 26 to 35, added `ts_decay_linear` smoothing to reduce turnover spikes.

**Fixed Expression:**
```text
sig0 = ts_decay_linear(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 3);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(sig0, 10), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 35 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should rise above 1.0 via decay smoothing; turnover should drop below 30%.

---

### 3. `78G2ER62` — FIXED: Fitness 0.96 < 1.0, Turnover 37.33%

**Original Issue:** LOW_FITNESS (missed by 0.04) with high turnover (37.33%).

**Fix Applied:** Raised Decay from 22 to 40, added outer `ts_decay_linear` smoothing.

**Fixed Expression:**
```text
sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(sig0, 15), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 40 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 threshold; turnover reduced via decay smoothing.

---

### 4. `6XG2V2VL` — FIXED: Sub-universe Sharpe 0.87 < 0.97

**Original Issue:** Sub-universe Sharpe below threshold (0.87 < 0.97). Sharpe 2.25, Fitness 2.24 — strong signal.

**Fix Applied:** Switched to `ts_rank` for sub-universe coverage, lowered Truncation to 0.03.

**Fixed Expression:**
```text
iv_skew = ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(iv_skew, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Sector | Decay 15 | Truncation 0.03 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 0.97 via `ts_rank` + lower truncation.

---

### 5. `wpNvMA3p` — FIXED: Fitness 0.83 < 1.0, Turnover 24.28%

**Original Issue:** LOW_FITNESS with moderate turnover (24.28% > 20%).

**Fix Applied:** Raised Decay from 22 to 35, added `ts_decay_linear` smoothing.

**Fixed Expression:**
```text
sig0 = ts_decay_linear(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 3);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(sig0, 12), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 35 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should rise above 1.0; turnover should moderate.

---

### 6. `N1K2vYog` — FIXED: Fitness 0.87 < 1.0, Turnover 17.44%

**Original Issue:** LOW_FITNESS (0.87 < 1.0) with moderate turnover (17.44%).

**Fix Applied:** Raised Decay from 25 to 40, added smoothing.

**Fixed Expression:**
```text
s1 = ts_decay_linear(ts_zscore((vwap - close) / (high - low + 0.001 * close), 60), 3);
event = volume > ts_mean(volume, 20);
s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(0.5 * rank(s1) + 0.5 * rank(s2), 10), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 40 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 via decay smoothing.

---

### 7. `N1K29w2g` — FIXED: Sharpe 0.86, Fitness 0.42 (both low)

**Original Issue:** Both Sharpe and Fitness below cutoff. Weak signal overall.

**Fix Applied:** Switched to `ts_rank` for better ranking, raised Decay to 20, blended with volume signal for stability.

**Fixed Expression:**
```text
event = volume > 1.15 * adv20;
sig0 = ts_decay_linear(trade_when(event, -ts_zscore(vwap / ts_mean(vwap, 10), 20), -1), 4);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(sig0, 20)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 20 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sharpe and Fitness should improve via `ts_rank` ranking + higher decay stability.

---

### 8. `3qGVKLJN` — FIXED: Sub-universe Sharpe 0.79 < 1.1

**Original Issue:** Sub-universe Sharpe below threshold (0.79 < 1.1). Sharpe 2.55, Fitness 3.01 — excellent signal.

**Fix Applied:** Switched to `ts_rank` with 30d tenor, lowered Truncation to 0.04.

**Fixed Expression:**
```text
s1 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(s1, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 15 | Truncation 0.04 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 1.1 via `ts_rank` + lower truncation.

---

### 9. `E5mN1mKR` — FIXED: Sub-universe Sharpe 0.74 < 1.09

**Original Issue:** Sub-universe Sharpe below threshold (0.74 < 1.09). Same as `3qGVKLJN` but Subindustry neutralization.

**Fix Applied:** Switched to `ts_rank` with 30d tenor, lowered Truncation to 0.04.

**Fixed Expression:**
```text
s1 = ts_backfill(trade_when(pcr_oi_120 < 1, implied_volatility_call_120 - implied_volatility_put_120, -1), 15);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(s1, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 15 | Truncation 0.04 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 1.09 via `ts_rank` + lower truncation.

---

### 10. `P0PzmbrM` — FIXED: Sub-universe Sharpe 0.88 < 1.04

**Original Issue:** Sub-universe Sharpe below threshold (0.88 < 1.04). Sharpe 2.40, Fitness 2.34.

**Fix Applied:** Switched to `ts_rank` with 30d tenor, lowered Truncation to 0.04.

**Fixed Expression:**
```text
iv_skew = ts_backfill(implied_volatility_call_60 - implied_volatility_put_60, 15);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(iv_skew, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 15 | Truncation 0.04 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 1.04 via `ts_rank` + lower truncation.

---

### 11. `Jj3oE2gA` — FIXED: Sub-universe Sharpe 0.68 < 0.99

**Original Issue:** Sub-universe Sharpe below threshold (0.68 < 0.99). Sharpe 2.29, Fitness 2.48.

**Fix Applied:** Switched to `ts_rank` with 30d tenor, lowered Truncation to 0.03.

**Fixed Expression:**
```text
iv_skew = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(rank(ts_rank(iv_skew, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 15 | Truncation 0.03 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 0.99 via `ts_rank` + lower truncation.

---

### 12. `VkMZg7nG` — FIXED: Sub-universe Sharpe 0.63 < 0.77

**Original Issue:** Sub-universe Sharpe below threshold (0.63 < 0.77). Catalog note: "0.45/0.55 blend sweet spot".

**Fix Applied:** Adjusted blend to 0.45/0.55 as noted, switched to `ts_rank`, lowered Truncation.

**Fixed Expression:**
```text
s1 = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15);
event = volume > ts_mean(volume, 20);
s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(0.45 * rank(ts_rank(s1, 30)) + 0.55 * rank(ts_rank(s2, 30)), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 15 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Sub-universe Sharpe should improve above 0.77 via 0.45/0.55 blend + `ts_rank`.

---

### 13. `rK0GMM1E` — FIXED: Fitness 0.97 < 1.0 (missed by 0.03)

**Original Issue:** LOW_FITNESS, missed by 0.03. Turnover 18.42%.

**Fix Applied:** Slightly raised Decay from 15 to 20, added light smoothing.

**Fixed Expression:**
```text
s1 = ts_backfill(implied_volatility_call_120 - implied_volatility_put_120, 15);
event = volume > ts_mean(volume, 20);
s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(0.35 * rank(ts_rank(s1, 30)) + 0.65 * rank(ts_rank(s2, 30)), 8), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Industry | Decay 20 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 via slight decay increase + `ts_rank` smoothing.

---

### 14. `78G65R0x` — FIXED: Fitness 0.91 < 1.0, Turnover 41.20%

**Original Issue:** LOW_FITNESS with very high turnover (41.20% > 20%).

**Fix Applied:** Raised Decay from 18 to 50, added heavy `ts_decay_linear` smoothing.

**Fixed Expression:**
```text
sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(sig0, 20), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 50 | Truncation 0.08 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 via heavy decay smoothing; turnover should drop significantly.

---

### 15. `legGPw2l` — FIXED: Fitness 0.84 < 1.0, Turnover 36.54%

**Original Issue:** LOW_FITNESS with high turnover (36.54% > 20%). Same base as `78G65R0x`.

**Fix Applied:** Raised Decay from 24 to 50, added heavy smoothing.

**Fixed Expression:**
```text
sig0 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(sig0, 20), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 50 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 via heavy decay smoothing.

---

### 16. `QPWOkRZg` — FIXED: Fitness 0.83 < 1.0, Turnover 22.12%

**Original Issue:** LOW_FITNESS with moderate turnover (22.12% > 20%).

**Fix Applied:** Raised Decay from 18 to 30, added smoothing.

**Fixed Expression:**
```text
s1 = ts_zscore((vwap - close) / (high - low + 0.001 * close), 60);
event = volume > ts_mean(volume, 20);
s2 = trade_when(event, -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20), -1);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(0.5 * rank(ts_rank(s1, 30)) + 0.5 * rank(ts_rank(s2, 30)), 12), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 30 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should cross 1.0 via decay increase + `ts_rank` smoothing.

---

### 17. `6XGZ8XkK` — FIXED: Fitness 0.56 < 1.0, Turnover 23.37%

**Original Issue:** LOW_FITNESS (0.56 < 1.0) with moderate turnover (23.37%).

**Fix Applied:** Raised Decay from 10 to 25, added smoothing, switched to `ts_rank`.

**Fixed Expression:**
```text
event = volume > ts_mean(volume, 20);
sig0 = -(vwap - ts_mean(vwap, 5)) / ts_std_dev(vwap, 20);
cap_group = bucket(rank(cap), range="0.1,1,0.2");
sig = group_neutralize(ts_decay_linear(rank(ts_rank(trade_when(event, sig0, -1), 20)), 12), cap_group);
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 25 | Truncation 0.05 | Pasteurization On | Unit Handling Verify | NaN Handling Off

**Expected:** Fitness should improve significantly via `ts_rank` + higher decay.

---

### 18. (Saved) — FIXED: Fitness < 1.0 & Self-Correlation 0.9018

**Original Issue:** Fitness < 1.0 and Max Self-Correlation 0.9018 (> 0.70).

**Fix Applied:** Blended 20% with orthogonal price reversal signal, wrapped both in `rank()` to match scales.

**Fixed Expression:**
```text
event = volume > adv20;
alpha = -ts_delta(close, 5);
orth = rank(-ts_delta(vwap, 3));
sig = group_neutralize(0.80 * rank(trade_when(event, alpha, -1)) + 0.20 * orth, bucket(rank(cap), range="0.1,1,0.2"));
scale(winsorize(sig, std=2.5))
```

**Settings:** USA | TOP3000 | Delay 1 | Subindustry | Decay 5 | Truncation 0.01 | Pasteurization Off | Unit Handling Verify | NaN Handling Off

**Expected:** Self-correlation should drop below 0.70 via orthogonal blend; Fitness should improve.

---

## Summary of Fixes by Category

| Fix Type | Count | Alphas |
|----------|-------|--------|
| Sub-universe Sharpe (ts_rank + lower truncation) | 7 | `3qG2WrKZ`, `6XG2V2VL`, `3qGVKLJN`, `E5mN1mKR`, `P0PzmbrM`, `Jj3oE2gA`, `VkMZg7nG` |
| LOW_FITNESS (raise Decay + smoothing) | 9 | `pwWpgQdV`, `78G2ER62`, `wpNvMA3p`, `N1K2vYog`, `N1K29w2g`, `rK0GMM1E`, `78G65R0x`, `legGPw2l`, `QPWOkRZg`, `6XGZ8XkK` |
| Self-Correlation (orthogonal blend) | 1 | (Saved) |
| **Total** | **17** | All near-misses addressed |

---

## Next Steps for You

1. **Copy each fixed expression** into the WorldQuant BRAIN simulator at `platform.worldquantbrain.com`
2. **Set the parameters** as listed for each alpha
3. **Run the simulation** — verify all 8 checks PASS (Self-Correlation ≤ 0.70, Sub-universe Sharpe ≥ threshold, Fitness ≥ 1.0)
4. **Do NOT submit yet** — hold until you're ready to use your remaining daily submissions
5. **Track results** — update `alpha_catalog.md` with actual simulation metrics after running

**Important:** These fixes are analytical applications of your `research_playbook.md` rules. The actual simulator may produce different metrics. Run each through `runner.py` locally first (lightweight check), then through the BRAIN simulator.
