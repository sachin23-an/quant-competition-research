"""AlphaNova Season 2 Cycle 2 - Nemotron V35 (0.80*v27_HGBR + 0.20*v5_OrthoRidge, span=480, 16-bar hold)."""

import warnings
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from predictor import Predictor

warnings.filterwarnings("ignore")


class NemotronS2C2V35Predictor(Predictor):
    """v35: 0.80*HGBR(v27 features) + 0.20*Ortho-Ridge(v5) at span=480 with causal 16-bar rebalance hold."""

    def __init__(
        self,
        hgb_weight=0.80,
        ridge_weight=0.20,
        alpha_main=100.0,
        alpha_int=60.0,
        int_weight=2.5,
        span=480,
        hold_bars=16,
        deadband=0.15,
    ):
        self.hgb_weight = hgb_weight
        self.ridge_weight = ridge_weight
        self.alpha_main = alpha_main
        self.alpha_int = alpha_int
        self.int_weight = int_weight
        self.span = span
        self.hold_bars = hold_bars
        self.deadband = deadband
        self.main_ = None
        self.int_main_coef_ = None
        self.int_ = None
        self.int_mean_ = None
        self.int_std_ = None
        self.hgb_ = None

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
        return X_main, X_int, X_all, tickers, index

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        X_main, X_int, X_all, tickers, index = self._build_features(features)
        y = target.reindex(index=index, columns=tickers).values.reshape(-1)
        ok = np.isfinite(y)

        X_m = X_main[ok]
        y_ok = y[ok]

        self.main_ = Ridge(alpha=self.alpha_main, fit_intercept=False)
        self.main_.fit(X_m, y_ok)
        res1 = y_ok - self.main_.predict(X_m)

        X_i = X_int[ok]
        self.int_mean_ = X_i.mean(axis=0)
        self.int_std_ = np.where(X_i.std(axis=0) < 1e-8, 1.0, X_i.std(axis=0))
        X_i_s = (X_i - self.int_mean_) / self.int_std_

        ortho_fit = Ridge(alpha=10.0, fit_intercept=False)
        ortho_fit.fit(X_m, X_i_s)
        self.int_main_coef_ = ortho_fit.coef_.T
        X_i_ortho = X_i_s - X_m @ self.int_main_coef_

        self.int_ = Ridge(alpha=self.alpha_int, fit_intercept=False)
        self.int_.fit(X_i_ortho, res1)

        self.hgb_ = HistGradientBoostingRegressor(
            max_iter=150,
            max_leaf_nodes=16,
            min_samples_leaf=100,
            l2_regularization=0.50,
            max_bins=150,
            learning_rate=0.04,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=25,
            random_state=42,
        )
        self.hgb_.fit(X_all[ok], y_ok)

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        assert self.hgb_ is not None, "Must call train() before predict()"
        X_main, X_int, X_all, tickers, index = self._build_features(features)
        X_i_s = (X_int - self.int_mean_) / self.int_std_
        X_i_ortho = X_i_s - X_main @ self.int_main_coef_

        ridge_pred = self.main_.predict(X_main) + self.int_weight * self.int_.predict(X_i_ortho)
        hgb_pred = self.hgb_.predict(X_all)
        raw = self.hgb_weight * hgb_pred + self.ridge_weight * ridge_pred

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
