# AlphaNova — Complete Competition Analysis

**Source:** https://www.alphanova.tech (browsed 2026-12-13)
**Season 2 Cycle 2 page:** https://www.alphanova.tech/competition/biweekly/season-2/cycle-2
**Your account:** sachin23-an

---

## 1. Platform Overview

AlphaNova is a cross-sectional signal forecasting competition platform run by AlphaNova Capital Pte. Ltd.

- **Prize pool:** $50,000 across four seasons
- **Format:** Biweekly contests, each with its own leaderboard and prize pot
- **Entry cost:** $100 (per the homepage metrics panel)
- **No entry fees, no token requirements, no pay-to-play** — purely merit-based
- **Evaluation:** Walk-forward, uncorrelated signal selection, live neural net system
- **Social:** Discord (discord.gg/Qvh52YTdeh), X (@alphanovaapp), LinkedIn, Medium, GitHub (github.com/alphanovatech)

---

## 2. Season 2 — Structure & Rules

### Season Format
- **5 consecutive biweekly contests** under one target
- Each cycle: **2-week submission window** + **1-month live scoring window**
- Two live windows overlap at any time (while cycle N is scored live, cycle N+1 accepts submissions)
- Settlement at end of each live window (~1 month after close)

### Season 2 Cycle Schedule (all times 00:00 UTC)

| Cycle | Submission Window | Live Scoring Window |
|-------|-------------------|---------------------|
| 1 | 15 Nov 2026 → 1 Dec 2026 | 1 Dec 2026 → 1 Jan 2027 |
| 2 | 1 Dec 2026 → 15 Dec 2026 | 15 Dec 2026 → 15 Jan 2027 |
| 3 | 15 Dec 2026 → 1 Jan 2027 | 1 Jan 2027 → 1 Feb 2027 |
| 4 | 1 Jan 2027 → 15 Jan 2027 | 15 Jan 2027 → 15 Feb 2027 |
| 5 | 15 Jan 2027 → 1 Feb 2027 | 1 Feb 2027 → 1 Mar 2027 |

### What's New in Season 2 (vs Season 1)
1. **New target and new returns** — Season 1 models won't keep their edge; retrain on Season 2 package
2. **New data package** — Built from a new price feed; files not comparable with Season 1
3. **New city space** — Season 1 cities/maps say nothing about Season 2 novelty
4. **Season 1 entries stay in Season 1** — Season 1 submissions don't occupy Season 2's legacy pot

### Unchanged from Season 1
- Format, prize formula, per-cycle budget, 60/25/15 split, quality threshold (K=0.5)
- 20-submission cap per cycle, entry checks, overfitting gate
- Computation limits, kit tools (`runner.py`, `--full`, `--gauge-fix`)

---

## 3. Cycle 2 — Specific Details

**Page:** https://www.alphanova.tech/competition/biweekly/season-2/cycle-2
**Status:** Live (submissions open 1 Dec → 15 Dec 2026)
**Prize Pot:** Up to $2,500 + carry-over per cycle
**Starts:** December 1, 2026 at 5:30:00 AM GMT+5:30
**Ends:** December 15, 2026 at 5:30:00 AM GMT+5:30

### Prize Formula
```
Prize(Q) = { 0                                    if Q = 0
           { 100 + 2400 × q                       if Q > 0
           where q = min(Q/13, 1), Q = number of quality signals admitted

Range: $0 (no quality signals) to $2,500 (at saturation = 13 quality signals)
Unspent budget rolls forward to the next cycle's pot.
```

### Prize Split (Top 3 in Quality Set)
| Place | Share |
|-------|-------|
| 1st | 60% |
| 2nd | 25% |
| 3rd | 15% |

Winners must be both high-Sharpe AND sufficiently uncorrelated with every higher-ranked winner. If fewer than 3 quality signals exist, only existing places are paid; unpaid remainder rolls forward.

---

## 4. Scoring & Evaluation

### Objective
At each timestamp `i`, produce a cross-sectional signal `P(i)` over **J = 20 assets**, cross-sectionally de-meaned:
```
∑(j=1 to J) P(j)(i) = 0
```

### Return Calculation
```
r(i) = ⟨P(i−1), X(i)⟩ − c × ‖P(i−1) − P(i−2)‖₁
```
where:
- `X(i)` = AlphaNova proprietary returns panel (not raw price returns; construction undisclosed)
- `c = 5 bps` transaction cost
- The cost term is significant: on Season 1's example, hourly rebalancing cost ~6% of PnL volatility (~0.06 Sharpe drag). Smoothing positions cut this to ~1%.

### Sharpe Ratio
```
U = E[r(i)] / Var[r(i)]
```

### Key Warnings
- **Official scoring may include additional execution-cost adjustments** — official and local numbers can differ systematically
- **The live window is a verification period, not a scoring period** — it enters Sharpe at ~2% weight; its real job is catching signals that de-obfuscate the data (live behavior diverges from historical record)
- **Internal scoring runs over a longer history including a hidden band you never receive** — expect local validation to differ from leaderboard

---

## 5. Data Package (Season 2)

| File | Description |
|------|-------------|
| `data/train/{NNN}.small.features.parquet` | 6 features × 20 assets, MultiIndex (feature, ticker) |
| `data/train/{NNN}.small.returns.parquet` | Hourly return series (what backtest multiplies signal against) |
| `data/train/{NNN}.small.target.parquet` | Forward target, xs-z-scored, clipped ±5 (horizon/construction undisclosed) |
| `data/train/gauge/{NNN}.*.npy` | Precomputed gauge matrices for `--gauge-fix` |
| `signal_db/signal_cities_ambient_coords.parquet` | City coordinates of existing signals |

### Critical Data Rules
- **Features are anonymized** (Feature.1 – Feature.6); what each measures is undisclosed
- **Each period file is cumulative** — period NNN contains all history up to that point; do NOT concatenate periods
- **Ticker identities are NOT stable across periods** — ticker.1 in period 001 ≠ ticker.1 in period 002; each period is independently rotated. Learn cross-sectional structure, never per-ticker habits.
- **Season 2 package replaces Season 1's** — never combine seasons, never reuse fitted state across seasons
- **Target is unknown** — forward-looking series, xs-z-scored and clipped at ±5; horizon and construction undisclosed
- **Early rows of a month's panel can be exactly 0.0** — warm-up window needed; flat stretch at start is expected

---

## 6. Signal Cities & Novelty

- Compressed to unit norm and gauge-fixed, a signal traces a path on a high-dimensional sphere; its time-average is a single point — the signal's **city**
- **Cities far apart ⇒ signals very likely uncorrelated**
- **Cities close together ⇒ may be correlated** (closeness is necessary but not sufficient)
- **Aim for at least 60° from the nearest existing city**
- `runner.py your_submission.py --gauge-fix` computes your city and reports distance to nearest one
- An hourly-refreshed map of all season cities is published on the contest page
- **Season 2 has its own city space** — Season 1 cities are not comparable
- City coordinates are for offline navigation only — feeding them into your predictor will not help and may get your submission flagged

---

## 7. Entry Checks & Overfitting Gate

### Automated Entry Checks

| Result | What Went Wrong | How to Fix |
|--------|----------------|------------|
| PEEK_THE_FUTURE | Data leakage (shift(-n), rolling(center=True), bfill/backfill, centered kernels, zero-phase filters) | Remove all forward-looking transforms; use only hours ≤ t |
| CODE_OUTSIDE_CLASS | Top-level def, non-Predictor class, or module-level calls | Move all logic inside Predictor subclass |
| NOT_DEMEANED | predict() output not cross-sectionally de-meaned | Apply `pred.sub(pred.mean(axis=1), axis=0)` before returning |
| TRAINING_TOO_SLOW | train() > 4 minutes, or projected gate cost too high | Cut boosting rounds/features/rows; keep `__init__` light |
| PREDICTION_TOO_SLOW | predict() > 60 seconds per call | Move heavy work to train(); keep predict() light |
| OVERFITTING_FAILED | Signal didn't beat shuffled-label null | Cut complexity, regularize, or build stronger signal |
| ROW_MASK_DETECTED | Predictions depend on row position, not market history | Remove row-index schedules; anchor state to timestamps |
| FLAT_PERIODS | Too many flat/near-zero rows in scored history | Don't abstain on a fixed schedule |
| NO_PREDICTOR_CLASS | No class subclassing Predictor | Define `class MyPredictor(Predictor)` |
| SYNTAX_ERROR | Python can't parse the file | Fix syntax; save UTF-8 without BOM |
| CANT_RUN | Load failure, runtime error, timeout, OOM (>8 GB) | Reproduce with `runner.py`; keep memory under 8 GB |

### Overfitting Gate
- Retrains your model many times on shuffled labels (no predictable structure remains)
- Compares your real in-sample result against the null distribution
- A model scoring well on shuffled labels is memorizing → rejected
- **Also rejects honest signals that are simply weak** — near-zero-edge models can't beat their own null on this hard target
- Passing the gate is a floor, not a score

### Computation Limits
- **No GPU**
- `train()` ≤ 4 minutes on CPU
- `predict()` ≤ 60 seconds per call
- Memory < 8 GB
- `--full` runs full walk-forward across all periods; `--gauge-fix` adds city/novelty metrics

---

## 8. Submission Format

A single `.py` file (or notebook) containing:

```python
from predictor import Predictor

class MyPredictor(Predictor):
    def train(self, features, target):
        ...
    def predict(self, features):
        ...  # must be cross-sectionally de-meaned
```

### Module-level rules
Only these may stay at module level:
- Imports, docstring/PEP 723 header, the Predictor subclass
- `predictor = MyPredictor()` (any other call must be a permitted config call)
- Configuration calls: `warnings.filterwarnings`, `simplefilter`, `logging.basicConfig`, `getLogger`, `pd.set_option`, `np.seterr` (dotted or up to two chained calls)
- Import guard: `try: import x / except ImportError:`
- `if __name__ == "__main__":` (no `else:`)

### Pre-installed packages
numpy, pandas, scikit-learn, xgboost, lightgbm, pyarrow

### Extra dependencies
Via PEP 723 at top of file

### Local validation commands
```
python runner.py your_submission.py              # quick: latest period, holdout split
python runner.py your_submission.py --full       # full walk-forward across all periods
python runner.py your_submission.py --gauge-fix  # full + city/novelty metrics
```

---

## 9. Your Current Status (Cycle 2 Leaderboard)

**Rank:** 353 / 354+ (near bottom)
**Signal:** `signal_cad1580ba3632c2b`
**Metrics:**
- Sharpe: -0.0042
- Some metric: 0.0162
- Some metric: 0.2414
- Some metric: -0.0932
- Some metric: 0.2068
- Some metric: -0.0620
- Some metric: 11.64
- Some metric: 32.18

**Your other visible submission (rank 326):**
- Signal: `signal_fec87a9784e159ab`
- Sharpe: -0.0023

**Memory file notes:**
- Final submission ready: `D:\Projects\Quant\quant-competition-research\03-alphanova\submission_final.py`
- Class: `FinalAlphaPredictor(Predictor)`
- Local validation: Sharpe +0.0383 (latest period), de-mean PASS, train 1.8s, predict 0.0s
- Full walk-forward: +0.0158 mean Sharpe, 30/31 periods positive
- Strategy: Ridge (alpha=5000) on contemporaneous cross-sectional rank features (6 features + 15 pairwise spreads), EWM smoothing span=1000, causal tilt removal, deadband=0.10, step cap=0.005, cross-sectional de-meaning
- Built from scratch — no Antigravity code
- Current live submission (v49): Rank #276/551, Sharpe -0.0046, 1/20 submissions used
- Goal: Positive Sharpe, top 50 rank

---

## 10. Blog Posts (Key Insights for AlphaNova)

14 pages of blog content. Key articles:
- **Ridge Regression for Trading Signals** — Why top competitors keep it linear; ridge on cross-sectional ranks is most common model
- **Shuffled-Label Testing** — How to test for overfitting with Python
- **Validation Sharpe Halves on Leaderboard** — Why test Sharpe is ~half validation Sharpe; how to calibrate
- **IC vs Sharpe** — Why most predictive IC signal can lose money
- **Strength vs Novelty** — How giving up Sharpe moved one competitor from rank 167 to rank 6
- **Turnover & Transaction Costs** — How turnover kills good forecasts; smoothing is worth more than better forecast
- **Distributional Prediction** — Quantile regression for fat-tailed markets
- **Multi-Agent AI Workflow** — How top participants build agent workflows
- **AI & Judgment Edge** — How AI is changing quant competition

---

## 11. Community Discussions (Key Themes)

Active topics in discussions:
- Global novelty checks (>60° novelty against Legacy Signals)
- Cycle entries "Under review" after close
- Local validation and city database clarification
- Prize distribution
- Submissions failing with "Failed to run" despite clean local runner
- Correlation check against other signals
- "Did not produce a scored signal" despite clean local runner pass

---

## 12. Strategic Recommendations for You

1. **Your current Sharpe is negative (-0.0042 to -0.0023)** — you need to turn this positive to reach top 50
2. **Your local validation Sharpe (+0.0383 latest, +0.0158 walk-forward) is positive but small** — the leaderboard gap (validation Sharpe halves) is a known AlphaNova phenomenon
3. **Novelty is critical** — aim for 60°+ from nearest city; resubmitting previous entries blocks itself (~1.0 self-correlation)
4. **Turnover control matters** — 5 bps transaction cost is significant; smoothing positions is worth more than a slightly better forecast
5. **Ridge regression on cross-sectional ranks** is the most common winning model — your current approach aligns with this
6. **You have 19/20 submissions remaining for Cycle 2** — use them to iterate on novelty and Sharpe
7. **Cycle 2 ends 15 Dec 2026** — you have time to improve before settlement
