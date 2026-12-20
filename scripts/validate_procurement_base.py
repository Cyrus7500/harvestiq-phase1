import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FILE = ROOT / "data" / "analytical" / "procurement_base.csv"

df = pd.read_csv(FILE)

print("\n========== PROCUREMENT BASE VALIDATION ==========")

# 1. Transaction types
print("\nTransaction type distribution:")
print(df["TYPE"].value_counts())

# 2. Quantity conversion validation
expected_qty = df["QTY"] * df["UNIT"].map({
    "Kg": 0.01,
    "Man": 0.2,
    "Qtl": 1.0
})

qty_errors = (
    (df["QTY_QTL"] - expected_qty).abs() > 0.000001
).sum()

print("\nQuantity conversion errors:", qty_errors)

# 3. Rate conversion validation
expected_rate = df["RATE"].where(
    df["RATE"] >= 3000,
    df["RATE"] * 5
)

rate_errors = (
    (df["RATE_PER_QTL"] - expected_rate).abs() > 0.000001
).sum()

print("Rate conversion errors:", rate_errors)

# 4. Unit distribution
print("\nOriginal unit distribution:")
print(df["UNIT_ORIGINAL"].value_counts(dropna=False))

# 5. Rate basis distribution
print("\nRate basis distribution:")
print(df["RATE_BASIS"].value_counts())

# 6. Check excluded transaction types
excluded_types = ["Sale", "Lint Sale", "Seed Sale"]

remaining_sales = df["TYPE"].isin(excluded_types).sum()

print("\nRemaining sales records:", remaining_sales)

# 7. Final record count
print("\nTotal analytical records:", len(df))

print("\n========== VALIDATION COMPLETE ==========")