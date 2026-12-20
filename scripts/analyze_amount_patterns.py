from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

df = pd.read_csv(FILE)

# Convert relevant columns
for col in ["QTY", "RATE", "AMOUNT"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Calculate amount ratio
df["EXPECTED_AMOUNT"] = df["QTY"] * df["RATE"]

df["AMOUNT_RATIO"] = (
    df["AMOUNT"] / df["EXPECTED_AMOUNT"]
)

print("\n========== AMOUNT RATIO BY UNIT ==========")

print(
    df.groupby("UNIT")["AMOUNT_RATIO"]
    .agg(["count", "mean", "median", "min", "max"])
    .round(3)
)

print("\n========== COMMON AMOUNT RATIOS ==========")

print(
    df["AMOUNT_RATIO"]
    .round(2)
    .value_counts()
    .head(20)
)

print("\n========== AMOUNT RATIO DISTRIBUTION BY UNIT ==========")

for unit in df["UNIT"].dropna().unique():

    print(f"\nUNIT: {unit}")

    subset = df[df["UNIT"] == unit]

    print(
        subset["AMOUNT_RATIO"]
        .round(2)
        .value_counts()
        .head(10)
    )

print("\n========== SAMPLE RECORDS ==========")

print(
    df[
        [
            "TXN_NO",
            "QTY",
            "UNIT",
            "RATE",
            "AMOUNT",
            "EXPECTED_AMOUNT",
            "AMOUNT_RATIO",
            "DEDUCTION_KG"
        ]
    ].head(30).to_string(index=False)
)

print("\nAnalysis completed.")