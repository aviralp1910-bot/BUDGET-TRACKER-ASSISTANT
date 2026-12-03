"""
=============================================================================
FinSight: "Cut / Keep" Habit Discovery & Ranking Model Training Script
=============================================================================
Uses K-Means Clustering (StandardScaler + KMeans) on behavioural transaction
features (log amount, hour of day, weekend flag, late-night flag, cash mode)
to automatically discover spending habit personas and rank them by Cut-Impact
Score for the interactive Cut / Keep Simulator.

Run directly:
    python train_habit_model.py
=============================================================================
"""

import json
import os
os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

from datetime import datetime
import joblib
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from eda_and_cleaning import CSV_PATH, clean_and_preprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
HABIT_MODEL_PATH = os.path.join(MODELS_DIR, "habit_model.joblib")
HABIT_METRICS_PATH = os.path.join(MODELS_DIR, "habit_metrics.json")

NON_DISCRETIONARY_CATEGORIES = {
    "Investment",
    "Public Provident Fund",
    "Recurring Deposit",
    "Money Transfer",
    "Rent",
    "Maid",
    "Cook",
}

HABIT_FEATURES = ["log_amt", "hour", "is_weekend", "is_night", "is_cash"]


def _label_cluster(stats: dict) -> tuple[str, str, str, float]:
    """
    Generate a clean human-readable habit name, ID, description, and
    discretionary elasticity weight (0.45 - 0.95) from cluster centroid stats.
    """
    night_pct = stats["night_pct"]
    wknd_pct = stats["weekend_pct"]
    cash_pct = stats["cash_pct"]
    med_amt = stats["median_amount"]
    top_cat = stats["top_category"]

    if night_pct >= 75 and cash_pct < 30:
        return (
            "late_night_digital",
            "Late-Night Digital Ordering & Surges",
            f"100% post-9PM digital orders (median ₹{med_amt:.0f}) led by {top_cat}.",
            0.92,
        )
    if cash_pct >= 75 and night_pct >= 75:
        return (
            "late_night_cash",
            "Late-Night Cash Snacks & Impulse Runs",
            f"High-frequency late-night cash spends (median ₹{med_amt:.0f}, {stats['txn_count']} txns).",
            0.90,
        )
    if cash_pct >= 75 and wknd_pct < 30:
        return (
            "tapri_weekday_cash",
            "Daily Weekday Tapri & Cash Micro-Drains",
            f"Routine weekday cash micro-spends (median ₹{med_amt:.0f}, {stats['txn_count']} txns).",
            0.85,
        )
    if wknd_pct >= 75:
        return (
            "weekend_lifestyle",
            "Weekend Outings, Transit & Leisure",
            f"Weekend-concentrated discretionary spends (avg ₹{stats['mean_amount']:.0f}/txn).",
            0.80,
        )
    return (
        "weekday_digital_routine",
        f"Weekday Digital Bills & {top_cat} Routine",
        f"Recurring weekday digital/card transactions (avg ₹{stats['mean_amount']:.0f}/txn).",
        0.55,
    )


def train_habit_discovery() -> dict:
    """Train K-Means clustering on discretionary transactions and rank Cut/Keep habits."""
    raw_df = pd.read_csv(os.path.join(BASE_DIR, CSV_PATH))
    clean_df = clean_and_preprocess(raw_df)

    disc = clean_df[~clean_df["Category"].isin(NON_DISCRETIONARY_CATEGORIES)].copy()
    disc["hour"] = disc["Date"].dt.hour
    disc["is_weekend"] = (disc["Date"].dt.dayofweek >= 5).astype(int)
    disc["is_night"] = ((disc["hour"] >= 21) | (disc["hour"] < 5)).astype(int)
    disc["is_cash"] = (disc["Mode"].str.lower() == "cash").astype(int)
    disc["log_amt"] = np.log1p(disc["Amount"])

    X = disc[HABIT_FEATURES]

    print("=" * 80)
    print(" FINSIGHT 'CUT / KEEP' HABIT DISCOVERY & RANKING MODEL (K-MEANS)")
    print("=" * 80)
    print(f"Total Clean Expenses: {len(clean_df)} | Discretionary Habit Pool: {len(disc)}")

    # Evaluate k = 3..6 for elbow & silhouette reporting
    k_evaluations = []
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    for k in [3, 4, 5, 6]:
        km_eval = KMeans(n_clusters=k, n_init=20, random_state=42)
        labels_eval = km_eval.fit_predict(X_scaled)
        sil = float(silhouette_score(X_scaled, labels_eval))
        k_evaluations.append({"k": k, "silhouette": round(sil, 4), "inertia": round(float(km_eval.inertia_), 1)})
        print(f"  K={k} -> Silhouette Score: {sil:.4f} | Inertia: {km_eval.inertia_:,.1f}")

    # Production pipeline with K=5 (balanced behavioral personas)
    prod_k = 5
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=prod_k, n_init=25, random_state=42)),
    ])
    disc["cluster"] = pipeline.fit_predict(X)
    prod_silhouette = float(silhouette_score(pipeline.named_steps["scaler"].transform(X), disc["cluster"]))

    active_months = max(int(disc["Date"].dt.to_period("M").nunique()), 1)
    discovered_habits = []

    for cid, grp in disc.groupby("cluster"):
        top_cat = str(grp["Category"].value_counts().index[0])
        top_sub = str(grp["Sub-category"].value_counts().index[0])
        monthly_cost = round(float(grp["Amount"].sum() / active_months), 2)
        daily_cost = round(monthly_cost / 30.0, 2)

        stats = {
            "cluster_id": int(cid),
            "txn_count": int(len(grp)),
            "mean_amount": round(float(grp["Amount"].mean()), 2),
            "median_amount": round(float(grp["Amount"].median()), 2),
            "night_pct": round(float(grp["is_night"].mean() * 100), 1),
            "weekend_pct": round(float(grp["is_weekend"].mean() * 100), 1),
            "cash_pct": round(float(grp["is_cash"].mean() * 100), 1),
            "top_category": top_cat,
            "top_subcategory": top_sub,
        }
        hid, title, desc, elasticity = _label_cluster(stats)
        cut_impact_score = round(monthly_cost * elasticity, 2)

        discovered_habits.append({
            "id": hid,
            "cluster_id": int(cid),
            "title": title,
            "category": top_cat,
            "top_subcategory": top_sub,
            "monthly_cost": monthly_cost,
            "daily_cost": daily_cost,
            "elasticity_weight": elasticity,
            "cut_impact_score": cut_impact_score,
            "txn_count": stats["txn_count"],
            "median_amount": stats["median_amount"],
            "night_pct": stats["night_pct"],
            "weekend_pct": stats["weekend_pct"],
            "cash_pct": stats["cash_pct"],
            "is_dropped": False,
            "desc": desc,
        })

    # Rank habits by Cut-Impact Score (highest actionable monthly savings first)
    discovered_habits.sort(key=lambda h: h["cut_impact_score"], reverse=True)
    for rank, h in enumerate(discovered_habits, 1):
        h["cut_rank"] = rank

    print("-" * 80)
    print(f"Ranked Habits (Cut Priority 1 -> {prod_k}):")
    for h in discovered_habits:
        print(
            f"  #{h['cut_rank']} [{h['id']}] {h['title']} | "
            f"INR {h['monthly_cost']:,.0f}/mo (~INR {h['daily_cost']:.0f}/day) | "
            f"Impact Score: {h['cut_impact_score']:,.0f}"
        )

    os.makedirs(MODELS_DIR, exist_ok=True)
    trained_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bundle = {
        "pipeline": pipeline,
        "feature_cols": HABIT_FEATURES,
        "habits": discovered_habits,
        "silhouette_score": round(prod_silhouette, 4),
        "k": prod_k,
        "trained_at": trained_at,
    }
    joblib.dump(bundle, HABIT_MODEL_PATH)

    summary = {
        "model_name": f"K-Means Behavioural Clustering (k={prod_k})",
        "trained_at": trained_at,
        "discretionary_txns": int(len(disc)),
        "active_months": active_months,
        "k": prod_k,
        "silhouette_score": round(prod_silhouette, 4),
        "k_evaluations": k_evaluations,
        "habits": discovered_habits,
    }
    with open(HABIT_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("-" * 80)
    print(f"[+] Habit clustering model saved: {HABIT_MODEL_PATH}")
    print(f"[+] Habit metrics & rankings saved: {HABIT_METRICS_PATH}")
    print("=" * 80)
    return summary


if __name__ == "__main__":
    train_habit_discovery()
