"""
AlphaNova Season 2 Cycle 1 — Rigorous Scientific Evaluation Harness
Pre-caches features and returns for all 31 periods once to disk.
TRAIN: periods 001-015 (15 periods)
HOLDOUT: periods 016-031 (16 periods)
"""

import os
import sys
import pickle
import time
from pathlib import Path
import numpy as np
import pandas as pd

SCRIPT_DIR = Path("D:/Projects/Quant/quant-competition-research/03-alphanova/comp6s2_scientist_release")
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from data_loader import list_periods, load_period
from walkforward import compute_val_rows
from evaluation import TRANSACTION_COST

DATA_DIR = SCRIPT_DIR / "data" / "train"
UNIVERSE = "small"
SCRATCH_DIR = Path(r"C:\Users\Sachin\.gemini\antigravity\brain\52691b8b-f7c0-4a9b-bdb9-ffdba1143ce2\scratch")
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
CACHE_FILE = SCRATCH_DIR / "cached_walkforward_data.pkl"

def build_cache():
    if CACHE_FILE.exists():
        print(f"[Cache] Loading existing cache from {CACHE_FILE}...")
        with open(CACHE_FILE, "rb") as f:
            return pickle.load(f)

    print(f"[Cache] Building persistent cache from {DATA_DIR}...")
    periods = list_periods(str(DATA_DIR), UNIVERSE)
    data_list = []
    t0 = time.time()
    for idx, p in enumerate(periods):
        d = load_period(p, str(DATA_DIR), UNIVERSE)
        n_total = len(d["features"])
        n_val = compute_val_rows(n_total)
        n_train = n_total - n_val

        tr_feat = d["features"].iloc[:n_train].copy()
        tr_tgt = d["target"].iloc[:n_train].copy()
        va_feat = d["features"].iloc[n_train:].copy()
        va_ret = d["returns"].iloc[n_train:].copy()
        va_tgt = d["target"].iloc[n_train:].copy()

        data_list.append({
            "period": p,
            "period_idx": idx + 1,
            "is_train": idx < 15,  # 0..14 -> periods 1-15
            "n_train": n_train,
            "n_val": n_val,
            "tr_feat": tr_feat,
            "tr_tgt": tr_tgt,
            "va_feat": va_feat,
            "va_ret": va_ret,
            "va_tgt": va_tgt,
        })
        print(f"  Cached period {p} ({idx+1}/31) [n_train={n_train}, n_val={n_val}]")

    with open(CACHE_FILE, "wb") as f:
        pickle.dump(data_list, f)
    print(f"[Cache] Successfully saved {len(data_list)} periods to {CACHE_FILE} in {time.time()-t0:.1f}s.")
    return data_list

if __name__ == "__main__":
    build_cache()
