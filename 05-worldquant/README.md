# WorldQuant BRAIN Alpha Research Engine

Systematic quantitative alpha development, mathematical factor expression modeling, and simulation pipeline for **WorldQuant BRAIN / International Quant Championship (IQC)**.

Developed by **Sachin Kumar** ([GitHub: @sachin23-an](https://github.com/sachin23-an))  
*BS in Data Science, Indian Institute of Technology Madras ('27)*

---

## 1. Platform & Alpha Architecture Overview

- **Platform:** [WorldQuant BRAIN](https://platform.worldquantbrain.com/)
- **Universe:** Global liquid equity universes (US Large/Mid-Cap `TOP3000`, `TOP1000`, European, and Asian equity baskets).
- **Simulation Parameters:**
  - **Holding Period:** Multi-day to multi-week horizons (e.g. 1 to 20 days).
  - **Decay:** Causal linear and exponential weighting to minimize market impact.
  - **Neutralization:** Market, Sector, and Sub-Industry factor neutralizations.
  - **Truncation:** Position limits to suppress single-name idiosyncratic tail risk.

---

## 2. Institutional Research Guidelines

1. **Information Coefficient (IC):** Target out-of-sample Rank IC $> 0.03$ with consistent time-series hit rates.
2. **Sharpe Ratio:** Target annualized simulation Sharpe $> 1.50$ after slippage and transaction costs.
3. **Turnover Control:** Strictly constrain daily turnover ($< 30\%$) to preserve net alpha.
4. **Self-Correlation & Novelty:** Maintain pairwise correlation $< 0.70$ against existing submission library.

---

## 3. Directory Layout

- `alphas/`: Systematic alpha expressions, simulation settings, and diagnostics:
  - [`alpha_catalog.md`](./alphas/alpha_catalog.md): Full catalog of submitted (`10`), submission-ready (`6` at `8/8 PASS`), and near-miss Alphas.
  - [`research_playbook.md`](./alphas/research_playbook.md): Hypothesis-first quant research workflow, failure diagnostics, and Challenge-tier operator constraints.
- `notebooks/`: Exploratory data analysis, factor orthogonality, and correlation clustering.
- `src/`: Reusable validation, simulation wrappers, and risk models.

---

## 4. Journey to Becoming a WorldQuant BRAIN Research Consultant (`Challenge - India`)

1. **Stage 1 — Gold Level & Country Leaderboard Promotion (Completed):**
   - Completed Tutorial + reached Gold Level, unlocking promotion to the **Challenge - India** leaderboard (`10` submitted Alphas, `Uniqueness: 0.59`).
2. **Stage 2 — Climbing `Challenge - India` (In Progress):**
   - Scored equally across **Days of Submission**, **IS Score** (capped at `2,000`/day EST; resets `10:30 AM IST` / `12:00 AM EST`, refreshes `1:30 PM IST` / `3:00 AM EST`), and **Uniqueness**.
   - Strategy: Submit `1` strong, low-correlation Alpha per EST day from the `8/8 PASS` reserve while keeping crown-jewel signals (`zqA6rpdE`, `2.43` Sharpe / `2.34` Fitness) ready for Consultant status.
3. **Stage 3 — Weekly Invite → Conditional Consultant:**
   - Top performers on `Challenge - India` receive weekly email invitations. Complete **Workday** document submission and sign the **Consulting Agreement** within **60 days** to become a **Conditional Consultant** (+ Quant Finance Starter certificate).
4. **Stage 4 — Full BRAIN Research Consultant:**
   - Clear the background check and unlock the **Base Fee Calculation** agreement to gain full access to `125,000+` data fields, 10-year IS testing, SuperAlphas, Python API, Genius tiers (`Expert` → `Master` → `Grandmaster`), and merit-based daily/quarterly stipends.
