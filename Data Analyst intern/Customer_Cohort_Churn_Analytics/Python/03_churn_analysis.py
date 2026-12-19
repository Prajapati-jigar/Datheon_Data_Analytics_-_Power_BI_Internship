
# ============================================================
# CUSTOMER COHORT & CHURN ANALYTICS
# STEP 4: CUSTOMER CHURN ANALYSIS
# File: 03_churn_analysis.py
# ============================================================

import pandas as pd
from pathlib import Path

print("=" * 65)
print("       CUSTOMER COHORT & CHURN ANALYSIS")
print("              STEP 4: CHURN ANALYSIS")
print("=" * 65)

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "Output" / "cleaned_data.csv"
OUTPUT_DIR = BASE_DIR / "Output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 2. LOAD CLEANED DATASET
# ------------------------------------------------------------

print("\n1. Loading Cleaned Dataset...")

df = pd.read_csv(INPUT_FILE)

print("Dataset Loaded Successfully!")
print("Total Records:", len(df))

# ------------------------------------------------------------
# 3. DATA VALIDATION
# ------------------------------------------------------------

required_columns = [
    "customerID",
    "Churn",
    "Contract",
    "PaymentMethod",
    "InternetService",
    "TechSupport",
    "tenure",
    "MonthlyCharges"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df["Churn"] = df["Churn"].astype(str).str.strip()

df = df[df["Churn"].isin(["Yes", "No"])].copy()

df["tenure"] = pd.to_numeric(
    df["tenure"], errors="coerce"
)

df["MonthlyCharges"] = pd.to_numeric(
    df["MonthlyCharges"], errors="coerce"
)

# ------------------------------------------------------------
# 4. BASELINE CHURN ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("2. BASELINE CHURN ANALYSIS")
print("-" * 65)

total_customers = len(df)

churned_customers = (df["Churn"] == "Yes").sum()

retained_customers = (df["Churn"] == "No").sum()

churn_rate = (
    churned_customers / total_customers * 100
    if total_customers > 0 else 0
)

retention_rate = (
    retained_customers / total_customers * 100
    if total_customers > 0 else 0
)

print("Total Customers:", total_customers)
print("Churned Customers:", churned_customers)
print("Retained Customers:", retained_customers)

print(f"Overall Churn Rate: {churn_rate:.2f}%")
print(f"Overall Retention Rate: {retention_rate:.2f}%")

# Save baseline summary

baseline = pd.DataFrame({
    "Metric": [
        "Total Customers",
        "Churned Customers",
        "Retained Customers",
        "Churn Rate (%)",
        "Retention Rate (%)"
    ],
    "Value": [
        total_customers,
        churned_customers,
        retained_customers,
        round(churn_rate, 2),
        round(retention_rate, 2)
    ]
})

baseline.to_csv(
    OUTPUT_DIR / "churn_summary.csv",
    index=False
)

# ------------------------------------------------------------
# 5. REUSABLE GROUP ANALYSIS FUNCTION
# ------------------------------------------------------------

def analyze_churn(df, group_column):

    result = (
        df.groupby(group_column, dropna=False)
        .agg(
            Total_Customers=("Churn", "count"),
            Churned_Customers=(
                "Churn",
                lambda x: (x == "Yes").sum()
            ),
            Avg_Monthly_Charges=(
                "MonthlyCharges", "mean"
            ),
            Avg_Tenure=("tenure", "mean")
        )
        .reset_index()
    )

    result["Retained_Customers"] = (
        result["Total_Customers"]
        - result["Churned_Customers"]
    )

    result["Churn_Rate_%"] = (
        result["Churned_Customers"]
        / result["Total_Customers"] * 100
    )

    result["Retention_Rate_%"] = (
        result["Retained_Customers"]
        / result["Total_Customers"] * 100
    )

    result["Avg_Monthly_Charges"] = (
        result["Avg_Monthly_Charges"].round(2)
    )

    result["Avg_Tenure"] = (
        result["Avg_Tenure"].round(2)
    )

    result["Churn_Rate_%"] = (
        result["Churn_Rate_%"].round(2)
    )

    result["Retention_Rate_%"] = (
        result["Retention_Rate_%"].round(2)
    )

    return result.sort_values(
        "Churn_Rate_%",
        ascending=False
    )

# ------------------------------------------------------------
# 6. CONTRACT ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("3. CHURN BY CONTRACT TYPE")
print("-" * 65)

contract_analysis = analyze_churn(
    df, "Contract"
)

print(contract_analysis.to_string(index=False))

contract_analysis.to_csv(
    OUTPUT_DIR / "contract_churn.csv",
    index=False
)

# ------------------------------------------------------------
# 7. PAYMENT METHOD ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("4. CHURN BY PAYMENT METHOD")
print("-" * 65)

payment_analysis = analyze_churn(
    df, "PaymentMethod"
)

print(payment_analysis.to_string(index=False))

payment_analysis.to_csv(
    OUTPUT_DIR / "payment_churn.csv",
    index=False
)

# ------------------------------------------------------------
# 8. INTERNET SERVICE ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("5. CHURN BY INTERNET SERVICE")
print("-" * 65)

internet_analysis = analyze_churn(
    df, "InternetService"
)

print(internet_analysis.to_string(index=False))

internet_analysis.to_csv(
    OUTPUT_DIR / "internet_churn.csv",
    index=False
)

# ------------------------------------------------------------
# 9. TENURE GROUP ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("6. CHURN BY TENURE GROUP")
print("-" * 65)

tenure_bins = [0, 12, 24, 36, 48, 60, 72]

tenure_labels = [
    "0-12 Months",
    "13-24 Months",
    "25-36 Months",
    "37-48 Months",
    "49-60 Months",
    "61-72 Months"
]

df["Tenure_Group"] = pd.cut(
    df["tenure"],
    bins=tenure_bins,
    labels=tenure_labels,
    include_lowest=True,
    right=True
)

tenure_analysis = analyze_churn(
    df, "Tenure_Group"
)

print(tenure_analysis.to_string(index=False))

tenure_analysis.to_csv(
    OUTPUT_DIR / "tenure_churn.csv",
    index=False
)

# ------------------------------------------------------------
# 10. MONTHLY CHARGES ANALYSIS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("7. CHURN BY MONTHLY CHARGES")
print("-" * 65)

charge_bins = [
    0, 25, 50, 75, 100, 125, float("inf")
]

charge_labels = [
    "0-25",
    "25-50",
    "50-75",
    "75-100",
    "100-125",
    "125+"
]

df["Monthly_Charge_Group"] = pd.cut(
    df["MonthlyCharges"],
    bins=charge_bins,
    labels=charge_labels,
    right=False
)

charge_analysis = analyze_churn(
    df, "Monthly_Charge_Group"
)

print(charge_analysis.to_string(index=False))

charge_analysis.to_csv(
    OUTPUT_DIR / "monthly_charges_churn.csv",
    index=False
)

# ------------------------------------------------------------
# 11. HIGH-RISK CUSTOMER SEGMENTS
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("8. HIGH-RISK CUSTOMER SEGMENTS")
print("-" * 65)

risk_analysis = (
    df.groupby(
        ["InternetService", "TechSupport", "Contract"],
        dropna=False
    )
    .agg(
        Total_Customers=("Churn", "count"),
        Churned_Customers=(
            "Churn",
            lambda x: (x == "Yes").sum()
        )
    )
    .reset_index()
)

risk_analysis["Churn_Rate_%"] = (
    risk_analysis["Churned_Customers"]
    / risk_analysis["Total_Customers"] * 100
).round(2)

# Keep segments with at least 30 customers
risk_analysis = risk_analysis[
    risk_analysis["Total_Customers"] >= 30
].copy()

risk_analysis["Risk_Level"] = (
    risk_analysis["Churn_Rate_%"]
    .apply(
        lambda x:
        "High Risk" if x >= churn_rate
        else "Lower Risk"
    )
)

risk_analysis = risk_analysis.sort_values(
    "Churn_Rate_%",
    ascending=False
)

print(risk_analysis.to_string(index=False))

risk_analysis.to_csv(
    OUTPUT_DIR / "high_risk_segments.csv",
    index=False
)

# ------------------------------------------------------------
# 12. FIBER OPTIC WITHOUT TECH SUPPORT
# ------------------------------------------------------------

print("\n" + "-" * 65)
print("9. FIBER OPTIC WITHOUT TECH SUPPORT")
print("-" * 65)

fiber_risk = df[
    (df["InternetService"] == "Fiber optic") &
    (df["TechSupport"] == "No")
]

fiber_total = len(fiber_risk)

fiber_churned = (
    fiber_risk["Churn"] == "Yes"
).sum()

fiber_churn_rate = (
    fiber_churned / fiber_total * 100
    if fiber_total > 0 else 0
)

print("Total Customers:", fiber_total)
print("Churned Customers:", fiber_churned)
print(f"Churn Rate: {fiber_churn_rate:.2f}%")

# ------------------------------------------------------------
# 13. BUSINESS INSIGHTS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("10. BUSINESS INSIGHTS & RECOMMENDATIONS")
print("=" * 65)

print(
    f"\nOverall Churn Rate: {churn_rate:.2f}%"
)

if not contract_analysis.empty:

    highest_contract = contract_analysis.iloc[0]

    print(
        "\nHighest Churn Contract:",
        highest_contract["Contract"]
    )

    print(
        "Contract Churn Rate:",
        highest_contract["Churn_Rate_%"], "%"
    )

if not payment_analysis.empty:

    highest_payment = payment_analysis.iloc[0]

    print(
        "\nHighest Churn Payment Method:",
        highest_payment["PaymentMethod"]
    )

    print(
        "Payment Churn Rate:",
        highest_payment["Churn_Rate_%"], "%"
    )

print(
    "\nFiber Optic + No Tech Support Churn:",
    f"{fiber_churn_rate:.2f}%"
)

print("\nSuggested Retention Strategies:")

print("1. Target high-risk contract segments.")
print("2. Improve customer technical support.")
print("3. Offer incentives for long-term contracts.")
print("4. Review pricing for high-charge customers.")
print("5. Improve customer onboarding.")

# ------------------------------------------------------------
# 14. FINAL OUTPUT
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("CHURN ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)

print("\nGenerated Files:")

for file in sorted(OUTPUT_DIR.glob("*.csv")):
    print("-", file.name)

print("\nAll Analysis Files Saved in Output Folder.")
