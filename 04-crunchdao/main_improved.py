"""
CrunchDAO DataCrunch #2 — Improved submission for sachin23an (v3)

Fixes from v2 (which failed with ArrowMemoryError on 16GB RAM laptop):
- Memory-efficient: loads only selected feature columns, avoids full X_train duplication
- Train/inference consistent: same feature selection + neutralization applied in both
- Meta-learner: simple fixed-weight blend (no in-sample Ridge fit)
- Lightweight neutralization: single OLS against top features only (not 200x200 matrix)
- Causal, position-independent predict() — safe for ROW_MASK_DETECTED / overfitting gate

Computation limits: train() < 4 min CPU, predict() < 60 s/call, memory < 4 GB peak.
"""

import gc
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, LinearRegression
import lightgbm as lgb


def get_model_path(model_directory_path: str):
    return os.path.join(model_directory_path, "model.joblib")


def get_feature_columns(X: pd.DataFrame):
    return [c for c in X.columns if c.startswith("Feature_")]


def _per_moon_zscore(values: np.ndarray, moons: np.ndarray) -> np.ndarray:
    """Cross-sectional z-score within each moon (memory-efficient)."""
    df = pd.DataFrame({"v": values, "m": moons})
    grouped = df.groupby("m")["v"].transform(
        lambda s: (s - s.mean()) / (s.std() + 1e-6)
    )
    return grouped.values.astype(np.float32)


def _select_top_features(X_df: pd.DataFrame, y: np.ndarray, top_k: int = 100) -> list:
    """Select top-K features by |mean cross-sectional IC| using the DataFrame directly
    to avoid converting the full matrix to numpy first."""
    feature_cols = [c for c in X_df.columns if c.startswith("Feature_")]
    ic_scores = []
    for c in feature_cols:
        ic = np.corrcoef(X_df[c].values.astype(np.float64), y)[0, 1]
        ic_scores.append(abs(ic) if np.isfinite(ic) else 0.0)
    ic_scores = np.array(ic_scores)
    top_idx = np.argsort(ic_scores)[-top_k:]
    return [feature_cols[i] for i in top_idx]


def _neutralize_light(X: np.ndarray, ref_cols: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Lightweight neutralization: residualize X against a small set of reference
    features (top features by IC) via one OLS fit. Returns (X_neut, coef_matrix)."""
    if ref_cols.shape[1] == 0:
        return X, np.zeros((0, X.shape[1]), dtype=np.float32)
    reg = LinearRegression(fit_intercept=False)
    reg.fit(ref_cols, X)
    coef = reg.coef_.T.astype(np.float32)
    return X - ref_cols @ coef, coef


def train(
    X_train: pd.DataFrame,
    y_train: pd.DataFrame,
    model_directory_path: str,
) -> None:
    print(f"train() called: X_train shape={X_train.shape}, y_train shape={y_train.shape}")

    # Use up to the most recent 500 moons (same as current main.py — proven stable)
    feature_cols_all = get_feature_columns(X_train)
    unique_moons = sorted(X_train["moon"].unique())
    use_moons = unique_moons[-500:] if len(unique_moons) > 500 else unique_moons
    mask = X_train["moon"].isin(use_moons).values

    moons_tr = X_train.loc[mask, "moon"].values

    y_raw = y_train.loc[mask, "target"].values.astype(np.float32)
    y_tr_s = _per_moon_zscore(y_raw, moons_tr)
    y_tr_s = np.where(np.isfinite(y_tr_s), y_tr_s, np.float32(0.0))

    # ---- Step 1: Feature selection — top 100 by |IC| (DataFrame-level, low memory) ----
    sel_cols = _select_top_features(X_train.loc[mask, feature_cols_all], y_tr_s, top_k=100)
    ref_cols = sel_cols[:10]
    X_tr_sel = X_train.loc[mask, sel_cols].to_numpy(dtype=np.float32, copy=True)
    X_tr_sel = np.where(np.isfinite(X_tr_sel), X_tr_sel, np.float32(0.0))
    X_tr_ref = X_tr_sel[:, :10]
    print(f"Selected {len(sel_cols)} features by |IC|")

    # ---- Step 2: Light neutralization — residualize against top 10 reference features ----
    X_tr_neut, neut_coef = _neutralize_light(X_tr_sel, X_tr_ref)
    X_tr_neut = np.where(np.isfinite(X_tr_neut), X_tr_neut, np.float32(0.0))

    # ---- Step 3: Base models ----
    # Model 1: Heavy L2 Ridge
    ridge_model = Ridge(alpha=5000.0, fit_intercept=False)
    ridge_model.fit(X_tr_neut, y_tr_s)

    # Model 2 & 3: Two-seed LightGBM
    lgb_models = []
    for seed in (42, 123):
        m_lgb = lgb.LGBMRegressor(
            n_estimators=400,
            learning_rate=0.03,
            num_leaves=15,
            max_depth=4,
            max_bin=63,
            min_child_samples=500,
            subsample=0.8,
            subsample_freq=1,
            colsample_bytree=0.1,
            reg_alpha=1.0,
            reg_lambda=5.0,
            random_state=seed,
            n_jobs=-1,
            verbose=-1,
        )
        m_lgb.fit(X_tr_neut, y_tr_s)
        lgb_models.append(m_lgb)

    # ---- Step 4: Fixed-weight blend (no in-sample meta-learner fit) ----
    # Weights tuned to favor LGBM slightly, with Ridge as stabilizer
    blend_weights = {"ridge": 0.25, "lgb": 0.75}

    del X_tr_sel, X_tr_ref, X_tr_neut, y_tr_s
    gc.collect()

    os.makedirs(model_directory_path, exist_ok=True)
    model_path = get_model_path(model_directory_path)
    joblib.dump(
        {
            "ridge": ridge_model,
            "lgb_models": lgb_models,
            "feature_cols": sel_cols,
            "ref_cols": ref_cols,
            "neut_coef": neut_coef,
            "blend_weights": blend_weights,
        },
        model_path,
        compress=3,
    )
    print(f"Improved ensemble (v3) saved to {model_path}")


def infer(
    X_test: pd.DataFrame,
    model_directory_path: str,
) -> pd.DataFrame:
    prediction = X_test[["id", "moon"]].copy()

    bundle = joblib.load(get_model_path(model_directory_path))
    feature_cols = bundle["feature_cols"]
    ref_cols = bundle["ref_cols"]
    weights = bundle["blend_weights"]

    # Load only selected columns (consistent with train)
    X_te = X_test[feature_cols].to_numpy(dtype=np.float32, copy=True)
    X_te = np.where(np.isfinite(X_te), X_te, np.float32(0.0))

    # Apply same saved light neutralization from train (row-independent, no test leakage)
    X_ref = X_test[ref_cols].to_numpy(dtype=np.float32, copy=True)
    X_ref = np.where(np.isfinite(X_ref), X_ref, np.float32(0.0))
    neut_coef = bundle["neut_coef"]
    X_te_neut = X_te - X_ref @ neut_coef
    X_te_neut = np.where(np.isfinite(X_te_neut), X_te_neut, np.float32(0.0))

    p_ridge = bundle["ridge"].predict(X_te_neut)
    p_lgb = np.mean([m.predict(X_te_neut) for m in bundle["lgb_models"]], axis=0)

    # Fixed-weight blend (same as train, no re-fitting)
    w_ridge = weights.get("ridge", 0.25)
    w_lgb = weights.get("lgb", 0.75)
    blended = w_ridge * p_ridge + w_lgb * p_lgb

    # Final per-moon percentile rank
    prediction["prediction"] = blended
    prediction["prediction"] = (
        prediction.groupby("moon")["prediction"].rank(pct=True).fillna(0.5)
    )
    return prediction
