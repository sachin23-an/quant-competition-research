# AlphaNova Submission Results Log

**Purpose:** Record every submission's results so any agent can see history and iterate.

**Format:** Append a new row after each submission. Include live results from the AlphaNova dashboard.

| # | Submission File | Date Submitted | Live Sharpe | Live Rank | City Novelty | Global Novelty | Submissions Used | Notes |
|---|----------------|----------------|-------------|-----------|--------------|----------------|------------------|-------|
| 1 | submission.py (v45, `signal_cad1580ba3632c2b`) | 2026-12-08 | -0.0042 | #352 / 673 | 11.64 | 32.18 | 1 / 20 | `OK`, IC 0.0162, IC Disp -0.0932, Conc 0.2068 |
| 2 | submission_final.py (`signal_fec87a9784e159ab`) | 2026-12-13 | -0.0023 (`-0.00234019`) | #325 / 673 | 22.15 | 24.39 | 2 / 20 | `OK` (passed gate), IC 0.0304, IC Std 0.2492, IC Disp -0.0275, Conc 0.1520, Comp Loss -0.1695 |
| 3 | submission_final_v5.py (LightGBM target-prediction) | 2026-12-14 | -0.0055 (-0.00547361) | #405 / 725 | 28.92 | 37.11 | 3 / 20 | OK (passed gate), IC 0.0266, IC Std 0.2479, IC Disp -0.0053, Conc 0.1213, Comp Loss -0.1929 |
| 4 | exp1_rank_f1_only.py | TBD | TBD | TBD | TBD | TBD | 4 / 20 | Hypothesis: Feature.1 rank alone has predictive signal |
| 5 | exp2_rank_all6.py | TBD | TBD | TBD | TBD | TBD | 5 / 20 | Hypothesis: All 6 feature ranks equal-weighted diversifies signal |
| 6 | exp3_spreads_only.py | TBD | TBD | TBD | TBD | TBD | 6 / 20 | Hypothesis: Pairwise relative-value spreads generalize better |
| 7 | exp4_ridge_f1.py | TBD | TBD | TBD | TBD | TBD | 7 / 20 | Hypothesis: Ridge on Feature.1 rank -> target captures lead-lag edge |
| 8 | exp5_ridge_all6.py | TBD | TBD | TBD | TBD | TBD | 8 / 20 | Hypothesis: Ridge on all 6 ranks -> target captures more signal |
| 9 | exp6_ridge_spreads.py | TBD | TBD | TBD | TBD | TBD | 9 / 20 | Hypothesis: Ridge on ranks + spreads -> target finds more structure |
| 10 | exp7_lgb_all_features.py | TBD | TBD | TBD | TBD | TBD | 10 / 20 | Hypothesis: LightGBM captures nonlinear target relationships |

### Top 3 Leaderboard Reference (`2026-12-13 17:32 UTC`, 673 ranked)
| Rank | Scientist | Sharpe | IC | IC Dispersion | Concentration | City Novelty | Global Novelty |
|---:|---|---:|---:|---:|---:|---:|---:|
| #1 | `cookedjay` | 0.0310 | 0.0493 | +0.0088 | 0.1425 | 15.43 | 34.93 |
| #2 | `selfstyledammunition` | 0.0267 | 0.0618 | +0.0628 | 0.1694 | 39.12 | 66.88 |
| #3 | `kbudhapu` | 0.0244 | 0.0506 | +0.0900 | 0.1407 | 15.37 | 23.46 |

---

## How to Use This File

After you upload a submission and get results from AlphaNova:

1. Add a new row to the table above
2. Update "Submissions Used" count
3. Note any feedback from the platform (overfitting gate pass/fail, novelty, etc.)
4. Tell the next agent session to read this file before making changes

---

## Local Validation Reference

| File | Local Sharpe (latest period) | Full Walk-Forward | Status |
|------|------------------------------|-------------------|--------|
| submission_final.py | +0.0383 | +0.0158 (30/31 periods +) | Already uploaded |
| submission_final_v4.py | Not tested locally | +0.0166 (31/31 periods +) | Best local — ready to upload |
