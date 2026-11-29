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

- `alphas/`: Systematic alpha expressions, operators, and metadata templates.
- `notebooks/`: Exploratory data analysis, factor orthogonality, and correlation clustering.
- `src/`: Reusable validation, simulation wrappers, and risk models.
