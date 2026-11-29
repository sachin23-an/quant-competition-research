"""
Bi-weekly Cross-Sectional Signal Forecasting — Season 2
AlphaNova Competition Submission: Ticket A
Specification: signal_def684e1 pipeline with w_t = 0.97*w_{t-1} + 0.03*w*_t on final positions, then de-mean.
Author: Sachin Kumar (sachin23-an)
"""

import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
import xgboost as xgb
from predictor import Predictor

warnings.filterwarnings("ignore")


class DualModelSmoothedPredictor(Predictor):
    """
    AlphaNova Season 2 Predictor: Ticket A
    Dual Ridge + XGBoost (signal_def684e1) with 0.97 soft-banding.
    """

    def __init__(self, span: int = 300, alpha_decay: float = 0.97):
        self.span = span
        self.alpha_decay = alpha_decay
        self.ridge = None
        self.bst = None
        self.tickers = None

    @staticmethod
    def _csrank(df: pd.DataFrame) -> pd.DataFrame:
        """Cross-sectional rank normalized to [-1, 1], NaN-aware per row."""
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def _get_blocks(self, features: pd.DataFrame):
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

    def _get_design(self, features: pd.DataFrame):
        b = self._get_blocks(features)
        tickers = list(b[next(iter(b))].columns)
        X = np.hstack([d[tickers].values.reshape(-1, 1) for d in b.values()])
        return X, tickers, b[next(iter(b))].index

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        X_tr, tickers, _ = self._get_design(features)
        self.tickers = tickers
        y_tr = target[tickers].values.reshape(-1)
        ok = np.isfinite(y_tr) & np.isfinite(X_tr).all(axis=1)

        # Ridge alpha=800
        self.ridge = Ridge(alpha=800.0, fit_intercept=False)
        self.ridge.fit(X_tr[ok], y_tr[ok])

        # XGBoost
        xgb_params = {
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
        dtrain = xgb.DMatrix(X_tr[ok], label=y_tr[ok])
        self.bst = xgb.train(xgb_params, dtrain, num_boost_round=35)

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        X_va, tickers, idx_va = self._get_design(features)
        X_va_clean = np.nan_to_num(X_va)
        dval = xgb.DMatrix(X_va_clean)

        p_ridge = self.ridge.predict(X_va_clean)
        p_xgb = self.bst.predict(dval)

        # signal_def684e1 core: 0.50*Ridge + 0.50*XGBoost
        raw = 0.50 * p_ridge + 0.50 * p_xgb
        df = pd.DataFrame(raw.reshape(-1, len(tickers)), index=idx_va, columns=tickers)
        
        # Span 300 EWM smoothing
        df = df.ewm(span=self.span, min_periods=1).mean()
        
        # Tilt subtraction
        df = (df - df.shift(1).expanding(min_periods=1).mean()).fillna(0.0)
        
        # De-mean w*_t
        w_star = df.sub(df.mean(axis=1), axis=0).fillna(0.0)
        
        # Recursive soft-band: w_t = 0.97*w_{t-1} + 0.03*w*_t
        vals = w_star.values
        smoothed = np.zeros_like(vals)
        smoothed[0] = vals[0]
        for t in range(1, len(vals)):
            smoothed[t] = self.alpha_decay * smoothed[t - 1] + (1.0 - self.alpha_decay) * vals[t]
        
        res = pd.DataFrame(smoothed, index=idx_va, columns=tickers)
        
        # Cross-sectional zero-beta de-meaning
        res = res.sub(res.mean(axis=1), axis=0).fillna(0.0)
        
        return res[self.tickers]
