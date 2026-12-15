"""AlphaNova Season 2 Cycle 2 — Final from-scratch submission.

Built without Antigravity. All logic inside the Predictor subclass.

Strategy:
1. Contemporaneous cross-sectional rank features (Feature.1..6 + pairwise spreads)
2. Ridge regression with strong regularization (alpha=5000) trained on full period
3. EWM smoothing (span=1000) for turnover control — 5 bps cost drags Sharpe hard
4. Causal static tilt removal (expanding mean of own past predictions)
5. Cross-sectional de-meaning (mandatory — every row sums to zero)
6. Small deadband + step cap to suppress churn

All logic lives inside the class. No module-level helper functions or
executable code outside imports and permitted config calls.
"""

import warnings

import numpy as np
import pandas as pd
from itertools import combinations
from sklearn.linear_model import Ridge

from predictor import Predictor

warnings.filterwarnings("ignore")


class FinalAlphaPredictor(Predictor):
    """Final AlphaNova predictor — from scratch, no Antigravity."""

    def __init__(self):
        self.model_ = None
        self.tickers_ = None
        self.index_ = None
        self.span = 1000
        self.deadband = 0.10
        self.max_step = 0.005

    # ---------------------------------------------------------------
    # Feature engineering — contemporaneous cross-sectional only
    # ---------------------------------------------------------------
    @staticmethod
    def _cs_rank(df: pd.DataFrame) -> pd.DataFrame:
        """Cross-sectional rank per row, normalized to [-1, 1]."""
        r = df.rank(axis=1)
        n = df.notna().sum(axis=1).values.reshape(-1, 1)
        return (r - 0.5 * (n + 1)) / (0.5 * np.maximum(n - 1, 1))

    def _build_blocks(self, features: pd.DataFrame):
        """Build contemporaneous cross-sectional feature blocks.

        Returns:
            blocks: dict of (T, N) DataFrames sharing ticker order
            tickers: list of ticker column names
            index: row index
        """
        g = {i: features[f"Feature.{i}"].astype(float) for i in range(1, 7)}
        tickers = list(g[1].columns)
        index = g[1].index

        blocks = {}
        # Raw cross-sectional ranks of each feature (6 blocks)
        for i in range(1, 7):
            blocks[f"f{i}"] = self._cs_rank(
                g[i].reindex(index=index, columns=tickers).fillna(0.0)
            )

        # Pairwise relative-value spreads (15 blocks)
        for i, j in combinations(range(1, 7), 2):
            blocks[f"s{i}_{j}"] = self._cs_rank(
                g[i].reindex(index=index, columns=tickers).fillna(0.0)
                - g[j].reindex(index=index, columns=tickers).fillna(0.0)
            )

        return blocks, tickers, index

    def _design_matrix(self, blocks: dict, tickers: list) -> np.ndarray:
        """Flatten all blocks into a (T*N, K) design matrix."""
        cols = []
        for name in sorted(blocks.keys()):
            cols.append(blocks[name][tickers].values.reshape(-1, 1))
        return np.hstack(cols)

    # ---------------------------------------------------------------
    # Train — full period, as production does
    # ---------------------------------------------------------------
    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        blocks, tickers, index = self._build_blocks(features)
        self.tickers_ = tickers
        self.index_ = index

        X = self._design_matrix(blocks, tickers)
        y = target.reindex(index=index, columns=tickers).values.reshape(-1)

        ok = np.isfinite(y) & np.isfinite(X).all(axis=1)

        # Strong ridge on contemporaneous cross-sectional features
        self.model_ = Ridge(alpha=5000.0, fit_intercept=False, solver="cholesky")
        self.model_.fit(X[ok], y[ok])

    # ---------------------------------------------------------------
    # Predict — causal post-processing for turnover control
    # ---------------------------------------------------------------
    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        assert self.model_ is not None, "Must call train() before predict()"

        blocks, tickers, index = self._build_blocks(features)
        X = self._design_matrix(blocks, tickers)

        raw = self.model_.predict(X)

        pred = pd.DataFrame(
            raw.reshape(len(index), len(tickers)), index=index, columns=tickers
        )

        # ---- Causal post-processing ----
        # 1. Exponential smoothing for turnover control (5 bp cost)
        pred = pred.ewm(span=self.span, min_periods=1).mean()

        # 2. Causal static tilt removal — expanding mean of own past predictions
        vals = pred.values
        lag_mean = np.zeros_like(vals)
        if len(vals) > 1:
            lag_mean[1:] = vals[:-1]
        pred = pred - pd.DataFrame(lag_mean, index=index, columns=tickers)

        # 3. Cross-sectional de-meaning (mandatory — every row sums to zero)
        pred = pred.sub(pred.mean(axis=1), axis=0)

        # 4. Deadband + step cap for turnover control
        s = pred.std(axis=1).replace(0.0, 1.0)
        p_norm = np.tanh(pred.div(s, axis=0))
        p_db = (
            np.sign(p_norm)
            * np.maximum(np.abs(p_norm) - self.deadband, 0.0)
        ).values

        T, N = p_db.shape
        out = np.zeros_like(p_db)
        prev = p_db[0].copy()
        out[0] = prev - prev.mean()
        for t in range(1, T):
            delta = np.clip(p_db[t] - prev, -self.max_step, self.max_step)
            prev = prev + delta
            out[t] = prev - prev.mean()

        return pd.DataFrame(out, index=index, columns=tickers).fillna(0.0)


if __name__ == "__main__":
    predictor = FinalAlphaPredictor()
    print("FinalAlphaPredictor instantiated OK")
