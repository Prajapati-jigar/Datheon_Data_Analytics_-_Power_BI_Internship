
# ============================================
# CUSTOMER COHORT & CHURN ANALYTICS
# STEP 2: DATASET LOADING
# File: 01_data_loading.py
# ============================================

import pandas as pd
from pathlib import Path

print("=" * 55)
print("CUSTOMER COHORT & CHURN ANALYTICS")
print("=" * 55)

# Project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATASET_PATH = BASE_DIR / "Dataset" / "telco_customer_churn.csv"

# Check dataset exists
if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

# Load dataset
print("\nLoading dataset...")

df = pd.read_csv(DATASET_PATH)

# Dataset information
print("\nDataset Loaded Successfully!")

print("\n1. Dataset Shape:")
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

print("\n2. Column Names:")
print(df.columns.tolist())

print("\n3. First 5 Records:")
print(df.head())

print("\n4. Dataset Information:")
df.info()

print("\n5. Missing Values:")
print(df.isnull().sum())

# Check duplicate records
print("\n6. Duplicate Records:")
print(df.duplicated().sum())

# Churn distribution
if "Churn" in df.columns:

    print("\n7. Churn Distribution:")
    print(df["Churn"].value_counts())

    print("\nChurn Percentage:")
    print(
        df["Churn"].value_counts(normalize=True) * 100
    )

# Check required columns
required_columns = [
    "customerID",
    "tenure",
    "Contract",
    "PaymentMethod",
    "MonthlyCharges",
    "Churn"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    print("\nWARNING: Required columns missing:")
    print(missing_columns)
else:
    print("\nAll required columns are available!")

print("\n" + "=" * 55)
print("DATASET LOADING COMPLETED")
print("=" * 55)
