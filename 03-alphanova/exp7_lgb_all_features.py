"""AlphaNova Season 2 Cycle 2 — Experiment 7: LightGBM on All Features + Spreads Predicting Target.

HYPOTHESIS: LightGBM captures nonlinear relationships in the target that
Ridge misses. Live scoring may differ from walk-forward validation.

All logic inside Predictor class. LightGBM — moderate overfitting risk
mitigated by shallow trees and strong regularization.
"""

import warnings

import numpy as np
import pandas as pd
from itertools import combinations
from sklearn.ensemble import HistGradientBoostingRegressor

from predictor import Predictor

warnings.filterwarnings("ignore")


class Exp7LgbAllFeaturesPredictor(Predictor):
    """LightGBM: all 6 feature ranks + 15 spreads -> target."""

    def __init__(self):
        self.model_ = None
        self.tickers_ = None
        self.index_ = None
        self.span = 300
        self.deadband = 0.05
        self.max_step = 0.005

    @staticmethod
    def _cs_rank(df: pd.DataFrame) -> pd.DataFrame:
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        g = {i: features[f"Feature.{i}"].astype(float) for i in range(1, 7)}
        self.tickers_ = list(g[1].columns)
        self.index_ = g[1].index

        blocks = []
        for i in range(1, 7):
            fi = g[i].reindex(index=self.index_, columns=self.tickers_).fillna(0.0)
            blocks.append(self._cs_rank(fi).values.reshape(-1, 1))
        for i, j in combinations(range(1, 7), 2):
            fi = g[i].reindex(index=self.index_, columns=self.tickers_).fillna(0.0)
            fj = g[j].reindex(index=self.index_, columns=self.tickers_).fillna(0.0)
            blocks.append(self._cs_rank(fi - fj).values.reshape(-1, 1))
        X = np.hstack(blocks)

        y = target.reindex(index=self.index_, columns=self.tickers_).values.reshape(-1)
        ok = np.isfinite(y) & np.isfinite(X).all(axis=1)

        self.model_ = HistGradientBoostingRegressor(
            max_iter=200,
            max_leaf_nodes=8,
            min_samples_leaf=100,
            l2_regularization=1.0,
            learning_rate=0.05,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=20,
            random_state=42,
        )
        self.model_.fit(X[ok], y[ok])

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        assert self.model_ is not None, "Must call train() before predict()"

        g = {i: features[f"Feature.{i}"].astype(float) for i in range(1, 7)}
        blocks = []
        for i in range(1, 7):
            fi = g[i].reindex(index=features.index, columns=self.tickers_).fillna(0.0)
            blocks.append(self._cs_rank(fi).values.reshape(-1, 1))
        for i, j in combinations(range(1, 7), 2):
            fi = g[i].reindex(index=features.index, columns=self.tickers_).fillna(0.0)
            fj = g[j].reindex(index=features.index, columns=self.tickers_).fillna(0.0)
            blocks.append(self._cs_rank(fi - fj).values.reshape(-1, 1))
        X = np.hstack(blocks)

        raw = self.model_.predict(X)
        pred = pd.DataFrame(
            raw.reshape(len(features.index), len(self.tickers_)),
            index=features.index, columns=self.tickers_,
        )

        pred = pred.ewm(span=self.span, min_periods=1).mean()

        expanding_mean = pd.DataFrame(
            pred.values, index=features.index, columns=self.tickers_
        ).expanding(min_periods=1).mean().shift(1).fillna(0.0).values
        pred = pred - pd.DataFrame(expanding_mean, index=features.index, columns=self.tickers_)

        pred = pred.sub(pred.mean(axis=1), axis=0)

        s = pred.std(axis=1).replace(0.0, 1.0)
        p_norm = np.tanh(pred.div(s, axis=0))
        p_db = (np.sign(p_norm) * np.maximum(np.abs(p_norm) - self.deadband, 0.0)).values

        T, N = p_db.shape
        out = np.zeros_like(p_db)
        prev = p_db[0].copy()
        out[0] = prev - prev.mean()
        for t in range(1, T):
            delta = np.clip(p_db[t] - prev, -self.max_step, self.max_step)
            prev = prev + delta
            out[t] = prev - prev.mean()

        return pd.DataFrame(out, index=features.index, columns=self.tickers_).fillna(0.0)


if __name__ == "__main__":
    predictor = Exp7LgbAllFeaturesPredictor()
    print("Exp7LgbAllFeaturesPredictor instantiated OK")
