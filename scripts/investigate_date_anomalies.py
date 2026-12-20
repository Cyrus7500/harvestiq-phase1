from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

df = pd.read_csv(FILE)


def parse_dates(series):
    """
    Parse ISO dates separately.
    Parse remaining formats using day-first interpretation.
    """

    values = series.astype("string").str.strip()

    result = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]"
    )

    # Identify YYYY-MM-DD format
    iso_mask = values.str.fullmatch(
        r"\d{4}-\d{2}-\d{2}",
        na=False
    )

    # Parse ISO dates without day-first interpretation
    result.loc[iso_mask] = pd.to_datetime(
        values.loc[iso_mask],
        format="%Y-%m-%d",
        errors="coerce"
    )

    # Parse remaining formats as day-first
    result.loc[~iso_mask] = pd.to_datetime(
        values.loc[~iso_mask],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    return result


# Correct date parsing
df["TXN_DATE_PARSED"] = parse_dates(df["TXN_DATE"])
df["PAY_DATE_PARSED"] = parse_dates(df["PAY_DATE"])


# 1. Payment before transaction
payment_before_txn = df[
    df["PAY_DATE_PARSED"].notna()
    & df["TXN_DATE_PARSED"].notna()
    & (
        df["PAY_DATE_PARSED"]
        < df["TXN_DATE_PARSED"]
    )
]

print("\n========== PAYMENT BEFORE TRANSACTION ==========")
print("Total records:", len(payment_before_txn))

print(
    payment_before_txn[
        ["TXN_NO", "TXN_DATE", "PAY_DATE", "SOURCE_MONTH"]
    ].head(20).to_string(index=False)
)


# 2. Source month mismatch
df["TXN_MONTH"] = (
    df["TXN_DATE_PARSED"].dt.strftime("%Y_%m")
)

df["SOURCE_MONTH_MISMATCH"] = (
    df["TXN_MONTH"] != df["SOURCE_MONTH"]
)

mismatches = df[df["SOURCE_MONTH_MISMATCH"]]

print("\n========== SOURCE MONTH MISMATCH ==========")
print("Total mismatches:", len(mismatches))

print(
    mismatches[
        ["TXN_NO", "TXN_DATE", "SOURCE_MONTH", "TXN_MONTH"]
    ].head(20).to_string(index=False)
)


# 3. Dates outside expected source period
outside_period = df[
    (df["TXN_DATE_PARSED"] < "2025-12-01")
    | (df["TXN_DATE_PARSED"] >= "2026-12-01")
]

print("\n========== TRANSACTION DATES OUTSIDE SOURCE PERIOD ==========")
print("Total records:", len(outside_period))

print(
    outside_period[
        ["TXN_NO", "TXN_DATE", "SOURCE_MONTH"]
    ].head(20).to_string(index=False)
)


# 4. Date parsing summary
print("\n========== DATE PARSING SUMMARY ==========")

print(
    "Invalid transaction dates:",
    df["TXN_DATE_PARSED"].isna().sum()
)

print(
    "Invalid non-empty payment dates:",
    (
        df["PAY_DATE"].notna()
        & df["PAY_DATE_PARSED"].isna()
    ).sum()
)

print(
    "Missing payment dates:",
    df["PAY_DATE"].isna().sum()
)

print(
    "Transaction date range:",
    df["TXN_DATE_PARSED"].min(),
    "to",
    df["TXN_DATE_PARSED"].max()
)

print(
    "Payment date range:",
    df["PAY_DATE_PARSED"].min(),
    "to",
    df["PAY_DATE_PARSED"].max()
)

print("\nDate investigation completed.")