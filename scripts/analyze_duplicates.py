from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

df = pd.read_csv(FILE)

# Duplicate transaction numbers
duplicate_txn = df[
    df["TXN_NO"].duplicated(keep=False)
].sort_values("TXN_NO")

print("\n========== DUPLICATE TRANSACTION NUMBERS ==========")

print("Total records involved:", len(duplicate_txn))

print(
    "Unique duplicate transaction numbers:",
    duplicate_txn["TXN_NO"].nunique()
)

print(
    "Repeated occurrences beyond first:",
    df["TXN_NO"].duplicated().sum()
)

# Exact duplicate rows
exact_duplicates = df[df.duplicated(keep=False)]

print("\n========== EXACT DUPLICATE ROWS ==========")

print("Total records involved:", len(exact_duplicates))

print(
    "Extra duplicate copies:",
    df.duplicated().sum()
)

# Transaction numbers with different record details
different_records = (
    duplicate_txn.groupby("TXN_NO")
    .filter(lambda group: len(group.drop_duplicates()) > 1)
)

print("\n========== DUPLICATE TXN WITH DIFFERENT DETAILS ==========")

print(
    "Transaction numbers:",
    different_records["TXN_NO"].nunique()
)

print(
    different_records[
        [
            "TXN_NO",
            "TXN_DATE",
            "PARTY_NAME",
            "QTY",
            "UNIT",
            "RATE",
            "AMOUNT",
            "SOURCE_MONTH"
        ]
    ].head(30).to_string(index=False)
)

print("\nDuplicate investigation completed.")