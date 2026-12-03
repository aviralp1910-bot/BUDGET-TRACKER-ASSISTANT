"""
=============================================================================
FinSight: Behavioural Budget Analyser & Planner
Standalone Data Cleaning & Exploratory Data Analysis (EDA) Pipeline
=============================================================================
Demonstration script for project review / faculty presentation.
Run directly using:
    python eda_and_cleaning.py
=============================================================================
"""

import os
import pandas as pd
import numpy as np

CSV_PATH = "daily_transactions.csv"


def clean_and_preprocess(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Execute rigorous data cleaning and preprocessing pipeline:
    1. Drop duplicate rows.
    2. Normalize column names (e.g. Subcategory -> Sub-category).
    3. Coerce Amount and Date columns to numeric and datetime; drop invalid/corrupt values.
    4. Clean text columns (Category, Sub-category): strip whitespace and normalize to Title Case.
    5. Handle missing values: fill Sub-category with 'General'; drop rows missing critical fields.
    6. Filter dataset strictly to expenses ('Income/Expense' == 'Expense').
    """
    df = raw_df.copy()

    # 1. Drop duplicate rows
    df = df.drop_duplicates()

    # 2. Normalize column names
    col_mapping = {}
    for col in df.columns:
        clean_col = col.strip()
        if clean_col.lower() in ["subcategory", "sub-category", "sub_category"]:
            col_mapping[col] = "Sub-category"
        elif clean_col.lower() in ["income/expense", "income_expense", "type"]:
            col_mapping[col] = "Income/Expense"
        elif clean_col.lower() == "amount":
            col_mapping[col] = "Amount"
        elif clean_col.lower() == "date":
            col_mapping[col] = "Date"
        elif clean_col.lower() == "category":
            col_mapping[col] = "Category"
        elif clean_col.lower() == "mode":
            col_mapping[col] = "Mode"
        elif clean_col.lower() == "note":
            col_mapping[col] = "Note"
        elif clean_col.lower() == "currency":
            col_mapping[col] = "Currency"
    df.rename(columns=col_mapping, inplace=True)

    # 3. Coerce Amount and Date columns to proper numeric and datetime types
    if "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    else:
        df["Amount"] = pd.Series(dtype=float)

    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed", dayfirst=True)
    else:
        df["Date"] = pd.Series(dtype="datetime64[ns]")

    # 4. Clean text columns (Category and Sub-category)
    if "Category" in df.columns:
        df["Category"] = df["Category"].apply(
            lambda v: v.strip().title() if pd.notna(v) and str(v).strip().lower() not in ["", "nan", "none"] else None
        )
    else:
        df["Category"] = None

    if "Sub-category" in df.columns:
        df["Sub-category"] = df["Sub-category"].apply(
            lambda v: v.strip().title() if pd.notna(v) and str(v).strip().lower() not in ["", "nan", "none"] else "General"
        )
    else:
        df["Sub-category"] = "General"

    df["Sub-category"] = df["Sub-category"].fillna("General")

    # 5. Drop rows missing critical fields
    df = df.dropna(subset=["Amount", "Date", "Category"])
    df = df[df["Amount"] > 0]

    # 6. Filter strictly to expenses
    if "Income/Expense" in df.columns:
        df = df[df["Income/Expense"].astype(str).str.strip().str.lower() == "expense"]
    else:
        df["Income/Expense"] = "Expense"

    if "Mode" not in df.columns:
        df["Mode"] = "Cash"
    else:
        df["Mode"] = df["Mode"].fillna("Cash").astype(str).str.strip()

    if "Note" not in df.columns:
        df["Note"] = ""
    else:
        df["Note"] = df["Note"].fillna("").astype(str).str.strip()

    if "Currency" not in df.columns:
        df["Currency"] = "INR"
    else:
        df["Currency"] = df["Currency"].fillna("INR").astype(str).str.strip().str.upper()

    return df


def run_eda(df: pd.DataFrame, monthly_budget: float = 48000.0):
    """Perform Exploratory Data Analysis and print formatted statistical insights."""
    total_spend = df["Amount"].sum()
    total_txns = len(df)
    avg_txn = df["Amount"].mean()
    median_txn = df["Amount"].median()
    std_txn = df["Amount"].std()
    max_txn = df["Amount"].max()
    min_txn = df["Amount"].min()

    earliest = df["Date"].min().strftime("%d %b %Y")
    latest = df["Date"].max().strftime("%d %b %Y")

    print("\n" + "=" * 75)
    print(" 3. EXPLORATORY DATA ANALYSIS (EDA) - SUMMARY STATISTICS")
    print("=" * 75)
    print(f"Date Span:             {earliest} to {latest}")
    print(f"Total Expenditure:     INR {total_spend:,.2f}")
    print(f"Total Transactions:    {total_txns:,}")
    print(f"Mean Ticket Size:      INR {avg_txn:,.2f}")
    print(f"Median Ticket Size:    INR {median_txn:,.2f}")
    print(f"Std Deviation:         INR {std_txn:,.2f}")
    print(f"Min / Max Spend:       INR {min_txn:,.2f} / INR {max_txn:,.2f}")

    print("\n" + "-" * 75)
    print(" A. CATEGORY-WISE EXPENDITURE BREAKDOWN")
    print("-" * 75)
    cat_summary = df.groupby("Category").agg(
        Total=("Amount", "sum"),
        Count=("Amount", "count"),
        Average=("Amount", "mean")
    ).reset_index()
    cat_summary["Share"] = (cat_summary["Total"] / total_spend * 100).round(2)
    cat_summary = cat_summary.sort_values(by="Total", ascending=False)

    print(f"{'Category':<18} | {'Total (INR)':<14} | {'Share (%)':<10} | {'Txns':<6} | {'Avg (INR)':<10}")
    print("-" * 75)
    for _, r in cat_summary.iterrows():
        print(f"{r['Category']:<18} | INR {r['Total']:>10,.0f} | {r['Share']:>8.2f}% | {r['Count']:>6} | INR {r['Average']:>7,.0f}")

    print("\n" + "-" * 75)
    print(" B. PAYMENT MODE (CHANNEL) DISTRIBUTION")
    print("-" * 75)
    mode_summary = df.groupby("Mode").agg(
        Total=("Amount", "sum"),
        Count=("Amount", "count")
    ).reset_index()
    mode_summary["Share"] = (mode_summary["Total"] / total_spend * 100).round(2)
    mode_summary = mode_summary.sort_values(by="Total", ascending=False)
    for _, r in mode_summary.iterrows():
        print(f" • {r['Mode']:<15} : INR {r['Total']:>10,.2f} ({r['Share']:>5.2f}%) across {r['Count']:,} transactions")

    print("\n" + "-" * 75)
    print(" C. TIME-OF-DAY SPENDING PATTERN")
    print("-" * 75)
    hours = df["Date"].dt.hour
    morning = ((hours >= 5) & (hours < 12)).sum()
    afternoon = ((hours >= 12) & (hours < 17)).sum()
    evening = ((hours >= 17) & (hours < 21)).sum()
    night = ((hours >= 21) | (hours < 5)).sum()

    print(f" • Morning   (05:00 - 12:00): {morning:>5,} txns ({morning/total_txns*100:.1f}%)")
    print(f" • Afternoon (12:00 - 17:00): {afternoon:>5,} txns ({afternoon/total_txns*100:.1f}%)")
    print(f" • Evening   (17:00 - 21:00): {evening:>5,} txns ({evening/total_txns*100:.1f}%)")
    print(f" • Night     (21:00 - 05:00): {night:>5,} txns ({night/total_txns*100:.1f}%)")

    print("\n" + "-" * 75)
    print(" D. BEHAVIOURAL IRREGULARITIES & TAPRI DRAIN METRICS")
    print("-" * 75)
    micro = (df["Amount"] <= 100).sum()
    print(f" • Micro-expenses (Tapri / Impulsive <= INR 100): {micro:,} txns ({micro/total_txns*100:.1f}% of total volume)")
    print(" • Top 5 Sub-category Drain Verticals:")
    top_sub = df.groupby(["Category", "Sub-category"])["Amount"].sum().sort_values(ascending=False).head(5)
    for (c, s), amt in top_sub.items():
        print(f"    - {c} -> {s}: INR {amt:,.2f}")

    print("\n" + "-" * 75)
    print(" E. MONTHLY CONDITION & RUNWAY ENGINE")
    print("-" * 75)
    simulated_spent = 34200.0
    daily_burn = 1950.0
    depletion_day = int(monthly_budget / daily_burn)
    print(f" • Monthly Budget Limit:  INR {monthly_budget:,.2f}")
    print(f" • Simulated Spent:       INR {simulated_spent:,.2f} ({simulated_spent/monthly_budget*100:.1f}% used)")
    print(f" • Daily Burn Rate:       INR {daily_burn:,.2f}/day")
    print(f" • Predicted Depletion:   Day {depletion_day} of 30 ({30 - depletion_day} Days Deficit -> CRITICAL)")
    print("=" * 75)


def main():
    print("=" * 75)
    print(" 1. INGESTING RAW DATASET: daily_transactions.csv")
    print("=" * 75)
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found.")
        return

    raw_df = pd.read_csv(CSV_PATH)
    print(f"Raw Records:       {len(raw_df):,}")
    print(f"Raw Columns:       {list(raw_df.columns)}")
    print("\nMissing values per column in raw data:")
    print(raw_df.isnull().sum())
    print(f"\nDuplicate rows in raw data: {raw_df.duplicated().sum():,}")

    print("\n" + "=" * 75)
    print(" 2. RUNNING CLEANING & PREPROCESSING PIPELINE")
    print("=" * 75)
    clean_df = clean_and_preprocess(raw_df)
    print(f"Cleaned Expense Records: {len(clean_df):,}")
    print(f"Remaining nulls in critical fields:")
    print(clean_df[['Amount', 'Date', 'Category']].isnull().sum())

    run_eda(clean_df)


if __name__ == "__main__":
    main()
