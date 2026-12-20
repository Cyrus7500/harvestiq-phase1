from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/duplicate_transaction_review.csv"

df = pd.read_csv(INPUT_FILE)

# Identify all repeated transaction IDs
duplicate_df = df[
    df["TXN_NO"].duplicated(keep=False)
].copy()

# Flag possible placeholder party names
placeholder_pattern = r"demo|test"

duplicate_df["PLACEHOLDER_PARTY"] = (
    duplicate_df["PARTY_NAME"]
    .astype("string")
    .str.contains(placeholder_pattern, case=False, na=False)
)

# Count records and distinct versions per transaction ID
summary = (
    duplicate_df.groupby("TXN_NO")
    .agg(
        RECORD_COUNT=("TXN_NO", "size"),
        UNIQUE_RECORDS=("TXN_NO", lambda x: len(
            duplicate_df.loc[x.index].drop_duplicates()
        )),
        PARTY_COUNT=("PARTY_NAME", "nunique"),
        QTY_COUNT=("QTY", "nunique"),
        AMOUNT_COUNT=("AMOUNT", "nunique"),
        SOURCE_MONTH_COUNT=("SOURCE_MONTH", "nunique"),
        HAS_PLACEHOLDER=("PLACEHOLDER_PARTY", "any")
    )
    .reset_index()
)

# Merge summary with detailed records
review = duplicate_df.merge(
    summary,
    on="TXN_NO",
    how="left"
)

# Sort for easier manual review
review = review.sort_values(
    ["HAS_PLACEHOLDER", "TXN_NO"],
    ascending=[False, True]
)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

review.to_csv(OUTPUT_FILE, index=False)

print("\n========== DUPLICATE REVIEW REPORT ==========")
print("Repeated transaction IDs:", summary.shape[0])
print("Records to review:", len(review))
print(
    "IDs containing possible placeholders:",
    summary["HAS_PLACEHOLDER"].sum()
)
print(
    "IDs with different record versions:",
    (summary["UNIQUE_RECORDS"] > 1).sum()
)
print(
    "IDs appearing in multiple source months:",
    (summary["SOURCE_MONTH_COUNT"] > 1).sum()
)

print("\nReport saved to:")
print(OUTPUT_FILE)

print("\nDuplicate review report completed.")