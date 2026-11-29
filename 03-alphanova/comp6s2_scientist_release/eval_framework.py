"""
AlphaNova Season 2 Scientific Experiment Runner
Evaluates models on TRAIN (periods 1-15) and HOLDOUT (periods 16-31).
Uses cached data from scratch/cached_walkforward_data.pkl.
"""

import sys
import pickle
import time
from pathlib import Path
import numpy as np
import pandas as pd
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

def evaluate_model(predictor_builder, name="Model", apply_post_process=None):
    """
    Evaluates a predictor across all 31 periods.
    Splits strictly into TRAIN (1-15) and HOLDOUT (16-31).
    """
    train_gross_pnl, train_net_pnl, train_turnover, train_ics = [], [], [], []
    holdout_gross_pnl, holdout_net_pnl, holdout_turnover, holdout_ics = [], [], [], []
    
    train_pos_periods = 0
    holdout_pos_periods = 0

    for item in ALL_PERIODS_DATA:
        p_id = item["period"]
        is_train = item["is_train"]
        
        tr_f, tr_y = item["tr_feat"], item["tr_tgt"]
        va_f, va_r, va_y = item["va_feat"], item["va_ret"], item["va_tgt"]
        tickers = list(va_r.columns)
        
        # Instantiate and train model
        model = predictor_builder()
        model.train(tr_f, tr_y)
        
        # Generate predictions
        preds = model.predict(va_f)
        
        # Optional post-processing hook (no-trade band, periodic updates, etc.)
        if apply_post_process is not None:
            preds = apply_post_process(preds)
            
        # Ensure de-meaning and NaN filling
        preds = preds.sub(preds.mean(axis=1), axis=0).fillna(0.0)
        
        # Compute Gross PnL
        gross_pnl = (preds.shift(1).ffill() * va_r).sum(axis=1)
        gross_pnl.iloc[0] = 0.0
        
        # Compute Turnover (L1 delta of held positions)
        to = preds.shift(1).fillna(0.0).diff().abs().sum(axis=1)
        to.iloc[0] = 0.0
        
        # Compute Net PnL (after 5 bps)
        net_pnl = gross_pnl - FEE_RATE * to
        net_pnl.iloc[0] = 0.0
        
        # Compute Period IC
        r_p = preds.values - preds.values.mean(axis=1, keepdims=True)
        r_y = va_y[tickers].values - va_y[tickers].values.mean(axis=1, keepdims=True)
        norm_p = np.sqrt((r_p**2).sum(axis=1))
        norm_y = np.sqrt((r_y**2).sum(axis=1))
        dot = (r_p * r_y).sum(axis=1)
        valid = (norm_p > 1e-8) & (norm_y > 1e-8)
        row_ics = np.where(valid, dot / (norm_p * norm_y + 1e-12), np.nan)
        mean_p_ic = float(np.nanmean(row_ics))
        
        period_sharpe = float(net_pnl.mean() / net_pnl.std()) if net_pnl.std() > 0 else 0.0
        
        if is_train:
            train_gross_pnl.append(gross_pnl)
            train_net_pnl.append(net_pnl)
            train_turnover.append(to)
            train_ics.append(mean_p_ic)
            if period_sharpe > 0:
                train_pos_periods += 1
        else:
            holdout_gross_pnl.append(gross_pnl)
            holdout_net_pnl.append(net_pnl)
            holdout_turnover.append(to)
            holdout_ics.append(mean_p_ic)
            if period_sharpe > 0:
                holdout_pos_periods += 1

    # Concatenate series
    tr_g = pd.concat(train_gross_pnl)
    tr_n = pd.concat(train_net_pnl)
    tr_to = pd.concat(train_turnover)
    
    ho_g = pd.concat(holdout_gross_pnl)
    ho_n = pd.concat(holdout_net_pnl)
    ho_to = pd.concat(holdout_turnover)
    
    tr_gross_s = float(tr_g.mean() / tr_g.std()) if tr_g.std() > 0 else 0.0
    tr_net_s = float(tr_n.mean() / tr_n.std()) if tr_n.std() > 0 else 0.0
    tr_mean_ic = float(np.mean(train_ics))
    tr_mean_to = float(tr_to.mean())
    tr_be_fee = float((tr_g.mean() / tr_to.mean()) * 10000.0) if tr_to.mean() > 0 else 0.0
    
    ho_gross_s = float(ho_g.mean() / ho_g.std()) if ho_g.std() > 0 else 0.0
    ho_net_s = float(ho_n.mean() / ho_n.std()) if ho_n.std() > 0 else 0.0
    ho_mean_ic = float(np.mean(holdout_ics))
    ho_mean_to = float(ho_to.mean())
    ho_be_fee = float((ho_g.mean() / ho_to.mean()) * 10000.0) if ho_to.mean() > 0 else 0.0
    
    res = {
        "name": name,
        "tr_gross_s": tr_gross_s,
        "tr_net_s": tr_net_s,
        "tr_ic": tr_mean_ic,
        "tr_to": tr_mean_to,
        "tr_be_fee": tr_be_fee,
        "tr_pos": f"{train_pos_periods}/15",
        "ho_gross_s": ho_gross_s,
        "ho_net_s": ho_net_s,
        "ho_ic": ho_mean_ic,
        "ho_to": ho_mean_to,
        "ho_be_fee": ho_be_fee,
        "ho_pos": f"{holdout_pos_periods}/16",
    }
    return res

def format_row(r, exp_id):
    return (
        f"| {exp_id} | {r['name']} | "
        f"{r['tr_gross_s']:+.4f} | {r['tr_net_s']:+.4f} | {r['tr_ic']:+.4f} | {r['tr_to']:.5f} | {r['tr_be_fee']:.2f} | {r['tr_pos']} | "
        f"{r['ho_gross_s']:+.4f} | {r['ho_net_s']:+.4f} | {r['ho_ic']:+.4f} | {r['ho_to']:.5f} | {r['ho_be_fee']:.2f} | {r['ho_pos']} |"
    )

if __name__ == "__main__":
    print("Runner initialized successfully.")
