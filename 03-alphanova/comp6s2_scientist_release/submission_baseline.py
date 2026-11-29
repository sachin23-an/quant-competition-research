"""
Bi-weekly Cross-Sectional Signal Forecasting — Season 2
AlphaNova Competition: signal_def684e1 (Baseline)
Dual Ridge + XGBoost (span 300) without extra smoothing.
"""

import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
import xgboost as xgb
from predictor import Predictor

warnings.filterwarnings("ignore")


class DualModelBaselinePredictor(Predictor):
    """
    AlphaNova Season 2 Predictor: Baseline signal_def684e1
    """

    def __init__(self, span: int = 300):
        self.span = span
        self.ridge = None
        self.bst = None
        self.tickers = None

    @staticmethod
    def _csrank(df: pd.DataFrame) -> pd.DataFrame:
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

        self.ridge = Ridge(alpha=800.0, fit_intercept=False)
        self.ridge.fit(X_tr[ok], y_tr[ok])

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

        raw = 0.50 * p_ridge + 0.50 * p_xgb
        df = pd.DataFrame(raw.reshape(-1, len(tickers)), index=idx_va, columns=tickers)
        df = df.ewm(span=self.span, min_periods=1).mean()
        df = (df - df.shift(1).expanding(min_periods=1).mean()).fillna(0.0)
        res = df.sub(df.mean(axis=1), axis=0).fillna(0.0)
        return res[self.tickers]
