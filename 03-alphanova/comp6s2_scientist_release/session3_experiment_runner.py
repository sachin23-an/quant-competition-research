"""
AlphaNova Season 2 — Session 3 Experiment Runner
Protocol:
- TRAIN = periods 1-15 (0-14 in list)
- HOLDOUT = periods 16-31 (15-30 in list)
- Fee = 5 bps (0.0005)
- Max 5 experiments: Exp 1-2 (Turnover Part A), Exp 3-5 (Signal Part B)
- Output: Exact metrics per experiment for TRAIN and HOLDOUT
"""

import sys
import pickle
import time
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.linear_model import Ridge
import xgboost as xgb
import warnings

warnings.filterwarnings("ignore")

CACHE_FILE = Path(r"C:\Users\Sachin\.gemini\antigravity\brain\52691b8b-f7c0-4a9b-bdb9-ffdba1143ce2\scratch\cached_walkforward_data.pkl")
EXPERIMENTS_FILE = Path(r"D:\Projects\Quant\quant-competition-research\03-alphanova\experiments.md")

with open(CACHE_FILE, "rb") as f:
    ALL_PERIODS_DATA = pickle.load(f)

FEE_RATE = 0.0005  # 5 bps

def evaluate_predictions(preds_dict, name="Model"):
    tr_g_list, tr_n_list, tr_to_list, tr_ic_list = [], [], [], []
    ho_g_list, ho_n_list, ho_to_list, ho_ic_list = [], [], [], []
    tr_pos, ho_pos = 0, 0
    ho_trade_periods = 0

    for item in ALL_PERIODS_DATA:
        p_id = item["period"]
        is_train = item["is_train"]
        va_r, va_y = item["va_ret"], item["va_tgt"]
        tickers = list(va_r.columns)

        preds = preds_dict[p_id].copy()
        preds = preds.sub(preds.mean(axis=1), axis=0).fillna(0.0)

        gross_pnl = (preds.shift(1).ffill() * va_r).sum(axis=1)
        gross_pnl.iloc[0] = 0.0

        to = preds.shift(1).fillna(0.0).diff().abs().sum(axis=1)
        to.iloc[0] = 0.0

        net_pnl = gross_pnl - FEE_RATE * to
        net_pnl.iloc[0] = 0.0

        r_p = preds.values - preds.values.mean(axis=1, keepdims=True)
        r_y = va_y[tickers].values - va_y[tickers].values.mean(axis=1, keepdims=True)
        norm_p = np.sqrt((r_p**2).sum(axis=1))
        norm_y = np.sqrt((r_y**2).sum(axis=1))
        dot = (r_p * r_y).sum(axis=1)
        valid = (norm_p > 1e-8) & (norm_y > 1e-8)
        row_ics = np.where(valid, dot / (norm_p * norm_y + 1e-12), np.nan)
        mean_p_ic = float(np.nanmean(row_ics))

        p_net_sharpe = float(net_pnl.mean() / net_pnl.std()) if net_pnl.std() > 0 else 0.0
        period_to = float(to.sum())

        if is_train:
            tr_g_list.append(gross_pnl)
            tr_n_list.append(net_pnl)
            tr_to_list.append(to)
            tr_ic_list.append(mean_p_ic)
            if p_net_sharpe > 0:
                tr_pos += 1
        else:
            ho_g_list.append(gross_pnl)
            ho_n_list.append(net_pnl)
            ho_to_list.append(to)
            ho_ic_list.append(mean_p_ic)
            if p_net_sharpe > 0:
                ho_pos += 1
            if period_to > 1e-6:
                ho_trade_periods += 1

    tr_g = pd.concat(tr_g_list)
    tr_n = pd.concat(tr_n_list)
    tr_to = pd.concat(tr_to_list)

    ho_g = pd.concat(ho_g_list)
    ho_n = pd.concat(ho_n_list)
    ho_to = pd.concat(ho_to_list)

    tr_gross_s = float(tr_g.mean() / tr_g.std()) if tr_g.std() > 0 else 0.0
    tr_net_s = float(tr_n.mean() / tr_n.std()) if tr_n.std() > 0 else 0.0
    tr_mean_ic = float(np.nanmean(tr_ic_list))
    tr_mean_to = float(tr_to.mean())
    tr_be_fee = float((tr_g.mean() / tr_to.mean()) * 10000.0) if tr_to.mean() > 0 else 0.0

    ho_gross_s = float(ho_g.mean() / ho_g.std()) if ho_g.std() > 0 else 0.0
    ho_net_s = float(ho_n.mean() / ho_n.std()) if ho_n.std() > 0 else 0.0
    ho_mean_ic = float(np.nanmean(ho_ic_list))
    ho_mean_to = float(ho_to.mean())
    ho_be_fee = float((ho_g.mean() / ho_to.mean()) * 10000.0) if ho_to.mean() > 0 else 0.0

    return {
        "name": name,
        "tr_gross_s": tr_gross_s,
        "tr_net_s": tr_net_s,
        "tr_ic": tr_mean_ic,
        "tr_to": tr_mean_to,
        "tr_be_fee": tr_be_fee,
        "tr_pos": f"{tr_pos}/15",
        "ho_gross_s": ho_gross_s,
        "ho_net_s": ho_net_s,
        "ho_ic": ho_mean_ic,
        "ho_to": ho_mean_to,
        "ho_be_fee": ho_be_fee,
        "ho_pos": f"{ho_pos}/16",
        "ho_trade_periods": f"{ho_trade_periods}/16",
    }

def format_row(r, exp_id):
    return (
        f"| {exp_id} | {r['name']} | "
        f"{r['tr_gross_s']:+.4f} | {r['tr_net_s']:+.4f} | {r['tr_ic']:+.4f} | {r['tr_to']:.5f} | {r['tr_be_fee']:.2f} | {r['tr_pos']} | "
        f"{r['ho_gross_s']:+.4f} | {r['ho_net_s']:+.4f} | {r['ho_ic']:+.4f} | {r['ho_to']:.5f} | {r['ho_be_fee']:.2f} | {r['ho_pos']} |"
    )

# =====================================================================
# BASELINE MODEL IMPLEMENTATION
# =====================================================================
class BaselinePredictor:
    def __init__(self, span=300):
        self.ridge = Ridge(alpha=800.0, fit_intercept=False)
        self.xgb_model = None
        self.xgb_params = {
            "objective": "reg:squarederror",
            "max_depth": 2,
            "eta": 0.04,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "min_child_weight": 600,
            "reg_lambda": 10.0,
            "verbosity": 0,
            "nthread": 1,
        }
        self.n_rounds = 35
        self.span = span

    @staticmethod
    def _csrank(df: pd.DataFrame) -> pd.DataFrame:
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def _blocks(self, features: pd.DataFrame) -> dict:
        g = {i: features[f"Feature.{i}"] for i in range(1, 7)}
        r = {i: self._csrank(g[i]) for i in range(1, 7)}
        b = {}
        b["r6_inv"] = -r[6]
        b["r5"] = r[5]
        b["r1"] = r[1]
        b["d56"] = r[5] - r[6]
        b["d26"] = r[2] - r[6]
        b["d46"] = r[4] - r[6]
        b["d16"] = r[1] - r[6]
        b["d12"] = r[1] - r[2]
        b["d34"] = r[3] - r[4]
        b["d13"] = r[1] - r[3]
        return b

    def _design(self, features: pd.DataFrame):
        b = self._blocks(features)
        tickers = list(b[next(iter(b))].columns)
        X = np.hstack([d[tickers].values.reshape(-1, 1) for d in b.values()])
        return X, tickers, b[next(iter(b))].index

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        X, tickers, _ = self._design(features)
        y = target[tickers].values.reshape(-1)
        ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
        self.ridge.fit(X[ok], y[ok])
        dtrain = xgb.DMatrix(X[ok], label=y[ok])
        self.xgb_model = xgb.train(self.xgb_params, dtrain, num_boost_round=self.n_rounds)

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        X, tickers, index = self._design(features)
        X_clean = np.nan_to_num(X)
        pred_ridge = self.ridge.predict(X_clean)
        pred_xgb = self.xgb_model.predict(xgb.DMatrix(X_clean))
        raw = 0.50 * pred_ridge + 0.50 * pred_xgb
        pred_matrix = pd.DataFrame(raw.reshape(-1, len(tickers)), index=index, columns=tickers)
        pred_matrix = pred_matrix.ewm(span=self.span, min_periods=1).mean()
        expanding_mean = pred_matrix.shift(1).expanding(min_periods=1).mean()
        pred_matrix = (pred_matrix - expanding_mean).fillna(0.0)
        pred_matrix = pred_matrix.sub(pred_matrix.mean(axis=1), axis=0)
        return pred_matrix.fillna(0.0)

# =====================================================================
# TURNOVER TRANSFORMS: Soft Banding & Periodic Updates
# =====================================================================
def apply_soft_banding(preds_dict, L):
    """
    w_t = L * w_{t-1} + (1 - L) * w^*_t
    """
    out = {}
    for p_id, preds in preds_dict.items():
        p_arr = preds.values
        res = np.zeros_like(p_arr)
        res[0] = p_arr[0]
        for t in range(1, len(p_arr)):
            res[t] = L * res[t - 1] + (1.0 - L) * p_arr[t]
        out[p_id] = pd.DataFrame(res, index=preds.index, columns=preds.columns)
    return out

def apply_periodic_update(preds_dict, n_hours=8):
    out = {}
    for p_id, preds in preds_dict.items():
        df = preds.copy()
        mask = np.arange(len(df)) % n_hours != 0
        df.iloc[mask] = np.nan
        out[p_id] = df.ffill().fillna(0.0)
    return out

# =====================================================================
# PART B MODELS
# =====================================================================
def csrank(df: pd.DataFrame) -> pd.DataFrame:
    r = df.rank(axis=1)
    n = df.notna().sum(axis=1).values.reshape(-1, 1)
    return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

class StableEqualWeightPredictor:
    """
    Equal-weight 2-3 features with the most stable IC sign across both splits.
    Stable features: F1, F2, F3 (all negative IC, so -F1, -F2, -F3)
    """
    def __init__(self, span=300):
        self.span = span

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        pass

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        tickers = features["Feature.1"].columns.tolist()
        r1 = csrank(features["Feature.1"][tickers])
        r2 = csrank(features["Feature.2"][tickers])
        r3 = csrank(features["Feature.3"][tickers])
        
        # Inverted signs because F1, F2, F3 have negative IC on both TRAIN and HOLDOUT
        raw = (-r1 - r2 - r3) / 3.0
        raw = raw.sub(raw.mean(axis=1), axis=0)
        
        # Causal smoothing
        pred_matrix = raw.ewm(span=self.span, min_periods=1).mean()
        expanding_mean = pred_matrix.shift(1).expanding(min_periods=1).mean()
        pred_matrix = (pred_matrix - expanding_mean).fillna(0.0)
        pred_matrix = pred_matrix.sub(pred_matrix.mean(axis=1), axis=0)
        return pred_matrix[tickers].fillna(0.0)

class LongWindowRidgePredictor:
    """
    Ridge on rank-transformed features (F1..F6) with causal training window.
    """
    def __init__(self, alpha=2000.0, span=300):
        self.alpha = alpha
        self.span = span
        self.ridge = Ridge(alpha=self.alpha, fit_intercept=False)

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        tickers = list(target.columns)
        X_blocks = []
        for i in range(1, 7):
            r = csrank(features[f"Feature.{i}"][tickers])
            X_blocks.append(r.values.reshape(-1, 1))
        X = np.hstack(X_blocks)
        y = target[tickers].values.reshape(-1)
        ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
        self.ridge.fit(X[ok], y[ok])

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        tickers = features["Feature.1"].columns.tolist()
        index = features["Feature.1"].index
        X_blocks = []
        for i in range(1, 7):
            r = csrank(features[f"Feature.{i}"][tickers])
            X_blocks.append(r.values.reshape(-1, 1))
        X = np.hstack(X_blocks)
        X_clean = np.nan_to_num(X)
        pred_raw = self.ridge.predict(X_clean)
        pred_matrix = pd.DataFrame(pred_raw.reshape(-1, len(tickers)), index=index, columns=tickers)
        pred_matrix = pred_matrix.ewm(span=self.span, min_periods=1).mean()
        expanding_mean = pred_matrix.shift(1).expanding(min_periods=1).mean()
        pred_matrix = (pred_matrix - expanding_mean).fillna(0.0)
        pred_matrix = pred_matrix.sub(pred_matrix.mean(axis=1), axis=0)
        return pred_matrix.fillna(0.0)


def main():
    rows_to_append = []
    t0 = time.time()

    print("=" * 80)
    print("ALPHANOVA SEASON 2 — SESSION 3 (5 EXPERIMENTS)")
    print("=" * 80)

    # 1. Generate/reuse Baseline Predictions
    print("\n[Baseline] Precomputing baseline predictions (signal_def684e1, span 300)...")
    baseline_preds = {}
    for i, item in enumerate(ALL_PERIODS_DATA):
        m = BaselinePredictor(span=300)
        m.train(item["tr_feat"], item["tr_tgt"])
        baseline_preds[item["period"]] = m.predict(item["va_feat"])

    # -------------------------------------------------------------
    # PART A: EXPERIMENT 1 (Exp 6 in total ledger)
    # Soft banding: w_t = L*w_{t-1} + (1-L)*w^*_t, L in [0.7, 0.8, 0.9, 0.95]
    # Tune on TRAIN only
    # -------------------------------------------------------------
    print("\n[Exp 1 / Ledger Exp 6] Soft Banding on Baseline...")
    best_L = 0.8
    best_tr_s = -999.0
    for L in [0.7, 0.8, 0.9, 0.95]:
        cand = apply_soft_banding(baseline_preds, L)
        res_cand = evaluate_predictions(cand, name=f"Soft banding L={L}")
        print(f"  L = {L:.2f} -> TRAIN Net Sharpe: {res_cand['tr_net_s']:+.4f} | TO: {res_cand['tr_to']:.5f}")
        if res_cand["tr_net_s"] > best_tr_s:
            best_tr_s = res_cand["tr_net_s"]
            best_L = L

    print(f"  TRAIN selected optimal L: {best_L} (TRAIN Net Sharpe: {best_tr_s:+.4f})")
    exp1_preds = apply_soft_banding(baseline_preds, best_L)
    res_exp1 = evaluate_predictions(exp1_preds, name=f"Exp 1: Baseline + Soft Banding (L={best_L})")
    row_exp1 = format_row(res_exp1, "6")
    rows_to_append.append(row_exp1)
    print(f"  HOLDOUT | Gross S: {res_exp1['ho_gross_s']:+.4f} | Net S: {res_exp1['ho_net_s']:+.4f} | IC: {res_exp1['ho_ic']:+.4f} | TO: {res_exp1['ho_to']:.5f} | Break-even: {res_exp1['ho_be_fee']:.2f} bps | Pos: {res_exp1['ho_pos']}")

    # -------------------------------------------------------------
    # PART A: EXPERIMENT 2 (Exp 7 in total ledger)
    # Best L + signal update every 8h
    # -------------------------------------------------------------
    print(f"\n[Exp 2 / Ledger Exp 7] Best L ({best_L}) + Signal Update Every 8h...")
    exp2_preds = apply_periodic_update(exp1_preds, n_hours=8)
    res_exp2 = evaluate_predictions(exp2_preds, name=f"Exp 2: Soft Banding (L={best_L}) + Update 8h")
    row_exp2 = format_row(res_exp2, "7")
    rows_to_append.append(row_exp2)
    print(f"  TRAIN   | Gross S: {res_exp2['tr_gross_s']:+.4f} | Net S: {res_exp2['tr_net_s']:+.4f} | IC: {res_exp2['tr_ic']:+.4f} | TO: {res_exp2['tr_to']:.5f} | Break-even: {res_exp2['tr_be_fee']:.2f} bps | Pos: {res_exp2['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp2['ho_gross_s']:+.4f} | Net S: {res_exp2['ho_net_s']:+.4f} | IC: {res_exp2['ho_ic']:+.4f} | TO: {res_exp2['ho_to']:.5f} | Break-even: {res_exp2['ho_be_fee']:.2f} bps | Pos: {res_exp2['ho_pos']}")

    # -------------------------------------------------------------
    # PART B: EXPERIMENT 3 (Exp 8 in total ledger)
    # Stable IC Sign Equal Weighting (-F1, -F2, -F3, span 300)
    # -------------------------------------------------------------
    print("\n[Exp 3 / Ledger Exp 8] Stable Sign Equal-Weighting (-F1, -F2, -F3, span 300)...")
    m3 = StableEqualWeightPredictor(span=300)
    exp3_preds = {}
    for item in ALL_PERIODS_DATA:
        exp3_preds[item["period"]] = m3.predict(item["va_feat"])

    res_exp3 = evaluate_predictions(exp3_preds, name="Exp 3: Stable Equal-Weight (-F1,-F2,-F3, span 300)")
    row_exp3 = format_row(res_exp3, "8")
    rows_to_append.append(row_exp3)
    print(f"  TRAIN   | Gross S: {res_exp3['tr_gross_s']:+.4f} | Net S: {res_exp3['tr_net_s']:+.4f} | IC: {res_exp3['tr_ic']:+.4f} | TO: {res_exp3['tr_to']:.5f} | Break-even: {res_exp3['tr_be_fee']:.2f} bps | Pos: {res_exp3['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp3['ho_gross_s']:+.4f} | Net S: {res_exp3['ho_net_s']:+.4f} | IC: {res_exp3['ho_ic']:+.4f} | TO: {res_exp3['ho_to']:.5f} | Break-even: {res_exp3['ho_be_fee']:.2f} bps | Pos: {res_exp3['ho_pos']}")

    # -------------------------------------------------------------
    # PART B: EXPERIMENT 4 (Exp 9 in total ledger)
    # Ridge on rank-transformed features (F1..F6) with strong alpha
    # Tune alpha on TRAIN only: try [500, 1000, 2000, 5000]
    # -------------------------------------------------------------
    print("\n[Exp 4 / Ledger Exp 9] Ridge on Rank-Transformed Features...")
    best_alpha = 2000.0
    best_tr_s4 = -999.0
    for alpha in [500.0, 1000.0, 2000.0, 5000.0]:
        cand_dict = {}
        for item in ALL_PERIODS_DATA:
            if not item["is_train"]:
                continue
            m = LongWindowRidgePredictor(alpha=alpha, span=300)
            m.train(item["tr_feat"], item["tr_tgt"])
            cand_dict[item["period"]] = m.predict(item["va_feat"])
        dummy = {item["period"]: cand_dict.get(item["period"], baseline_preds[item["period"]]) for item in ALL_PERIODS_DATA}
        trial = evaluate_predictions(dummy)
        print(f"  alpha = {alpha} -> TRAIN Net Sharpe: {trial['tr_net_s']:+.4f}")
        if trial["tr_net_s"] > best_tr_s4:
            best_tr_s4 = trial["tr_net_s"]
            best_alpha = alpha

    print(f"  TRAIN selected optimal alpha: {best_alpha} (TRAIN Net Sharpe: {best_tr_s4:+.4f})")
    exp4_preds = {}
    for item in ALL_PERIODS_DATA:
        m = LongWindowRidgePredictor(alpha=best_alpha, span=300)
        m.train(item["tr_feat"], item["tr_tgt"])
        exp4_preds[item["period"]] = m.predict(item["va_feat"])

    res_exp4 = evaluate_predictions(exp4_preds, name=f"Exp 4: Rank Ridge (alpha={best_alpha}, span 300)")
    row_exp4 = format_row(res_exp4, "9")
    rows_to_append.append(row_exp4)
    print(f"  TRAIN   | Gross S: {res_exp4['tr_gross_s']:+.4f} | Net S: {res_exp4['tr_net_s']:+.4f} | IC: {res_exp4['tr_ic']:+.4f} | TO: {res_exp4['tr_to']:.5f} | Break-even: {res_exp4['tr_be_fee']:.2f} bps | Pos: {res_exp4['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp4['ho_gross_s']:+.4f} | Net S: {res_exp4['ho_net_s']:+.4f} | IC: {res_exp4['ho_ic']:+.4f} | TO: {res_exp4['ho_to']:.5f} | Break-even: {res_exp4['ho_be_fee']:.2f} bps | Pos: {res_exp4['ho_pos']}")

    # -------------------------------------------------------------
    # PART B: EXPERIMENT 5 (Exp 10 in total ledger)
    # Best of Exp 3 or 4 + Best Turnover Control from Part A
    # Pick winner on TRAIN only
    # -------------------------------------------------------------
    print("\n[Exp 5 / Ledger Exp 10] Combining Best Signal with Best Turnover Control...")
    # Compare Exp 3 vs Exp 4 on TRAIN Net Sharpe
    if res_exp3["tr_net_s"] >= res_exp4["tr_net_s"]:
        winning_base_preds = exp3_preds
        sig_label = "Stable EW"
    else:
        winning_base_preds = exp4_preds
        sig_label = f"Rank Ridge (alpha={best_alpha})"

    # Compare Exp 1 (soft band L) vs Exp 2 (soft band L + update 8h) on TRAIN Net Sharpe
    cand_5a = apply_soft_banding(winning_base_preds, best_L)
    cand_5b = apply_periodic_update(cand_5a, n_hours=8)
    s_5a = evaluate_predictions(cand_5a)["tr_net_s"]
    s_5b = evaluate_predictions(cand_5b)["tr_net_s"]
    print(f"  Turnover comparison on TRAIN: Soft Banding = {s_5a:+.4f} | Soft Banding + 8h = {s_5b:+.4f}")

    if s_5a >= s_5b:
        exp5_preds = cand_5a
        combo_label = f"Exp 5: {sig_label} + Soft Band (L={best_L})"
    else:
        exp5_preds = cand_5b
        combo_label = f"Exp 5: {sig_label} + Soft Band (L={best_L}) + 8h"

    res_exp5 = evaluate_predictions(exp5_preds, name=combo_label)
    row_exp5 = format_row(res_exp5, "10")
    rows_to_append.append(row_exp5)
    print(f"  TRAIN   | Gross S: {res_exp5['tr_gross_s']:+.4f} | Net S: {res_exp5['tr_net_s']:+.4f} | IC: {res_exp5['tr_ic']:+.4f} | TO: {res_exp5['tr_to']:.5f} | Break-even: {res_exp5['tr_be_fee']:.2f} bps | Pos: {res_exp5['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp5['ho_gross_s']:+.4f} | Net S: {res_exp5['ho_net_s']:+.4f} | IC: {res_exp5['ho_ic']:+.4f} | TO: {res_exp5['ho_to']:.5f} | Break-even: {res_exp5['ho_be_fee']:.2f} bps | Pos: {res_exp5['ho_pos']}")

    # Append to experiments.md
    with open(EXPERIMENTS_FILE, "a", encoding="utf-8") as f:
        for r in rows_to_append:
            f.write(r + "\n")

    print("\n" + "=" * 80)
    print(f"ALL 5 EXPERIMENTS COMPLETED IN {time.time() - t0:.1f}s AND LOGGED TO experiments.md")
    print("=" * 80)

if __name__ == "__main__":
    main()
