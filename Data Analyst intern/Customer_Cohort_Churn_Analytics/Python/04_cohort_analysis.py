
# ============================================================
# CUSTOMER COHORT & CHURN ANALYTICS
# STEP 5: COHORT ANALYSIS & RETENTION MATRIX
# File: 04_cohort_analysis.py
# ============================================================

import pandas as pd
from pathlib import Path

print("=" * 70)
print("       CUSTOMER COHORT & RETENTION ANALYSIS")
print("=" * 70)

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "Output" / "cleaned_data.csv"
OUTPUT_DIR = BASE_DIR / "Output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. LOAD DATASET
# ------------------------------------------------------------

print("\n1. Loading Cleaned Dataset...")

df = pd.read_csv(INPUT_FILE)

print("Dataset Loaded Successfully!")
print("Total Customers:", len(df))

# ------------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ------------------------------------------------------------

required_columns = [
    "customerID",
    "tenure",
    "Churn",
    "Contract",
    "PaymentMethod"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

# ------------------------------------------------------------
# 4. DATA PREPARATION
# ------------------------------------------------------------

df["tenure"] = pd.to_numeric(
    df["tenure"], errors="coerce"
)

df["Churn"] = (
    df["Churn"].astype(str).str.strip()
)

df = df[
    df["tenure"].notna() &
    df["Churn"].isin(["Yes", "No"])
].copy()

# Remove duplicate customer IDs
df = df.drop_duplicates(
    subset=["customerID"],
    keep="first"
)

# Retention flag
df["Retained"] = (
    df["Churn"] == "No"
).astype(int)

print("\n2. Data Preparation Completed.")

# ------------------------------------------------------------
# 5. CREATE TENURE COHORTS
# ------------------------------------------------------------

print("\n3. Creating Customer Tenure Cohorts...")

tenure_bins = [
    0, 12, 24, 36, 48, 60, 72
]

tenure_labels = [
    "0-12 Months",
    "13-24 Months",
    "25-36 Months",
    "37-48 Months",
    "49-60 Months",
    "61-72 Months"
]

df["Tenure_Cohort"] = pd.cut(
    df["tenure"],
    bins=tenure_bins,
    labels=tenure_labels,
    include_lowest=True,
    right=True
)

print(df["Tenure_Cohort"].value_counts(
    sort=False, dropna=False
))

# ------------------------------------------------------------
# 6. COHORT SUMMARY
# ------------------------------------------------------------

print("\n4. COHORT SUMMARY")
print("-" * 70)

cohort_summary = (
    df.groupby(
        "Tenure_Cohort",
        observed=False
    )
    .agg(
        Total_Customers=("customerID", "nunique"),
        Retained_Customers=("Retained", "sum")
    )
    .reset_index()
)

cohort_summary["Churned_Customers"] = (
    cohort_summary["Total_Customers"]
    - cohort_summary["Retained_Customers"]
)

cohort_summary["Retention_Rate_%"] = (
    cohort_summary["Retained_Customers"]
    / cohort_summary["Total_Customers"].replace(0, pd.NA)
    * 100
).fillna(0).round(2)

cohort_summary["Churn_Rate_%"] = (
    100 - cohort_summary["Retention_Rate_%"]
).round(2)

print(cohort_summary.to_string(index=False))

cohort_summary.to_csv(
    OUTPUT_DIR / "cohort_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 7. COHORT RETENTION MATRIX BY CONTRACT
# ------------------------------------------------------------

print("\n5. COHORT RETENTION MATRIX - CONTRACT")
print("-" * 70)

cohort_contract = (
    df.pivot_table(
        index="Tenure_Cohort",
        columns="Contract",
        values="Retained",
        aggfunc="mean",
        observed=False
    ) * 100
)

cohort_contract = cohort_contract.round(2)

print(cohort_contract)

cohort_contract.to_csv(
    OUTPUT_DIR / "cohort_retention_matrix.csv"
)

# ------------------------------------------------------------
# 8. COHORT RETENTION MATRIX BY PAYMENT METHOD
# ------------------------------------------------------------

print("\n6. COHORT RETENTION MATRIX - PAYMENT METHOD")
print("-" * 70)

cohort_payment = (
    df.pivot_table(
        index="Tenure_Cohort",
        columns="PaymentMethod",
        values="Retained",
        aggfunc="mean",
        observed=False
    ) * 100
)

cohort_payment = cohort_payment.round(2)

print(cohort_payment)

cohort_payment.to_csv(
    OUTPUT_DIR / "cohort_payment_retention.csv"
)

# ------------------------------------------------------------
# 9. CUSTOMER RETENTION BY INDIVIDUAL TENURE
# ------------------------------------------------------------

print("\n7. RETENTION BY INDIVIDUAL TENURE")
print("-" * 70)

tenure_retention = (
    df.groupby("tenure")
    .agg(
        Total_Customers=("customerID", "nunique"),
        Retained_Customers=("Retained", "sum")
    )
    .reset_index()
)

tenure_retention["Retention_Rate_%"] = (
    tenure_retention["Retained_Customers"]
    / tenure_retention["Total_Customers"].replace(0, pd.NA)
    * 100
).fillna(0).round(2)

tenure_retention["Churn_Rate_%"] = (
    100 - tenure_retention["Retention_Rate_%"]
).round(2)

print(tenure_retention.head(15).to_string(index=False))

tenure_retention.to_csv(
    OUTPUT_DIR / "tenure_retention_analysis.csv",
    index=False
)

# ------------------------------------------------------------
# 10. COHORT ANALYSIS BY PAYMENT METHOD
# ------------------------------------------------------------

print("\n8. DETAILED COHORT AND PAYMENT ANALYSIS")
print("-" * 70)

cohort_payment_detail = (
    df.groupby(
        ["Tenure_Cohort", "PaymentMethod"],
        observed=False
    )
    .agg(
        Total_Customers=("customerID", "nunique"),
        Retained_Customers=("Retained", "sum")
    )
    .reset_index()
)

cohort_payment_detail["Retention_Rate_%"] = (
    cohort_payment_detail["Retained_Customers"]
    / cohort_payment_detail["Total_Customers"].replace(0, pd.NA)
    * 100
).fillna(0).round(2)

cohort_payment_detail.to_csv(
    OUTPUT_DIR / "cohort_payment_detail.csv",
    index=False
)

# ------------------------------------------------------------
# 11. BEST AND WORST COHORT
# ------------------------------------------------------------

print("\n9. COHORT INSIGHTS")
print("-" * 70)

valid_cohorts = cohort_summary[
    cohort_summary["Total_Customers"] > 0
]

if not valid_cohorts.empty:

    best_cohort = valid_cohorts.loc[
        valid_cohorts["Retention_Rate_%"].idxmax()
    ]

    worst_cohort = valid_cohorts.loc[
        valid_cohorts["Retention_Rate_%"].idxmin()
    ]

    print(
        "Best Retention Cohort:",
        best_cohort["Tenure_Cohort"]
    )

    print(
        "Best Retention Rate:",
        best_cohort["Retention_Rate_%"], "%"
    )

    print(
        "\nLowest Retention Cohort:",
        worst_cohort["Tenure_Cohort"]
    )

    print(
        "Lowest Retention Rate:",
        worst_cohort["Retention_Rate_%"], "%"
    )

# ------------------------------------------------------------
# 12. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("COHORT ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 70)

print("\nGenerated Output Files:")

for file in sorted(OUTPUT_DIR.glob("*.csv")):
    print("-", file.name)

print("\nAll Cohort Analysis Files Saved Successfully!")
