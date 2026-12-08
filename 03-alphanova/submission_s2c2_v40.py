"""AlphaNova Season 2 Cycle 2 - Nemotron V40 (Pure v27 HGBR, span=480, hold_bars=16, deadband=0.18)."""

import warnings
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from predictor import Predictor

warnings.filterwarnings("ignore")


class NemotronS2C2V40Predictor(Predictor):
    """v40: Pure v27 HGBR at span=480, deadband=0.18, 16-bar hold."""

    def __init__(
        self,
        max_iter=150,
        max_leaf_nodes=16,
        min_samples_leaf=100,
        l2_regularization=0.50,
        max_bins=150,
        learning_rate=0.04,
        span=480,
        hold_bars=16,
        deadband=0.18,
    ):
        self.max_iter = max_iter
        self.max_leaf_nodes = max_leaf_nodes
        self.min_samples_leaf = min_samples_leaf
        self.l2_regularization = l2_regularization
        self.max_bins = max_bins
        self.learning_rate = learning_rate
        self.span = span
        self.hold_bars = hold_bars
        self.deadband = deadband
        self.model_ = None

    @staticmethod
    def _cs_standardize(df: pd.DataFrame) -> pd.DataFrame:
        m = df.mean(axis=1)
        s = df.std(axis=1).replace(0.0, 1.0)
        return df.sub(m, axis=0).div(s, axis=0).fillna(0.0)

    @staticmethod
    def _cs_rank(df: pd.DataFrame) -> pd.DataFrame:
        return (df.rank(axis=1, pct=True) - 0.5).fillna(0.0)

    def _build_features(self, features: pd.DataFrame):
        g = {i: features[f"Feature.{i}"].astype(float) for i in range(1, 7)}
        tickers = list(g[1].columns)
        index = g[1].index
        T, N = len(index), len(tickers)

        xs_list = []
        rk_list = []
        for i in range(1, 7):
            x = g[i].reindex(index=index, columns=tickers).fillna(0.0)
            xs_list.append(self._cs_standardize(x).values)
            rk_list.append(self._cs_rank(x).values)

        X_main = np.stack(xs_list, axis=-1).reshape(T * N, 6)
        X_rank = np.stack(rk_list, axis=-1).reshape(T * N, 6)
        X_diff = np.column_stack([X_main[:, i] - X_main[:, j] for i, j in combinations(range(6), 2)])
        X_sq = X_main ** 2
        X_abs = np.abs(X_main)
        X_int = np.column_stack([X_main[:, i] * X_main[:, j] for i, j in combinations(range(6), 2)])
        X_all = np.hstack([X_rank, X_diff, X_sq, X_abs, X_int])
        return X_all, tickers, index

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        X_all, tickers, index = self._build_features(features)
        y = target.reindex(index=index, columns=tickers).values.reshape(-1)
        ok = np.isfinite(y)

        self.model_ = HistGradientBoostingRegressor(
            max_iter=self.max_iter,
            max_leaf_nodes=self.max_leaf_nodes,
            min_samples_leaf=self.min_samples_leaf,
            l2_regularization=self.l2_regularization,
            max_bins=self.max_bins,
            learning_rate=self.learning_rate,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=25,
            random_state=42,
        )
        self.model_.fit(X_all[ok], y[ok])

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        assert self.model_ is not None, "Must call train() before predict()"
        X_all, tickers, index = self._build_features(features)
        raw = self.model_.predict(X_all)

        pred = pd.DataFrame(raw.reshape(len(index), len(tickers)), index=index, columns=tickers)
        pred = pred.ewm(span=self.span, min_periods=1).mean()
        exp_mean = pred.expanding(min_periods=1).mean()
        vals = exp_mean.values
        lag_mean = np.zeros_like(vals)
        if len(vals) > 1:
            lag_mean[1:] = vals[:-1]
        pred = pred - pd.DataFrame(lag_mean, index=index, columns=tickers)
        pred = pred.sub(pred.mean(axis=1), axis=0)

        s = pred.std(axis=1).replace(0.0, 1.0)
        p_norm = np.tanh(pred.div(s, axis=0))
        p_db = (np.sign(p_norm) * np.maximum(np.abs(p_norm) - self.deadband, 0.0)).values

        T, N = p_db.shape
        out = np.zeros_like(p_db)
        prev = p_db[0].copy()
        out[0] = prev - prev.mean()
        for t in range(1, T):
            if t % self.hold_bars == 0:
                prev = p_db[t].copy()
            out[t] = prev - prev.mean()

        return pd.DataFrame(out, index=index, columns=tickers).fillna(0.0)
