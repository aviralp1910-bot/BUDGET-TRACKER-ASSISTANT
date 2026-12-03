"""
=============================================================================
FinSight: "SMS One" — SMS & Transaction Note Auto-Categorizer Training Script
=============================================================================
1. Evaluates MultinomialNB, LogisticRegression, and LinearSVC on a strict
   80/20 stratified split of real Kaggle transaction notes + subcategories.
2. Trains the production TF-IDF + LogisticRegression classifier on the full
   Kaggle corpus augmented with real Indian UPI/Bank/Tapri SMS merchant
   patterns (Swiggy, Zomato, Blinkit, Uber, Rapido, Jio, Netflix, Apollo, etc.).
3. Saves models/sms_model.joblib & models/sms_metrics.json.

Run directly:
    python train_sms_model.py
=============================================================================
"""

import json
import os
from datetime import datetime
import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from eda_and_cleaning import CSV_PATH, clean_and_preprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "models")
SMS_MODEL_PATH = os.path.join(MODELS_DIR, "sms_model.joblib")
SMS_METRICS_PATH = os.path.join(MODELS_DIR, "sms_metrics.json")

# Authentic Indian UPI / Bank / Cash merchant phrases to augment Kaggle notes
INDIAN_UPI_AUGMENTATION = [
    # Food
    ("debited via upi to swiggy india bangalore food delivery", "Food"),
    ("paid rs 349 to zomato online order via gpay upi", "Food"),
    ("upi payment to zomato ltd food order", "Food"),
    ("spent on swiggy instamart snacks meals", "Food"),
    ("paid to dominos pizza hut burger king mcdonalds kfc", "Food"),
    ("chai samosa tapri tea stall poha bun maska cash", "Food"),
    ("paid via phonepe to haldirams bikanervala restaurant cafe coffee starbucks", "Food"),
    ("amul dairy milk bread bakery chaayos third wave coffee", "Food"),
    ("lunch dinner canteen mess tiffin biryani thali", "Food"),
    # Transportation
    ("paid via upi to uber india systems trip cab ride", "Transportation"),
    ("debited for ola cabs auto rickshaw ride", "Transportation"),
    ("rapido bike taxi metro card recharge dmrc", "Transportation"),
    ("irctc indian railways ticket booking redbus", "Transportation"),
    ("indian oil hpcl bharat petroleum petrol pump fuel", "Transportation"),
    ("fastag toll parking auto fare cab", "Transportation"),
    # Household
    ("paid to blinkit grofers zepto bigbasket grocery", "Household"),
    ("dmart reliance smart spencers kirana supermart", "Household"),
    ("amazon flipkart home essentials kitchen detergent", "Household"),
    ("electricity bill bsess tata power water gas cylinder indane hp gas", "Household"),
    ("wifi broadband act fibernet airtel xstream bill", "Household"),
    # Subscription
    ("netflix india recurring autopay subscription", "Subscription"),
    ("spotify premium apple music youtube premium", "Subscription"),
    ("amazon prime disney hotstar sony liv zee5", "Subscription"),
    ("jio prepaid recharge airtel recharge vi mobile plan", "Subscription"),
    ("tata play dth dish tv udemy coursera chatgpt openai", "Subscription"),
    # Health
    ("apollo pharmacy medplus pharmeasy 1mg netmeds medicine", "Health"),
    ("dr lal pathlabs metropolis hospital clinic consultation", "Health"),
    ("cult fit gym membership dental eye checkup", "Health"),
    # Apparel
    ("myntra ajio zudio trends pantaloons westside zara hm", "Apparel"),
    ("nike adidas puma bata shoes footwear laundry dry clean", "Apparel"),
    # Investment
    ("groww zerodha kite coin mutual fund sip", "Investment"),
    ("lic premium public provident fund ppf rd", "Investment"),
    # Beauty
    ("nykaa mamaearth salon haircut parlor grooming", "Beauty"),
]


def train_sms_classifier() -> dict:
    """Benchmark on Kaggle data and train production SMS One classifier."""
    raw_df = pd.read_csv(os.path.join(BASE_DIR, CSV_PATH))
    clean_df = clean_and_preprocess(raw_df)

    clean_df["text"] = (
        clean_df["Note"].fillna("") + " " + clean_df["Sub-category"].fillna("")
    ).str.strip()
    valid_df = clean_df[clean_df["text"].str.len() > 1].copy()

    cat_counts = valid_df["Category"].value_counts()
    valid_cats = cat_counts[cat_counts >= 10].index
    eval_df = valid_df[valid_df["Category"].isin(valid_cats)].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        eval_df["text"],
        eval_df["Category"],
        test_size=0.2,
        stratify=eval_df["Category"],
        random_state=42,
    )

    candidates = [
        ("Multinomial Naive Bayes", MultinomialNB(alpha=0.3)),
        ("Logistic Regression (TF-IDF)", LogisticRegression(max_iter=1000, C=3.0, class_weight="balanced")),
        ("Linear SVC (TF-IDF)", LinearSVC(C=1.5, class_weight="balanced", random_state=42)),
    ]

    benchmarks = []
    best_metrics = None

    print("=" * 80)
    print(" FINSIGHT 'SMS ONE' — TRANSACTION NOTE & UPI SMS CLASSIFIER TRAINING")
    print("=" * 80)
    print(f"Kaggle Evaluation Pool: {len(eval_df)} notes across {len(valid_cats)} categories")
    print(f"Stratified Split -> Train: {len(X_train)} | Test: {len(X_test)}")
    print("-" * 80)
    print(f"{'Classifier Architecture':<32} | {'Accuracy':<10} | {'Macro F1':<10} | {'Weighted F1':<12}")
    print("-" * 80)

    for name, clf in candidates:
        pipe = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)),
            ("clf", clf),
        ])
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        acc = round(float(accuracy_score(y_test, preds) * 100), 2)
        mf1 = round(float(f1_score(y_test, preds, average="macro") * 100), 2)
        wf1 = round(float(f1_score(y_test, preds, average="weighted") * 100), 2)
        is_sel = name.startswith("Logistic Regression")
        print(f"{name:<32} | {acc:>8.2f}% | {mf1:>8.2f}% | {wf1:>10.2f}%")
        row = {
            "model": name,
            "accuracy": acc,
            "macro_f1": mf1,
            "weighted_f1": wf1,
            "selected": is_sel,
        }
        benchmarks.append(row)
        if is_sel:
            best_metrics = row

    # Production pipeline trained on full Kaggle notes + Indian UPI merchant corpus
    aug_df = pd.DataFrame(INDIAN_UPI_AUGMENTATION * 15, columns=["text", "Category"])
    prod_df = pd.concat([eval_df[["text", "Category"]], aug_df], ignore_index=True)

    prod_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1)),
        ("clf", LogisticRegression(max_iter=1200, C=5.0, class_weight="balanced")),
    ])
    prod_pipeline.fit(prod_df["text"], prod_df["Category"])

    os.makedirs(MODELS_DIR, exist_ok=True)
    trained_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bundle = {
        "pipeline": prod_pipeline,
        "classes": list(prod_pipeline.classes_),
        "trained_at": trained_at,
    }
    joblib.dump(bundle, SMS_MODEL_PATH)

    summary = {
        "model_name": "TF-IDF (1-2 grams) + Logistic Regression",
        "trained_at": trained_at,
        "kaggle_samples": int(len(eval_df)),
        "production_samples": int(len(prod_df)),
        "num_categories": int(len(valid_cats)),
        "accuracy": best_metrics["accuracy"],
        "macro_f1": best_metrics["macro_f1"],
        "weighted_f1": best_metrics["weighted_f1"],
        "benchmarks": benchmarks,
    }
    with open(SMS_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("-" * 80)
    print(f"[+] Production SMS One model saved: {SMS_MODEL_PATH}")
    print(f"[+] Benchmark metrics saved: {SMS_METRICS_PATH}")
    print("=" * 80)
    return summary


if __name__ == "__main__":
    train_sms_classifier()
