"""
AlphaNova Season 2 — Controlled 5-Experiment Session
High-efficiency execution with exact TRAIN/HOLDOUT separation.
TRAIN: Periods 1-15 (tuning only)
HOLDOUT: Periods 16-31 (evaluated only once per candidate)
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

SCRIPT_DIR = Path("D:/Projects/Quant/quant-competition-research/03-alphanova/comp6s2_scientist_release")
CACHE_FILE = Path(r"C:\Users\Sachin\.gemini\antigravity\brain\52691b8b-f7c0-4a9b-bdb9-ffdba1143ce2\scratch\cached_walkforward_data.pkl")
EXPERIMENTS_FILE = Path("D:/Projects/Quant/quant-competition-research/03-alphanova/experiments.md")

with open(CACHE_FILE, "rb") as f:
    ALL_PERIODS_DATA = pickle.load(f)

FEE_RATE = 0.0005  # 5 bps

# =====================================================================
# METRIC EVALUATION HELPERS
# =====================================================================
def evaluate_predictions(preds_dict, name="Model"):
    """
    Evaluates a dictionary of period_id -> prediction_df.
    Computes TRAIN (1-15) and HOLDOUT (16-31) metrics strictly.
    """
    tr_g_list, tr_n_list, tr_to_list, tr_ic_list = [], [], [], []
    ho_g_list, ho_n_list, ho_to_list, ho_ic_list = [], [], [], []
    tr_pos, ho_pos = 0, 0

    for item in ALL_PERIODS_DATA:
        p_id = item["period"]
        is_train = item["is_train"]
        va_r, va_y = item["va_ret"], item["va_tgt"]
        tickers = list(va_r.columns)

        preds = preds_dict[p_id].copy()
        preds = preds.sub(preds.mean(axis=1), axis=0).fillna(0.0)

        # Gross PnL
        gross_pnl = (preds.shift(1).ffill() * va_r).sum(axis=1)
        gross_pnl.iloc[0] = 0.0

        # Turnover (L1 norm of position changes)
        to = preds.shift(1).fillna(0.0).diff().abs().sum(axis=1)
        to.iloc[0] = 0.0

        # Net PnL (after 5 bps)
        net_pnl = gross_pnl - FEE_RATE * to
        net_pnl.iloc[0] = 0.0

        # Correlation IC
        r_p = preds.values - preds.values.mean(axis=1, keepdims=True)
        r_y = va_y[tickers].values - va_y[tickers].values.mean(axis=1, keepdims=True)
        norm_p = np.sqrt((r_p**2).sum(axis=1))
        norm_y = np.sqrt((r_y**2).sum(axis=1))
        dot = (r_p * r_y).sum(axis=1)
        valid = (norm_p > 1e-8) & (norm_y > 1e-8)
        row_ics = np.where(valid, dot / (norm_p * norm_y + 1e-12), np.nan)
        mean_p_ic = float(np.nanmean(row_ics))

        p_net_sharpe = float(net_pnl.mean() / net_pnl.std()) if net_pnl.std() > 0 else 0.0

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

    tr_g = pd.concat(tr_g_list)
    tr_n = pd.concat(tr_n_list)
    tr_to = pd.concat(tr_to_list)

    ho_g = pd.concat(ho_g_list)
    ho_n = pd.concat(ho_n_list)
    ho_to = pd.concat(ho_to_list)

    tr_gross_s = float(tr_g.mean() / tr_g.std()) if tr_g.std() > 0 else 0.0
    tr_net_s = float(tr_n.mean() / tr_n.std()) if tr_n.std() > 0 else 0.0
    tr_mean_ic = float(np.mean(tr_ic_list))
    tr_mean_to = float(tr_to.mean())
    tr_be_fee = float((tr_g.mean() / tr_to.mean()) * 10000.0) if tr_to.mean() > 0 else 0.0

    ho_gross_s = float(ho_g.mean() / ho_g.std()) if ho_g.std() > 0 else 0.0
    ho_net_s = float(ho_n.mean() / ho_n.std()) if ho_n.std() > 0 else 0.0
    ho_mean_ic = float(np.mean(ho_ic_list))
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
# EXPERIMENT 2: Feature Pre-Smoothing Model
# =====================================================================
class FeatureSmoothedPredictor(BaselinePredictor):
    def __init__(self, span=300, feat_span=24):
        super().__init__(span=span)
        self.feat_span = feat_span

    def _blocks(self, features: pd.DataFrame) -> dict:
        g = {}
        for i in range(1, 7):
            f_col = features[f"Feature.{i}"]
            smoothed_f = f_col.ewm(span=self.feat_span, min_periods=1).mean()
            g[i] = smoothed_f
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


# =====================================================================
# EXPERIMENT 4: Sign-Corrected True Direction Factor Basket
# =====================================================================
class SignCorrectedAlphaPredictor:
    def __init__(self, span=300):
        self.span = span

    @staticmethod
    def _csrank(df: pd.DataFrame) -> pd.DataFrame:
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        pass

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        tickers = features["Feature.1"].columns.tolist()
        g = {i: features[f"Feature.{i}"][tickers] for i in range(1, 7)}
        
        s_f6 = -self._csrank(g[6])
        s_f5 = self._csrank(g[5])
        s_f56 = self._csrank(g[5] - g[6])
        s_spread6 = (
            self._csrank(g[1] - g[6]) +
            self._csrank(g[2] - g[6]) +
            self._csrank(g[3] - g[6]) +
            self._csrank(g[4] - g[6])
        ) / 4.0
        
        combo = 0.30 * s_f6 + 0.30 * s_f5 + 0.20 * s_f56 + 0.20 * s_spread6
        combo = combo.sub(combo.mean(axis=1), axis=0)
        
        pred_matrix = combo.ewm(span=self.span, min_periods=1).mean()
        expanding_mean = pred_matrix.shift(1).expanding(min_periods=1).mean()
        pred_matrix = (pred_matrix - expanding_mean).fillna(0.0)
        pred_matrix = pred_matrix.sub(pred_matrix.mean(axis=1), axis=0)
        return pred_matrix[tickers].fillna(0.0)


# =====================================================================
# POST-PROCESSING TRANSFORMS (No-trade band, Periodic updates)
# =====================================================================
def apply_no_trade_band(preds_dict, threshold):
    out = {}
    for p_id, preds in preds_dict.items():
        p_arr = preds.values
        res = np.zeros_like(p_arr)
        res[0] = p_arr[0]
        for t in range(1, len(p_arr)):
            delta = p_arr[t] - res[t - 1]
            trade = np.abs(delta) > threshold
            res[t] = np.where(trade, p_arr[t], res[t - 1])
        out[p_id] = pd.DataFrame(res, index=preds.index, columns=preds.columns)
    return out

def apply_periodic_update(preds_dict, n_hours):
    out = {}
    for p_id, preds in preds_dict.items():
        df = preds.copy()
        mask = np.arange(len(df)) % n_hours != 0
        df.iloc[mask] = np.nan
        out[p_id] = df.ffill().fillna(0.0)
    return out


# =====================================================================
# MAIN RUNNER
# =====================================================================
def main():
    rows_to_append = []
    t0 = time.time()
    
    print("=" * 80)
    print("RUNNING STRICT SCIENTIFIC SESSION (MAX 5 EXPERIMENTS)")
    print("TRAIN: Periods 1-15 | HOLDOUT: Periods 16-31 (Evaluated once per idea)")
    print("=" * 80)

    # -------------------------------------------------------------
    # 0. BASELINE: signal_def684e1 (span 300)
    # -------------------------------------------------------------
    print("\n[Baseline] Training and predicting signal_def684e1 (span=300) across all 31 periods...")
    baseline_preds = {}
    for i, item in enumerate(ALL_PERIODS_DATA):
        p_id = item["period"]
        m = BaselinePredictor(span=300)
        m.train(item["tr_feat"], item["tr_tgt"])
        baseline_preds[p_id] = m.predict(item["va_feat"])
        if (i + 1) % 5 == 0 or (i + 1) == len(ALL_PERIODS_DATA):
            print(f"  Processed {i+1}/{len(ALL_PERIODS_DATA)} periods...")
            
    res_base = evaluate_predictions(baseline_preds, name="Baseline (signal_def684e1, span 300)")
    row_base = format_row(res_base, "0")
    rows_to_append.append(row_base)
    print("Baseline Results:")
    print(f"  TRAIN   | Gross S: {res_base['tr_gross_s']:+.4f} | Net S: {res_base['tr_net_s']:+.4f} | IC: {res_base['tr_ic']:+.4f} | TO: {res_base['tr_to']:.5f} | Break-even: {res_base['tr_be_fee']:.2f} bps | Pos: {res_base['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_base['ho_gross_s']:+.4f} | Net S: {res_base['ho_net_s']:+.4f} | IC: {res_base['ho_ic']:+.4f} | TO: {res_base['ho_to']:.5f} | Break-even: {res_base['ho_be_fee']:.2f} bps | Pos: {res_base['ho_pos']}")

    # -------------------------------------------------------------
    # EXPERIMENT 1: No-Trade Band on Baseline
    # Tune threshold on TRAIN only: try [0.005, 0.01, 0.02, 0.03, 0.05]
    # -------------------------------------------------------------
    print("\n[Exp 1] Testing No-Trade Band on Baseline...")
    best_thresh = 0.01
    best_tr_net_s = -999.0
    for thresh in [0.005, 0.01, 0.015, 0.02, 0.03, 0.05]:
        cand = apply_no_trade_band(baseline_preds, thresh)
        res_cand = evaluate_predictions(cand, name=f"Exp 1: No-trade band ({thresh})")
        print(f"  Threshold {thresh:.3f} -> TRAIN Net Sharpe: {res_cand['tr_net_s']:+.4f} (TO: {res_cand['tr_to']:.5f})")
        if res_cand["tr_net_s"] > best_tr_net_s:
            best_tr_net_s = res_cand["tr_net_s"]
            best_thresh = thresh
            
    print(f"  TRAIN selected optimal threshold: {best_thresh} (TRAIN Net Sharpe: {best_tr_net_s:+.4f})")
    exp1_preds = apply_no_trade_band(baseline_preds, best_thresh)
    res_exp1 = evaluate_predictions(exp1_preds, name=f"Exp 1: Baseline + No-trade band ({best_thresh})")
    row_exp1 = format_row(res_exp1, "1")
    rows_to_append.append(row_exp1)
    print(f"  HOLDOUT | Gross S: {res_exp1['ho_gross_s']:+.4f} | Net S: {res_exp1['ho_net_s']:+.4f} | IC: {res_exp1['ho_ic']:+.4f} | TO: {res_exp1['ho_to']:.5f} | Break-even: {res_exp1['ho_be_fee']:.2f} bps | Pos: {res_exp1['ho_pos']}")

    # -------------------------------------------------------------
    # EXPERIMENT 2: Feature Pre-Smoothing on Baseline
    # Tune feat_span on TRAIN only: try [12, 24, 48]
    # -------------------------------------------------------------
    print("\n[Exp 2] Testing Feature Pre-Smoothing on Baseline...")
    best_fspan = 24
    best_tr_s2 = -999.0
    # Evaluate on TRAIN periods (1-15) only
    for fspan in [12, 24, 48]:
        train_preds_cand = {}
        for item in ALL_PERIODS_DATA:
            if not item["is_train"]:
                continue
            m = FeatureSmoothedPredictor(span=300, feat_span=fspan)
            m.train(item["tr_feat"], item["tr_tgt"])
            train_preds_cand[item["period"]] = m.predict(item["va_feat"])
        # Temporary dict with empty holdout to check TRAIN net Sharpe
        dummy_all = {item["period"]: train_preds_cand.get(item["period"], baseline_preds[item["period"]]) for item in ALL_PERIODS_DATA}
        res_cand2 = evaluate_predictions(dummy_all, name=f"Exp 2: feat_span={fspan}")
        print(f"  Feature span {fspan}h -> TRAIN Net Sharpe: {res_cand2['tr_net_s']:+.4f} (TO: {res_cand2['tr_to']:.5f})")
        if res_cand2["tr_net_s"] > best_tr_s2:
            best_tr_s2 = res_cand2["tr_net_s"]
            best_fspan = fspan
            
    print(f"  TRAIN selected optimal feature span: {best_fspan}h (TRAIN Net Sharpe: {best_tr_s2:+.4f})")
    # Now evaluate chosen candidate on all periods (including HOLDOUT once)
    exp2_preds = {}
    for item in ALL_PERIODS_DATA:
        m = FeatureSmoothedPredictor(span=300, feat_span=best_fspan)
        m.train(item["tr_feat"], item["tr_tgt"])
        exp2_preds[item["period"]] = m.predict(item["va_feat"])
        
    res_exp2 = evaluate_predictions(exp2_preds, name=f"Exp 2: Baseline + Feature Smooth ({best_fspan}h)")
    row_exp2 = format_row(res_exp2, "2")
    rows_to_append.append(row_exp2)
    print(f"  HOLDOUT | Gross S: {res_exp2['ho_gross_s']:+.4f} | Net S: {res_exp2['ho_net_s']:+.4f} | IC: {res_exp2['ho_ic']:+.4f} | TO: {res_exp2['ho_to']:.5f} | Break-even: {res_exp2['ho_be_fee']:.2f} bps | Pos: {res_exp2['ho_pos']}")

    # -------------------------------------------------------------
    # EXPERIMENT 3: Periodic Signal Updates on Baseline
    # Tune update frequency N on TRAIN only: try [2, 4, 6, 8] hours
    # -------------------------------------------------------------
    print("\n[Exp 3] Testing Periodic Signal Updates on Baseline...")
    best_nhours = 4
    best_tr_s3 = -999.0
    for nhours in [2, 3, 4, 6, 8]:
        cand = apply_periodic_update(baseline_preds, nhours)
        res_cand3 = evaluate_predictions(cand, name=f"Exp 3: Update every {nhours}h")
        print(f"  Update every {nhours}h -> TRAIN Net Sharpe: {res_cand3['tr_net_s']:+.4f} (TO: {res_cand3['tr_to']:.5f})")
        if res_cand3["tr_net_s"] > best_tr_s3:
            best_tr_s3 = res_cand3["tr_net_s"]
            best_nhours = nhours
            
    print(f"  TRAIN selected optimal update frequency: every {best_nhours}h (TRAIN Net Sharpe: {best_tr_s3:+.4f})")
    exp3_preds = apply_periodic_update(baseline_preds, best_nhours)
    res_exp3 = evaluate_predictions(exp3_preds, name=f"Exp 3: Baseline + Update every {best_nhours}h")
    row_exp3 = format_row(res_exp3, "3")
    rows_to_append.append(row_exp3)
    print(f"  HOLDOUT | Gross S: {res_exp3['ho_gross_s']:+.4f} | Net S: {res_exp3['ho_net_s']:+.4f} | IC: {res_exp3['ho_ic']:+.4f} | TO: {res_exp3['ho_to']:.5f} | Break-even: {res_exp3['ho_be_fee']:.2f} bps | Pos: {res_exp3['ho_pos']}")

    # -------------------------------------------------------------
    # EXPERIMENT 4: Sign-Corrected True Direction Factor Basket
    # -------------------------------------------------------------
    print("\n[Exp 4] Testing Sign-Corrected Factor Basket (+F5, -F6, F5-F6, F_i-F6)...")
    exp4_preds = {}
    m4 = SignCorrectedAlphaPredictor(span=300)
    for item in ALL_PERIODS_DATA:
        exp4_preds[item["period"]] = m4.predict(item["va_feat"])
        
    res_exp4 = evaluate_predictions(exp4_preds, name="Exp 4: Sign-Corrected Factor Basket (span 300)")
    row_exp4 = format_row(res_exp4, "4")
    rows_to_append.append(row_exp4)
    print(f"  TRAIN   | Gross S: {res_exp4['tr_gross_s']:+.4f} | Net S: {res_exp4['tr_net_s']:+.4f} | IC: {res_exp4['tr_ic']:+.4f} | TO: {res_exp4['tr_to']:.5f} | Break-even: {res_exp4['tr_be_fee']:.2f} bps | Pos: {res_exp4['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp4['ho_gross_s']:+.4f} | Net S: {res_exp4['ho_net_s']:+.4f} | IC: {res_exp4['ho_ic']:+.4f} | TO: {res_exp4['ho_to']:.5f} | Break-even: {res_exp4['ho_be_fee']:.2f} bps | Pos: {res_exp4['ho_pos']}")

    # -------------------------------------------------------------
    # EXPERIMENT 5: Sign-Corrected Basket + Best Turnover Mechanism
    # -------------------------------------------------------------
    print("\n[Exp 5] Combining Sign-Corrected Basket with Best Turnover Control...")
    # Determine which turnover mechanism yielded highest TRAIN net Sharpe
    to_tr_scores = {
        "no_trade": evaluate_predictions(apply_no_trade_band(exp4_preds, best_thresh))["tr_net_s"],
        "periodic": evaluate_predictions(apply_periodic_update(exp4_preds, best_nhours))["tr_net_s"],
    }
    print(f"  Turnover comparison on Exp 4 (TRAIN): No-trade={to_tr_scores['no_trade']:+.4f}, Periodic={to_tr_scores['periodic']:+.4f}")
    if to_tr_scores["no_trade"] >= to_tr_scores["periodic"]:
        exp5_preds = apply_no_trade_band(exp4_preds, best_thresh)
        best_label = f"Exp 5: Sign-Corrected + No-trade ({best_thresh})"
    else:
        exp5_preds = apply_periodic_update(exp4_preds, best_nhours)
        best_label = f"Exp 5: Sign-Corrected + Periodic ({best_nhours}h)"

    res_exp5 = evaluate_predictions(exp5_preds, name=best_label)
    row_exp5 = format_row(res_exp5, "5")
    rows_to_append.append(row_exp5)
    print(f"  TRAIN   | Gross S: {res_exp5['tr_gross_s']:+.4f} | Net S: {res_exp5['tr_net_s']:+.4f} | IC: {res_exp5['tr_ic']:+.4f} | TO: {res_exp5['tr_to']:.5f} | Break-even: {res_exp5['tr_be_fee']:.2f} bps | Pos: {res_exp5['tr_pos']}")
    print(f"  HOLDOUT | Gross S: {res_exp5['ho_gross_s']:+.4f} | Net S: {res_exp5['ho_net_s']:+.4f} | IC: {res_exp5['ho_ic']:+.4f} | TO: {res_exp5['ho_to']:.5f} | Break-even: {res_exp5['ho_be_fee']:.2f} bps | Pos: {res_exp5['ho_pos']}")

    # Write all rows to experiments.md
    with open(EXPERIMENTS_FILE, "a", encoding="utf-8") as f:
        for r in rows_to_append:
            f.write(r + "\n")

    print("\n" + "=" * 80)
    print(f"ALL 5 EXPERIMENTS COMPLETED IN {time.time() - t0:.1f}s AND LOGGED TO experiments.md")
    print("=" * 80)

if __name__ == "__main__":
    main()
