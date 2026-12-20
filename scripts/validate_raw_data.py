from pathlib import Path
import pandas as pd
import json

# ---------------------------------------
# CONFIGURATION
# ---------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# LOAD DATA
# ---------------------------------------

df = pd.read_csv(INPUT_FILE)

print("=" * 65)
print("HARVESTIQ - DATA QUALITY VALIDATION")
print("=" * 65)

print(f"\nTotal records: {len(df)}")
print(f"Total columns: {len(df.columns)}")

issues = {}

# ---------------------------------------
# 1. DUPLICATE CHECKS
# ---------------------------------------

issues["duplicate_txn_no"] = int(
    df["TXN_NO"].duplicated().sum()
)

issues["duplicate_full_rows"] = int(
    df.duplicated().sum()
)

# ---------------------------------------
# 2. MISSING VALUES
# ---------------------------------------

missing = df.isnull().sum()

issues["missing_values"] = {
    column: int(count)
    for column, count in missing.items()
    if count > 0
}

# ---------------------------------------
# 3. DATE VALIDATION
# ---------------------------------------

txn_dates = pd.to_datetime(
    df["TXN_DATE"],
    errors="coerce"
)

pay_dates = pd.to_datetime(
    df["PAY_DATE"],
    errors="coerce"
)

issues["invalid_txn_dates"] = int(
    (txn_dates.isna() & df["TXN_DATE"].notna()).sum()
)

issues["invalid_payment_dates"] = int(
    (pay_dates.isna() & df["PAY_DATE"].notna()).sum()
)

issues["payment_before_transaction"] = int(
    (
        pay_dates.notna()
        & txn_dates.notna()
        & (pay_dates < txn_dates)
    ).sum()
)

# ---------------------------------------
# 4. NUMERIC VALIDATION
# ---------------------------------------

numeric_columns = [
    "QTY",
    "RATE",
    "AMOUNT",
    "MOISTURE",
    "DEDUCTION_KG"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

issues["invalid_numeric_values"] = {
    column: int(df[column].isna().sum())
    for column in numeric_columns
}

# ---------------------------------------
# 5. PROCUREMENT VALIDATION
# ---------------------------------------

issues["non_positive_quantity"] = int(
    (df["QTY"] <= 0).sum()
)

issues["non_positive_rate"] = int(
    (df["RATE"] <= 0).sum()
)

issues["negative_amount"] = int(
    (df["AMOUNT"] < 0).sum()
)

issues["negative_deduction"] = int(
    (df["DEDUCTION_KG"] < 0).sum()
)

# ---------------------------------------
# 6. AMOUNT CONSISTENCY
# ---------------------------------------

calculated_amount = df["QTY"] * df["RATE"]

amount_mismatch = (
    df["AMOUNT"].notna()
    & calculated_amount.notna()
    & (
        (df["AMOUNT"] - calculated_amount).abs()
        > 1.0
    )
)

issues["amount_mismatch_over_1"] = int(
    amount_mismatch.sum()
)

# ---------------------------------------
# 7. MOISTURE VALIDATION
# ---------------------------------------

issues["negative_moisture"] = int(
    (df["MOISTURE"] < 0).sum()
)

issues["moisture_above_100"] = int(
    (df["MOISTURE"] > 100).sum()
)

# ---------------------------------------
# 8. REPORT GENERATION
# ---------------------------------------

report_file = REPORT_DIR / "data_quality_report.json"

with open(report_file, "w") as file:
    json.dump(issues, file, indent=4)

# ---------------------------------------
# SUMMARY
# ---------------------------------------

print("\nVALIDATION RESULTS")
print("-" * 65)

for key, value in issues.items():
    print(f"\n{key}:")
    print(value)

print("\n" + "=" * 65)
print("VALIDATION COMPLETED")
print(f"Report saved: {report_file}")
print("=" * 65)
