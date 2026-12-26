# CrunchDAO — DataCrunch #2 Competition Analysis

**Source:** Local project files + public hub pages (browsed 2026-12-14)
**Project Location:** `D:\Projects\Quant\quant-competition-research\04-crunchdao\`
**Your Account:** `sachin23an` (userId: 15021)

---

## 1. Competition Overview

| Element | Detail |
|---------|--------|
| **Platform** | CrunchDAO (`https://crunchdao.com/`) |
| **Competition** | DataCrunch #2 (`datacrunch-2`) |
| **Hub URL** | https://hub.crunchdao.com/competitions/datacrunch-2 |
| **Your Model Page** | https://hub.crunchdao.com/competitions/datacrunch-2/models/15021/sachin23an |
| **Prize Pool** | 1,000 $USDC / week (solo only, up to 4 models allowed) |
| **Universe** | ~3,000 most liquid US equities (Russell 3000) |
| **Evaluation** | Cross-sectional Pearson correlation per `moon` (Numerai era-correlation paradigm) |

---

## 2. Dataset Structure

| Element | Detail |
|---------|--------|
| **Training moons** | 772 historical training moons |
| **Test moons (local)** | 9 moons (773–781) |
| **Assets per moon** | ~2,100 |
| **Features** | 1,150 continuous signals (`Feature_1` … `Feature_1150`) |
| **Target** | Continuous forward relative equity return |
| **Full dataset** | `X.reduced.parquet`: 1,637,276 rows × 1,152 cols across 781 moons |
| **Data files** | `X.reduced.parquet` (684.5 MB), `y.reduced.parquet` (7.5 MB), `moons_split.json` (10.8 KB) |

---

## 3. Your Current Submission (Submission #2)

**Model Name:** `sachin23an`  
**Submission Description:** `'500-moon 2-seed LightGBM + Ridge5000 rank-blend ensemble'`  
**File Size:** 3.63 KB  
**Status:** Submitted to cloud, runs completed

### Architecture (`main.py`)

**Training (`train()`):**
- Uses up to the most recent **500 moons** in `float32`
- Target: per-moon z-scored `target`
- **Model 1:** `Ridge(alpha=5000.0, fit_intercept=False)` — heavy L2 linear backbone
- **Model 2:** 2-seed `LGBMRegressor` ensemble:
  - Seeds: 42, 123
  - `n_estimators=500`, `learning_rate=0.025`, `num_leaves=15`, `max_depth=4`
  - `max_bin=63`, `min_child_samples=500`, `subsample=0.8`, `colsample_bytree=0.1`
  - `reg_alpha=1.0`, `reg_lambda=5.0`
- Saves to `resources/model.joblib`

**Inference (`infer()`):**
- Loads serialized model, predicts on test features
- Per-moon percentile rank blend: `0.75 * rank(lgb) + 0.25 * rank(ridge)`
- Final per-moon `rank(pct=True)` with `fillna(0.5)`

---

## 4. Local Validation Results

### From AGENT_CONTEXT.md (95-moon OOS benchmark)

| Variant | Mean Spearman IC | Std | Sharpe (IC/Std) | HitRate (IC>0) | Notes |
|---------|-----------------|-----|-----------------|----------------|-------|
| **main.py (Current Subm #2)** | **+0.01805** | 0.02428 | **+0.744** | **78.9%** | Direct z-scored target, 0.75*LGBM + 0.25*Ridge(5000) |
| V3 (neut=True) | +0.01702 | 0.02397 | +0.710 | 73.7% | 3-block OOS Ridge residuals + LGBM + LGBM-ET |
| V3 (neut=False) | +0.01652 | 0.02415 | +0.684 | 74.7% | Same without neutralization |
| V4 (neut=False) | +0.01619 | 0.02534 | +0.639 | 77.9% | Ridge(3000) + 2x LGBM + LGBM-ET |
| V4 (neut=True) | +0.01548 | 0.02577 | +0.601 | 75.8% | Same with 0.5x top-20 OLS neut |

### From README.md (crunch test on moons 773–781)

| Metric | Score |
|--------|-------|
| **Mean Pearson Correlation** | **+0.01927** |
| **Correlation Std Dev** | 0.01923 |
| **Correlation Sharpe (IR)** | **1.0019** |
| **Positive Moon Ratio** | **77.8%** (7/9 positive moons) |
| **Max Single-Moon Correlation** | +0.04532 |
| **Determinism Check** | PASSED |

---

## 5. Cloud Run History (checked 2026-12-23)

| Run ID | Subm # | Status | Duration | Created At | Prediction Score | Selection |
|--------|--------|--------|----------|------------|------------------|-----------|
| 151198 | 2 | completed successfully | 0:00:39 | 2026-12-20 23:40:27 | (none) | selectable |
| 147678 | 2 | completed successfully | 0:00:36 | 2026-12-14 05:48:17 | (none) | selected (from prev. round) |
| 144815 | 2 | completed successfully | 0:22:01 | 2026-12-06 22:35:36 | (none) — scoring | selectable |
| 143008 | 2 | completed successfully | 0:02:55 | 2026-12-06 08:19:35 | **+0.02462** (id: 117980, successful) | **SELECTED FOR THIS ROUND** |
**Leaderboard Rank:** `unranked` (target: 'Prediction'). Public leaderboard shows **0 results** — no participants ranked yet.
**Local Validation (2026-12-23):** `main.py` (Submission #2) confirmed best model locally (+0.0174 IC, +0.660 Sharpe on 60-moon subset). All v3/v4 variants underperform locally. Did NOT push `main_improved.py`.

---

## 6. CLI & Quotas

**CLI:** `D:\Projects\Quant\quant-competition-research\.venv\Scripts\crunch.exe`

**Quotas (as of 2026-12-23):**
- Compute remaining: `15:00:00`
- Daily submissions: `10/10` remaining
- Code size limit: `5 GiB`
- Model size limit: `10 GiB`
- Predictions limit: `100 MiB`

**Operational Commands:**
```bash
# Test locally
crunch test

# Submit code and model artifact
crunch push -m "Description of changes"

# Check status
crunch status
crunch submission list
crunch quota

# Check leaderboard
crunch leaderboard

# View runs
crunch run list
```

---

## 7. Other Ongoing Events

- `synth` — active
- `structural-break-real-time` — active
- `broad-liver-1` — upcoming

---

## 8. Key Files

| File | Purpose |
|------|---------|
| `AGENT_CONTEXT.md` | Handover document with full project details |
| `main.py` | Active cloud submission (`train()` + `infer()`) |
| `quickstarter.ipynb` | Reference CrunchDAO quickstarter notebook |
| `requirements.txt` | Python dependencies |
| `README.md` | Folder documentation |
| `.crunchdao/project.json` | CLI project config (competitionName, projectName, userId) |
| `.crunchdao/token` | CLI auth token (128 chars) |
| `.crunchdao/upload-cache.json` | Upload cache with checksums and upload IDs |
| `resources/model.joblib` | Serialized model artifact (21.5 KB) |
| `prediction/prediction.parquet` | Local prediction output |
| `data/X.reduced.parquet` | Training features (684.5 MB) |
| `data/y.reduced.parquet` | Training targets (7.5 MB) |
| `data/moons_split.json` | Moon train/test split |

---

## 9. Strategic Assessment

### Strengths
- **Positive local validation:** Mean Pearson +0.01927, IR 1.0019, 77.8% positive moons
- **Cloud run success:** Submission #2 achieved +0.02462 on a live cloud run
- **Deterministic:** Determinism check passed
- **Efficient:** Train 1.8s, predict 0.0s (from AlphaNova context, but similar lightweight profile)

### Weaknesses / Gaps
- **Leaderboard unranked:** Despite successful cloud runs, not yet ranked on the public leaderboard
- **Submission #1 scored negative:** -0.00187 (early submission, before current architecture)
- **Only 2 submissions so far:** 10 daily submissions available, only 2 used
- **Model is relatively simple:** Ridge + 2-seed LightGBM; competitors may use more complex ensembles

### Opportunities
- **10 daily submissions remaining** — room to iterate and improve
- **15 hours compute remaining** — plenty for retraining experiments
- **V3/V4 variants** in AGENT_CONTEXT show alternative architectures with similar performance — could blend or tune further
- **Upcoming events** (`broad-liver-1`) — new opportunities

### Risks
- **Overfitting gate** — CrunchDAO may have similar overfitting detection to other platforms
- **Leaderboard gap** — local validation (+0.019) vs cloud (+0.02462) vs public rank (unranked) — need to understand why not ranked yet

---

## 10. Recommended Next Steps

1. **Check why leaderboard shows "unranked"** — run `crunch leaderboard` and `crunch submission list` to see submission status
2. **Use remaining 9 daily submissions** to iterate on model improvements
3. **Consider V3/V4 variants** from AGENT_CONTEXT.md — they show competitive Sharpe (0.60–0.71) with different architectures
4. **Monitor upcoming event `broad-liver-1`** — potential new competition opportunity
5. **Compare cloud run scores** — Submission #2 got +0.02462 on one run; try to reproduce and improve
