import gc
import os
import joblib
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.linear_model import Ridge


def get_model_path(model_directory_path: str):
    return os.path.join(model_directory_path, "model.joblib")


def get_feature_columns(X: pd.DataFrame):
    return [c for c in X.columns if c.startswith("Feature_")]


def train(
    X_train: pd.DataFrame,
    y_train: pd.DataFrame,
    model_directory_path: str,
) -> None:
    print(f"train() called: X_train shape={X_train.shape}, y_train shape={y_train.shape}")
    feature_cols = get_feature_columns(X_train)

    # Use up to the most recent 500 moons in float32 for fast, stationary multi-regime training
    unique_moons = sorted(X_train["moon"].unique())
    use_moons = unique_moons[-500:] if len(unique_moons) > 500 else unique_moons
    mask = X_train["moon"].isin(use_moons).values

    moons_tr = X_train.loc[mask, "moon"].values
    X_tr = X_train.loc[mask, feature_cols].to_numpy(dtype=np.float32, copy=True)
    X_tr = np.where(np.isfinite(X_tr), X_tr, np.float32(0.0))

    y_raw = y_train.loc[mask, "target"].values.astype(np.float32)
    y_tr_s = (
        pd.Series(y_raw)
        .groupby(moons_tr)
        .transform(lambda s: (s - s.mean()) / (s.std() + 1e-6))
        .values.astype(np.float32)
    )
    y_tr_s = np.where(np.isfinite(y_tr_s), y_tr_s, np.float32(0.0))

    # 1. Heavy L2 Ridge for stable linear factor backbone
    ridge_model = Ridge(alpha=5000.0, fit_intercept=False)
    ridge_model.fit(X_tr, y_tr_s)

    # 2. Multi-seed shallow regularized LightGBM for non-linear cross-feature interactions
    lgb_models = []
    for seed in (42, 123):
        m_lgb = lgb.LGBMRegressor(
            n_estimators=500,
            learning_rate=0.025,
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
        m_lgb.fit(X_tr, y_tr_s)
        lgb_models.append(m_lgb)

    del X_tr, y_tr_s
    gc.collect()

    os.makedirs(model_directory_path, exist_ok=True)
    model_path = get_model_path(model_directory_path)
    joblib.dump(
        {"ridge": ridge_model, "lgb_models": lgb_models, "feature_cols": feature_cols},
        model_path,
        compress=3,
    )
    print(f"Ensemble model saved to {model_path}")


def infer(
    X_test: pd.DataFrame,
    model_directory_path: str,
) -> pd.DataFrame:
    prediction = X_test[["id", "moon"]].copy()

    bundle = joblib.load(get_model_path(model_directory_path))
    feature_cols = bundle.get("feature_cols", get_feature_columns(X_test))

    X_te = X_test[feature_cols].to_numpy(dtype=np.float32, copy=True)
    X_te = np.where(np.isfinite(X_te), X_te, np.float32(0.0))

    p_ridge = bundle["ridge"].predict(X_te)
    p_lgb = np.mean([m.predict(X_te) for m in bundle["lgb_models"]], axis=0)

    # Per-moon rank-blend: 75% LightGBM + 25% Ridge, then final percentile rank
    tmp = pd.DataFrame({"moon": X_test["moon"].values, "lgb": p_lgb, "rdg": p_ridge})
    r_lgb = tmp.groupby("moon")["lgb"].rank(pct=True).values
    r_rdg = tmp.groupby("moon")["rdg"].rank(pct=True).values

    prediction["prediction"] = 0.75 * r_lgb + 0.25 * r_rdg
    prediction["prediction"] = (
        prediction.groupby("moon")["prediction"].rank(pct=True).fillna(0.5)
    )
    return prediction
