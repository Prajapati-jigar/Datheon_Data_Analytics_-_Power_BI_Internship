
# ==================================================
# CUSTOMER COHORT & CHURN ANALYTICS
# STEP 3: DATA CLEANING & PREPROCESSING
# File: 02_data_cleaning.py
# ==================================================

import pandas as pd
from pathlib import Path

print("=" * 60)
print("CUSTOMER CHURN - DATA CLEANING")
print("=" * 60)

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "Dataset" / "telco_customer_churn.csv"
OUTPUT_DIR = BASE_DIR / "Output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 1. Load Dataset
# --------------------------------

print("\n1. Loading Dataset...")

df = pd.read_csv(DATASET_PATH)

print("Original Dataset Shape:", df.shape)

# --------------------------------
# 2. Standardize Column Names
# --------------------------------

df.columns = df.columns.str.strip()

# --------------------------------
# 3. Remove Extra Spaces
# --------------------------------

for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# --------------------------------
# 4. Check Missing Values
# --------------------------------

print("\n2. Missing Values Before Cleaning:")
print(df.isnull().sum())

# --------------------------------
# 5. Convert TotalCharges
# --------------------------------

if "TotalCharges" in df.columns:

    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"],
        errors="coerce"
    )

    print("\nTotalCharges converted to numeric.")


# --------------------------------
# 6. Handle Missing Values
# --------------------------------

print("\n3. Handling Missing Values...")

# TotalCharges: New customers with tenure 0
if "TotalCharges" in df.columns and "tenure" in df.columns:

    new_customers = df["tenure"] == 0

    df.loc[
        new_customers & df["TotalCharges"].isnull(),
        "TotalCharges"
    ] = 0

# Numeric columns: fill remaining missing values
numeric_columns = df.select_dtypes(
    include="number"
).columns

for col in numeric_columns:

    if df[col].isnull().any():

        df[col] = df[col].fillna(
            df[col].median()
        )

# Categorical columns: fill with mode
categorical_columns = df.select_dtypes(
    include="object"
).columns

for col in categorical_columns:

    if df[col].isnull().any():

        mode_value = df[col].mode()

        if not mode_value.empty:
            df[col] = df[col].fillna(mode_value[0])

print("Missing values handled successfully.")

# --------------------------------
# 7. Remove Duplicate Customers
# --------------------------------

print("\n4. Checking Duplicate Customers...")

if "customerID" in df.columns:

    duplicate_count = df["customerID"].duplicated().sum()

    print("Duplicate Customer IDs:", duplicate_count)

    df = df.drop_duplicates(
        subset=["customerID"],
        keep="first"
    )

# --------------------------------
# 8. Validate Numeric Columns
# --------------------------------

print("\n5. Validating Numeric Columns...")

if "tenure" in df.columns:
    invalid_tenure = (
        (df["tenure"] < 0) |
        (df["tenure"] > 100)
    ).sum()

    print("Invalid Tenure Records:", invalid_tenure)

if "MonthlyCharges" in df.columns:
    print(
        "Invalid Monthly Charges:",
        (df["MonthlyCharges"] < 0).sum()
    )

if "TotalCharges" in df.columns:
    print(
        "Invalid Total Charges:",
        (df["TotalCharges"] < 0).sum()
    )

# --------------------------------
# 9. Validate Churn Values
# --------------------------------

print("\n6. Churn Value Validation:")

if "Churn" in df.columns:
    print(df["Churn"].value_counts(dropna=False))

    valid_churn = ["Yes", "No"]

    invalid_churn = ~df["Churn"].isin(valid_churn)

    print(
        "Invalid Churn Values:",
        invalid_churn.sum()
    )

# --------------------------------
# 10. Final Data Quality Check
# --------------------------------

print("\n7. Final Data Quality Check")

print("Final Dataset Shape:", df.shape)

print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nDuplicate Rows:", df.duplicated().sum())

# --------------------------------
# 11. Save Clean Dataset
# --------------------------------

CLEAN_FILE = OUTPUT_DIR / "cleaned_data.csv"

df.to_csv(CLEAN_FILE, index=False)

print("\nCleaned Dataset Saved Successfully!")

print("File Location:", CLEAN_FILE)

# --------------------------------
# 12. Final Summary
# --------------------------------

print("\n" + "=" * 60)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 60)

print("Total Customers:", len(df))
print("Total Columns:", len(df.columns))
