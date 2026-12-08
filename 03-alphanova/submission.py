"""AlphaNova Season 2 Cycle 2 - Nemotron V49 Regularized HGBR + v45 Ortho-Ridge + Step-Cap 0.006."""

import warnings
from itertools import combinations
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from predictor import Predictor

warnings.filterwarnings("ignore")


class NemotronS2C2V49Predictor(Predictor):
    """v49: 0.70*Reg-HGBR(max_leaf=12, min_leaf=120, l2=1.0) + 0.30*v45_OrthoRidge at span=360 + max_step=0.006."""

    def __init__(
        self,
        hgb_weight=0.70,
        ridge_weight=0.30,
        alpha_main=100.0,
        alpha_nl=300.0,
        nl_weight=2.0,
        span=360,
        deadband=0.18,
        max_step=0.006,
    ):
        self.hgb_weight = hgb_weight
        self.ridge_weight = ridge_weight
        self.alpha_main = alpha_main
        self.alpha_nl = alpha_nl
        self.nl_weight = nl_weight
        self.span = span
        self.deadband = deadband
        self.max_step = max_step
        self.main_ = None
        self.nl_main_coef_ = None
        self.nl_ = None
        self.nl_mean_ = None
        self.nl_std_ = None
        self.hgb_ = None

    @staticmethod
    def _cs_standardize(df: pd.DataFrame) -> pd.DataFrame:
        m = df.mean(axis=1)
        s = df.std(axis=1).replace(0.0, 1.0)
        return df.sub(m, axis=0).div(s, axis=0).fillna(0.0)

    @staticmethod
    def _cs_rank(df: pd.DataFrame) -> np.ndarray:
        arr = df.values
        n = arr.shape[1]
        return (np.argsort(np.argsort(arr, axis=1), axis=1) + 0.5) / n - 0.5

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
            rk_list.append(self._cs_rank(x))

        X_main = np.stack(xs_list, axis=-1).reshape(T * N, 6)
        X_rank = np.stack(rk_list, axis=-1).reshape(T * N, 6)
        X_diff = np.column_stack([X_main[:, i] - X_main[:, j] for i, j in combinations(range(6), 2)])
        X_sq = X_main ** 2
        X_abs = np.abs(X_main)
        X_int = np.column_stack([X_main[:, i] * X_main[:, j] for i, j in combinations(range(6), 2)])
        X_nl = np.hstack([X_rank, X_diff, X_sq, X_abs, X_int])
        return X_main, X_nl, tickers, index

    def train(self, features: pd.DataFrame, target: pd.DataFrame) -> None:
        X_main, X_nl, tickers, index = self._build_features(features)
        y = target.reindex(index=index, columns=tickers).values.reshape(-1)
        ok = np.isfinite(y)

        X_m = X_main[ok]
        y_ok = y[ok]

        self.main_ = Ridge(alpha=self.alpha_main, fit_intercept=False, solver="cholesky")
        self.main_.fit(X_m, y_ok)
        res = y_ok - self.main_.predict(X_m)

        X_n = X_nl[ok]
        self.nl_mean_ = X_n.mean(axis=0)
        self.nl_std_ = np.where(X_n.std(axis=0) < 1e-8, 1.0, X_n.std(axis=0))
        X_n_s = (X_n - self.nl_mean_) / self.nl_std_

        ortho_fit = Ridge(alpha=10.0, fit_intercept=False, solver="cholesky")
        ortho_fit.fit(X_m, X_n_s)
        self.nl_main_coef_ = ortho_fit.coef_.T
        X_n_ortho = X_n_s - X_m @ self.nl_main_coef_

        self.nl_ = Ridge(alpha=self.alpha_nl, fit_intercept=False, solver="cholesky")
        self.nl_.fit(X_n_ortho, res)

        self.hgb_ = HistGradientBoostingRegressor(
            max_iter=150,
            max_leaf_nodes=12,
            min_samples_leaf=120,
            l2_regularization=1.0,
            max_bins=150,
            learning_rate=0.04,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=25,
            random_state=42,
        )
        self.hgb_.fit(X_nl[ok], y_ok)

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        assert self.hgb_ is not None, "Must call train() before predict()"
        X_main, X_nl, tickers, index = self._build_features(features)
        X_n_s = (X_nl - self.nl_mean_) / self.nl_std_
        X_n_ortho = X_n_s - X_main @ self.nl_main_coef_

        ridge_pred = self.main_.predict(X_main) + self.nl_weight * self.nl_.predict(X_n_ortho)
        hgb_pred = self.hgb_.predict(X_nl)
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
            delta = np.clip(p_db[t] - prev, -self.max_step, self.max_step)
            prev = prev + delta
            out[t] = prev - prev.mean()

        return pd.DataFrame(out, index=index, columns=tickers).fillna(0.0)
