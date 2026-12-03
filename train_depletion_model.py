"""
=============================================================================
FinSight: Depletion & Daily Burn Forecasting Model Training Script
=============================================================================
Trains and benchmarks Scikit-Learn regression models on the cleaned Kaggle
Daily Household Transactions dataset to forecast End-of-Month expenditure,
remaining-month daily burn rate, and exact budget depletion day.

Run directly:
    python train_depletion_model.py
=============================================================================
"""

import json
import os
from datetime import datetime
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor, VotingRegressor
from sklearn.linear_model import HuberRegressor, Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from eda_and_cleaning import CSV_PATH, clean_and_preprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "depletion_model.joblib")
METRICS_PATH = os.path.join(MODELS_DIR, "depletion_metrics.json")

FEATURE_COLS = [
    "day_of_month",
    "days_remaining",
    "pct_month_elapsed",
    "day_of_week",
    "mtd_spend",
    "mtd_txns",
    "mtd_pace",
    "roll_7_spend",
    "roll_14_spend",
    "prev_month_spend",
    "prev_3m_avg",
]


def build_daily_feature_matrix(clean_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build a strictly causal daily calendar feature matrix across all active
    dataset months (months with >= 5 transactions) for training & evaluation.
    """
    df = clean_df.copy()
    df["day"] = df["Date"].dt.normalize()
    df["ym"] = df["Date"].dt.to_period("M")

    month_counts = df.groupby("ym").size()
    valid_months = sorted(month_counts[month_counts >= 5].index)
    sub = df[df["ym"].isin(valid_months)].copy()

    all_days = [
        pd.date_range(p.to_timestamp(), p.to_timestamp(how="end").normalize(), freq="D")
        for p in valid_months
    ]
    full_idx = pd.DatetimeIndex(np.concatenate(all_days)).unique().sort_values()

    daily_raw = sub.groupby("day")["Amount"].sum().reindex(full_idx, fill_value=0.0)
    daily_cnt = sub.groupby("day")["Amount"].count().reindex(full_idx, fill_value=0).astype(float)

    feat = pd.DataFrame(index=full_idx)
    feat["spend"] = daily_raw
    feat["txns"] = daily_cnt
    feat["ym"] = feat.index.to_period("M")
    feat["day_of_month"] = feat.index.day
    feat["days_in_month"] = feat.index.days_in_month
    feat["days_remaining"] = feat["days_in_month"] - feat["day_of_month"]
    feat["day_of_week"] = feat.index.dayofweek

    feat["mtd_spend"] = feat.groupby("ym")["spend"].cumsum()
    feat["mtd_txns"] = feat.groupby("ym")["txns"].cumsum()
    feat["eom_total"] = feat.groupby("ym")["spend"].transform("sum")
    feat["remaining_spend"] = feat["eom_total"] - feat["mtd_spend"]

    monthly_totals = feat.groupby("ym")["spend"].sum()
    prev_1m = monthly_totals.shift(1).fillna(monthly_totals.expanding().mean().shift(1)).bfill()
    prev_3m = monthly_totals.shift(1).rolling(3, min_periods=1).mean().bfill()

    feat["prev_month_spend"] = feat["ym"].map(prev_1m)
    feat["prev_3m_avg"] = feat["ym"].map(prev_3m)
    feat["mtd_pace"] = feat["mtd_spend"] / feat["day_of_month"]
    feat["roll_7_spend"] = feat["spend"].rolling(7, min_periods=1).mean()
    feat["roll_14_spend"] = feat["spend"].rolling(14, min_periods=1).mean()
    feat["pct_month_elapsed"] = feat["day_of_month"] / feat["days_in_month"]

    # Exclude final day of month where remaining_spend == 0 identically
    feat = feat[feat["days_remaining"] > 0].copy()
    return feat


def train_and_evaluate() -> dict:
    """Train, benchmark, and persist the FinSight Depletion Forecasting Model."""
    csv_full_path = os.path.join(BASE_DIR, CSV_PATH)
    raw_df = pd.read_csv(csv_full_path)
    clean_df = clean_and_preprocess(raw_df)
    feat_df = build_daily_feature_matrix(clean_df)

    X = feat_df[FEATURE_COLS]
    y_rem = feat_df["remaining_spend"]
    y_eom = feat_df["eom_total"]

    # Strict chronological 80/20 split (no random shuffling)
    split_idx = int(len(feat_df) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_rem_train, y_rem_test = y_rem.iloc[:split_idx], y_rem.iloc[split_idx:]
    y_eom_test = y_eom.iloc[split_idx:]

    # Baseline 1: Naive linear pace extrapolation (mtd_pace * days_in_month)
    pace_pred_eom = np.clip(X_test["mtd_pace"].values * 30.0, 0.0, 200000.0)
    naive_mae = float(mean_absolute_error(y_eom_test, pace_pred_eom))
    naive_rmse = float(root_mean_squared_error(y_eom_test, pace_pred_eom))
    naive_r2 = float(r2_score(y_eom_test, pace_pred_eom))

    benchmarks = [
        {
            "model": "Naive Linear Pace (Baseline)",
            "mae": round(naive_mae, 2),
            "rmse": round(naive_rmse, 2),
            "r2": round(naive_r2, 4),
            "selected": False,
        }
    ]

    candidates = [
        ("Ridge Regression", Pipeline([("scaler", StandardScaler()), ("reg", Ridge(alpha=50.0))])),
        ("Huber Regressor", Pipeline([("scaler", StandardScaler()), ("reg", HuberRegressor(max_iter=500))])),
        (
            "Random Forest",
            RandomForestRegressor(n_estimators=200, max_depth=5, min_samples_leaf=10, random_state=42),
        ),
        (
            "Gradient Boosting",
            GradientBoostingRegressor(
                loss="huber", n_estimators=120, max_depth=3, learning_rate=0.05, random_state=42
            ),
        ),
        (
            "FinSight Ensemble (Ridge+Huber+RF)",
            VotingRegressor(
                [
                    ("ridge", Pipeline([("scaler", StandardScaler()), ("reg", Ridge(alpha=50.0))])),
                    ("huber", Pipeline([("scaler", StandardScaler()), ("reg", HuberRegressor(max_iter=500))])),
                    (
                        "rf",
                        RandomForestRegressor(
                            n_estimators=200, max_depth=5, min_samples_leaf=10, random_state=42
                        ),
                    ),
                ]
            ),
        ),
    ]

    trained_ensemble = None
    ensemble_metrics = None

    print("=" * 78)
    print(" FINSIGHT DEPLETION & DAILY BURN FORECASTING MODEL TRAINING")
    print("=" * 78)
    print(f"Dataset Span: {feat_df.index.min().strftime('%d %b %Y')} -> {feat_df.index.max().strftime('%d %b %Y')}")
    print(f"Total Daily Samples: {len(feat_df)} | Train: {len(X_train)} | Test: {len(X_test)}")
    print("-" * 78)
    print(f"{'Model Architecture':<36} | {'EOM MAE (INR)':<14} | {'RMSE (INR)':<12} | {'R2 Score':<8}")
    print("-" * 78)
    print(f"{'Naive Linear Pace (Baseline)':<36} | {naive_mae:>14,.2f} | {naive_rmse:>12,.2f} | {naive_r2:>8.4f}")

    for name, model in candidates:
        model.fit(X_train, y_rem_train)
        pred_rem = np.maximum(model.predict(X_test), 0.0)
        pred_eom = X_test["mtd_spend"].values + pred_rem
        mae = float(mean_absolute_error(y_eom_test, pred_eom))
        rmse = float(root_mean_squared_error(y_eom_test, pred_eom))
        r2 = float(r2_score(y_eom_test, pred_eom))
        is_sel = name.startswith("FinSight Ensemble")
        print(f"{name:<36} | {mae:>14,.2f} | {rmse:>12,.2f} | {r2:>8.4f}")
        row = {
            "model": name,
            "mae": round(mae, 2),
            "rmse": round(rmse, 2),
            "r2": round(r2, 4),
            "selected": is_sel,
        }
        benchmarks.append(row)
        if is_sel:
            trained_ensemble = model
            ensemble_metrics = row

    # Refit final production ensemble on 100% of clean history
    trained_ensemble.fit(X, y_rem)

    # Extract feature importances from the RandomForest member of the ensemble
    rf_member = trained_ensemble.named_estimators_["rf"]
    feat_importances = [
        {"feature": col, "importance": round(float(imp) * 100, 1)}
        for col, imp in sorted(
            zip(FEATURE_COLS, rf_member.feature_importances_), key=lambda x: x[1], reverse=True
        )
    ]

    month_max_day = feat_df.groupby("ym")["day_of_month"].max()
    complete_months = month_max_day[month_max_day >= 25].index
    monthly_totals = feat_df[feat_df["ym"].isin(complete_months)].groupby("ym")["spend"].sum()
    recent_prev_month = float(monthly_totals.tail(3).mean())
    recent_3m_avg = float(monthly_totals.tail(3).mean())
    error_reduction_pct = round(((naive_mae - ensemble_metrics["mae"]) / naive_mae) * 100, 1)

    os.makedirs(MODELS_DIR, exist_ok=True)
    bundle = {
        "model": trained_ensemble,
        "feature_cols": FEATURE_COLS,
        "historical_prev_month_spend": recent_prev_month,
        "historical_prev_3m_avg": recent_3m_avg,
        "trained_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    joblib.dump(bundle, MODEL_PATH)

    summary = {
        "model_name": "FinSight Ensemble (Ridge + Huber + RandomForest)",
        "target": "Remaining Monthly Spend -> Projected EOM & Depletion Day",
        "trained_at": bundle["trained_at"],
        "total_samples": int(len(feat_df)),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "active_months": int(feat_df["ym"].nunique()),
        "mae": ensemble_metrics["mae"],
        "rmse": ensemble_metrics["rmse"],
        "r2": ensemble_metrics["r2"],
        "baseline_mae": round(naive_mae, 2),
        "baseline_r2": round(naive_r2, 4),
        "error_reduction_pct": error_reduction_pct,
        "historical_prev_month_spend": round(recent_prev_month, 2),
        "historical_prev_3m_avg": round(recent_3m_avg, 2),
        "benchmarks": benchmarks,
        "feature_importances": feat_importances[:6],
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("-" * 78)
    print(f"[+] Production model saved: {MODEL_PATH}")
    print(f"[+] Benchmark metrics saved: {METRICS_PATH}")
    print(f"[+] Error Reduction vs Naive Linear Pace: {error_reduction_pct}%")
    print("=" * 78)
    return summary


if __name__ == "__main__":
    train_and_evaluate()
