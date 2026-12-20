import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

RAW_FILE = ROOT / "data" / "raw" / "raw_client_purchases.csv"
STAGING_DIR = ROOT / "data" / "staging"

OUTPUT_FILE = STAGING_DIR / "purchases_staging.csv"
SUMMARY_FILE = STAGING_DIR / "staging_summary.json"


def parse_dates(series):
    """Parse ISO and non-ISO date formats safely."""

    values = series.astype("string").str.strip()

    result = pd.Series(
        pd.NaT,
        index=series.index,
        dtype="datetime64[ns]"
    )

    iso_mask = values.str.fullmatch(
        r"\d{4}-\d{2}-\d{2}",
        na=False
    )

    result.loc[iso_mask] = pd.to_datetime(
        values.loc[iso_mask],
        format="%Y-%m-%d",
        errors="coerce"
    )

    result.loc[~iso_mask] = pd.to_datetime(
        values.loc[~iso_mask],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    return result


def main():

    STAGING_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading raw dataset...")

    df = pd.read_csv(
        RAW_FILE,
        dtype="string",
        keep_default_na=False
    )

    original_records = len(df)

    # Standardize column names.
    df.columns = df.columns.str.strip().str.upper()

    # Standardize text whitespace without changing business values.
    for column in df.select_dtypes(include="string").columns:
        df[column] = df[column].str.strip()

    # Preserve empty strings as missing values in staging.
    df = df.replace("", pd.NA)

    print("Parsing date columns...")

    df["TXN_DATE"] = parse_dates(df["TXN_DATE"])
    df["PAY_DATE"] = parse_dates(df["PAY_DATE"])

    print("Converting numeric columns...")

    numeric_columns = ["QTY", "RATE", "AMOUNT"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    print("Creating quality flags...")

    df["FLAG_MISSING_PAYMENT_DATE"] = df["PAY_DATE"].isna()

    df["FLAG_PAYMENT_BEFORE_TRANSACTION"] = (
        df["PAY_DATE"].notna()
        & df["TXN_DATE"].notna()
        & (df["PAY_DATE"] < df["TXN_DATE"])
    )

    df["FLAG_DUPLICATE_TXN_NO"] = (
        df["TXN_NO"].duplicated(keep=False)
    )

    df["FLAG_PLACEHOLDER_PARTY"] = (
        df["PARTY_NAME"]
        .str.upper()
        .str.strip()
        .isin(["TEST", "DEMO", "TEST ENTRY"])
    )

    df["FLAG_NON_POSITIVE_QTY"] = (
        df["QTY"].notna() & (df["QTY"] <= 0)
    )

    df["FLAG_NON_POSITIVE_RATE"] = (
        df["RATE"].notna() & (df["RATE"] <= 0)
    )

    print("Saving staging dataset...")

    df.to_csv(
        OUTPUT_FILE,
        index=False,
        date_format="%Y-%m-%d"
    )

    summary = {
        "total_records": int(len(df)),
        "original_records": int(original_records),
        "records_preserved": bool(len(df) == original_records),
        "total_columns": int(len(df.columns)),
        "missing_payment_dates": int(
            df["FLAG_MISSING_PAYMENT_DATE"].sum()
        ),
        "payment_before_transaction": int(
            df["FLAG_PAYMENT_BEFORE_TRANSACTION"].sum()
        ),
        "duplicate_transaction_records": int(
            df["FLAG_DUPLICATE_TXN_NO"].sum()
        ),
        "placeholder_party_records": int(
            df["FLAG_PLACEHOLDER_PARTY"].sum()
        ),
        "non_positive_quantity": int(
            df["FLAG_NON_POSITIVE_QTY"].sum()
        ),
        "non_positive_rate": int(
            df["FLAG_NON_POSITIVE_RATE"].sum()
        ),
        "output_file": str(OUTPUT_FILE.relative_to(ROOT))
    }

    with open(SUMMARY_FILE, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nSTAGING COMPLETED")
    print(json.dumps(summary, indent=4))


if __name__ == "__main__":
    main()