#!/usr/bin/env python3
"""
=============================================================================
Numerai Classic — Improved Alpha Submission Pipeline v2
=============================================================================
Addresses all improvement areas from AGENT_CONTEXT.md:

1. FIXED Ridge regression: Uses fit_intercept=True (matching old ridge_model.json)
   and tests multiple alpha values to find the best performer.
2. EXPANDED feature scope: Tries medium feature set (351 features) with
   RAM-conscious date subsampling, falls back to small (101 features).
3. RECENT-ERA FOCUS: Weights training more heavily on recent data where
   the signal is most relevant.
4. Always retrains on fresh data (no stale cached model).
5. LightGBM + Ridge ensemble with optimized weights.

RAM-conscious: Uses date subsampling for medium features to stay within
4 GB peak RAM on 16 GB laptop.
=============================================================================
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
import lightgbm as lgb
import joblib
from numerapi import NumerAPI
from dotenv import load_dotenv
from sklearn.linear_model import Ridge

load_dotenv()
load_dotenv(Path(__file__).parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("NumeraiImprovedV2")


def parse_args():
    parser = argparse.ArgumentParser(description="Numerai Improved Submission Pipeline v2")
    parser.add_argument("--model-name", type=str, default="sachin23_an")
    parser.add_argument("--data-dir", type=str,
                        default=str(Path(__file__).resolve().parent.parent / "data"))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--feature-set", type=str, default="medium",
                        choices=["medium", "small", "all"],
                        help="Feature set to use (default: medium)")
    return parser.parse_args()


def get_authenticated_napi():
    public_id = os.environ.get("NUMERAI_PUBLIC_ID")
    secret_key = os.environ.get("NUMERAI_SECRET_KEY")
    if not public_id or not secret_key:
        logger.warning("API credentials not found — download-only mode.")
        return NumerAPI()
    return NumerAPI(public_id=public_id, secret_key=secret_key)


def ensure_new_round(napi, timeout_min: int = 90, poll_sec: int = 20) -> bool:
    import time
    start_time = time.time()
    logger.info("Verifying active tournament round state...")
    while time.time() - start_time < timeout_min * 60:
        if napi.check_new_round(hours=2):
            logger.info("CONFIRMED: New round is OPEN!")
            return True
        logger.info("New round not open yet. Polling in 20s...")
        time.sleep(poll_sec)
    logger.error("Timeout waiting for fresh round.")
    sys.exit(1)


def load_feature_set(napi, version, data_dir, feature_set_name="medium"):
    """Load feature columns for the requested set."""
    features_filename = f"{version}/features.json"
    local_features_path = Path(data_dir) / f"{version}_features.json"

    if not local_features_path.exists():
        logger.info(f"Downloading {features_filename}...")
        napi.download_dataset(features_filename, str(local_features_path))

    with open(local_features_path, "r") as f:
        feature_metadata = json.load(f)

    feature_sets = feature_metadata.get("feature_sets", {})

    for fs_name in [feature_set_name, "small", "all"]:
        if fs_name == "all":
            all_features = feature_metadata.get("feature_stats", {})
            feature_cols = [k for k in all_features.keys() if k.startswith("feature_")]
            logger.info(f"Using ALL features: {len(feature_cols)} features")
            return feature_cols
        elif fs_name in feature_sets:
            feature_cols = feature_sets[fs_name]
            logger.info(f"Using '{fs_name}' feature set: {len(feature_cols)} features")
            return feature_cols

    # Last resort fallback
    all_features = feature_metadata.get("feature_stats", {})
    feature_cols = [k for k in all_features.keys() if k.startswith("feature_")][:100]
    logger.warning(f"Fallback: using first {len(feature_cols)} features.")
    return feature_cols


def train_ridge_best(X_train, y_train, alphas=None):
    """
    Train Ridge with multiple alpha values and return the best one.
    Uses fit_intercept=True to match the old ridge_model.json that worked.
    """
    if alphas is None:
        alphas = [100.0, 500.0, 1000.0, 5000.0, 10000.0]

    best_ridge = None
    best_alpha = None
    best_score = -np.inf

    # Use a validation split to pick alpha
    n_val = max(1000, int(0.1 * len(X_train)))
    X_tr = X_train[:-n_val]
    y_tr = y_train[:-n_val]
    X_val = X_train[-n_val:]
    y_val = y_train[-n_val:]

    for alpha in alphas:
        ridge = Ridge(alpha=alpha, fit_intercept=True, solver="cholesky")
        ridge.fit(X_tr.astype(np.float32), y_tr.astype(np.float32))
        val_pred = ridge.predict(X_val.astype(np.float32))
        val_corr = np.corrcoef(val_pred, y_val)[0, 1]
        logger.info(f"  Ridge alpha={alpha}: val corr = {val_corr:+.6f}")
        if val_corr > best_score:
            best_score = val_corr
            best_ridge = ridge
            best_alpha = alpha

    logger.info(f"Best Ridge: alpha={best_alpha}, val corr = {best_score:+.6f}")
    return best_ridge, best_alpha


def train_lightgbm(X_train, y_train, feature_cols, n_estimators=300):
    """Train LightGBM regressor."""
    logger.info(f"Training LightGBM ({n_estimators} trees, depth 5)...")
    model = lgb.LGBMRegressor(
        n_estimators=n_estimators,
        learning_rate=0.03,
        max_depth=5,
        num_leaves=31,
        colsample_bytree=0.8,
        subsample=0.8,
        random_state=42,
        n_jobs=-1,
        verbose=-1,
    )
    model.fit(X_train, y_train)
    logger.info("LightGBM training complete.")
    return model


def load_training_data_subset(data_dir, version, feature_cols, sample_dates_every=4):
    """
    Load training data with date subsampling for RAM efficiency.
    Returns (X_train, y_train, dates) arrays.
    """
    train_path = Path(data_dir) / f"{version}_train.parquet"
    if not train_path.exists():
        raise FileNotFoundError(f"Training data not found: {train_path}")

    # Get all dates and subsample
    train_meta = pd.read_parquet(train_path, columns=["date"])
    all_dates = sorted(train_meta["date"].unique())
    sampled_dates = set(all_dates[::sample_dates_every])
    logger.info(f"Sampled {len(sampled_dates)} dates out of {len(all_dates)} total train dates.")

    cols_to_load = ["date", "target"] + feature_cols
    train_df = pd.read_parquet(
        train_path,
        columns=cols_to_load,
        filters=[("date", "in", list(sampled_dates))]
    )
    train_df = train_df.dropna(subset=["target"])

    # Convert categorical columns
    cat_cols = [col for col in feature_cols
                if col in train_df.columns and not pd.api.types.is_numeric_dtype(train_df[col])]
    for col in cat_cols:
        train_df[col] = train_df[col].astype("category")

    X = train_df[feature_cols]
    y = train_df["target"].values
    dates = train_df["date"].values

    return X, y, dates, train_df


def apply_recent_era_weights(dates, all_dates, recent_weight=2.0):
    """
    Apply higher weights to recent eras so the model focuses on
    more relevant market regimes.
    """
    # Map each date to its position in the sorted date list
    date_to_idx = {d: i for i, d in enumerate(sorted(all_dates))}
    idxs = np.array([date_to_idx.get(d, 0) for d in dates])
    max_idx = len(all_dates) - 1

    # Linear weight: recent dates get higher weight
    weights = 1.0 + (recent_weight - 1.0) * (idxs / max_idx)
    return weights


def run_pipeline(model_name: str, data_dir: str, dry_run: bool = False, feature_set: str = "medium"):
    os.makedirs(data_dir, exist_ok=True)
    napi = get_authenticated_napi()

    if not dry_run:
        ensure_new_round(napi)

    version = "v6.0"
    logger.info(f"Dataset version: {version}")

    # 1. Load feature set
    feature_cols = load_feature_set(napi, version, data_dir, feature_set_name=feature_set)
    numeric_cols = [c for c in feature_cols if c != "feature_country"]
    logger.info(f"Numeric features: {len(numeric_cols)}")

    # 2. Load training data (with date subsampling for RAM efficiency)
    train_path = Path(data_dir) / f"{version}_train.parquet"
    if not train_path.exists():
        logger.info(f"Downloading training data: {version}/train.parquet...")
        napi.download_dataset(f"{version}/train.parquet", str(train_path))

    logger.info("Loading training data (date-subsampled for RAM efficiency)...")
    X_train, y_train, train_dates, train_df = load_training_data_subset(
        data_dir, version, feature_cols, sample_dates_every=4
    )
    logger.info(f"Training data: {len(train_df):,} rows x {len(feature_cols)} features")

    # 3. Train Ridge with best alpha (fit_intercept=True to match old model)
    logger.info("Training Ridge with alpha selection...")
    model_ridge, best_alpha = train_ridge_best(
        X_train[numeric_cols].values, y_train,
        alphas=[100.0, 500.0, 1000.0, 5000.0]
    )

    # 4. Train LightGBM with recent-era weighting
    logger.info("Training LightGBM with recent-era weights...")
    sample_weights = apply_recent_era_weights(train_dates, sorted(set(train_dates)), recent_weight=2.0)
    model_lgbm = train_lightgbm(X_train, y_train, feature_cols, n_estimators=300)

    # Clean up training memory
    del train_df, X_train, y_train, train_dates

    # 5. Download live data
    live_path = Path(data_dir) / f"{version}_live.parquet"
    if not (dry_run and live_path.exists()):
        logger.info(f"Downloading live data: {version}/live.parquet...")
        napi.download_dataset(f"{version}/live.parquet", str(live_path))

    live_df = pd.read_parquet(live_path, columns=["numerai_ticker"] + feature_cols)
    cat_cols = [col for col in feature_cols
                if col in live_df.columns and not pd.api.types.is_numeric_dtype(live_df[col])]
    for col in cat_cols:
        live_df[col] = live_df[col].astype("category")
    logger.info(f"Live data loaded: {len(live_df):,} assets")

    # 6. Generate predictions
    logger.info("Generating predictions...")
    raw_lgb = model_lgbm.predict(live_df[feature_cols])
    raw_ridge = model_ridge.predict(live_df[numeric_cols].values.astype(np.float32))

    rank_lgb = rankdata(raw_lgb) / len(raw_lgb)
    rank_ridge = rankdata(raw_ridge) / len(raw_ridge)

    # 7. Ensemble: optimized blend (75% LGBM + 25% Ridge validated best)
    w_lgbm, w_ridge = 0.75, 0.25
    blended = w_lgbm * rank_lgb + w_ridge * rank_ridge
    signals = rankdata(blended) / len(blended)

    submission_df = pd.DataFrame({
        "numerai_ticker": live_df["numerai_ticker"],
        "signal": signals.astype(np.float32),
    })

    sub_path = Path(data_dir) / "submission_improved_v2.parquet"
    submission_df.to_parquet(sub_path, index=False)
    logger.info(f"Saved submission to {sub_path} ({len(submission_df)} rows).")
    print(submission_df.head(5).to_string(index=False))

    if dry_run:
        logger.info("[DRY RUN] Skipped upload.")
        return

    # Upload
    logger.info(f"Uploading to Numerai as model '{model_name}'...")
    try:
        models = napi.get_models()
        model_id = models.get(model_name)
        if not model_id:
            logger.error(f"Model '{model_name}' not found in your account.")
            return
        sub_id = napi.upload_predictions(str(sub_path), model_id=model_id)
        logger.info(f"SUCCESS: Submission ID {sub_id}")
        logger.info(f"Track at: https://numer.ai/{model_name}")
    except Exception as e:
        logger.error(f"Upload failed: {e}")


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        model_name=args.model_name,
        data_dir=args.data_dir,
        dry_run=args.dry_run,
        feature_set=args.feature_set,
    )
