# 2. MemLabs Trading Competition (#1)

- **Official Website:** [memlabs.dev](https://memlabs.dev/)
- **Deadline:** **December 31, 2026** (Active Beta)
- **Format:** Free · Individual · Online

## Competition Mechanics

- **Objective:** Build a predictive ML or statistical model using daily price time series to predict future daily returns and maximize **Average Trade Return**.
- **Signal Format:** Output discrete daily trading signals:
  - `1` — Long
  - `0` — No trade (flat)
  - `-1` — Short
- **Evaluation Metric:**
  $$\text{Average Trade Return} = \text{mean}(\text{Model Signal} \times \text{Realized Daily Return})$$

## Prizes & Rewards

- **Top 3:** Introductions to quantitative finance recruiters + free annual MemLabs subscription (valued at over \$3,200).
- **Top 5:** MemLabs Competition Winner T-Shirt.
- **Winner:** Permanent spot in the MemLabs Hall of Fame.

## Why This Is Actionable Right Now

- Directly aligned with alpha research and systematic signal generation.
- 15 days remaining until the **Dec 31, 2026** deadline.
- Clear, verifiable objective with strong career upside (recruiter introductions).

## Action Checklist

- [ ] Create account on [memlabs.dev](https://memlabs.dev/) and download/inspect the competition data & rules
- [ ] Check whether `0` (no trade) is penalized or excluded from the denominator of Average Trade Return
- [ ] Build a clean walk-forward / purged cross-validation pipeline (avoid lookahead bias)
- [ ] Test baseline models (momentum/mean-reversion features, Ridge/LightGBM, volatility-filtered thresholding for `0` vs `±1`)
- [ ] Submit baseline early, then iterate before **Dec 31, 2026**
