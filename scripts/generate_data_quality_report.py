from pathlib import Path
import json
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"
OUTPUT_FILE = PROJECT_ROOT / "reports/data_quality_summary.json"


def parse_dates(series):
    """Parse ISO and other mixed date formats safely."""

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

    df = pd.read_csv(INPUT_FILE)

    total_records = len(df)

    # --------------------------------
    # 1. DATASET OVERVIEW
    # --------------------------------

    overview = {
        "total_records": total_records,
        "total_columns": len(df.columns),
        "source_files": int(df["SOURCE_FILE"].nunique()),
        "source_months": int(df["SOURCE_MONTH"].nunique()),
        "columns": df.columns.tolist()
    }

    # --------------------------------
    # 2. MISSING VALUES
    # --------------------------------

    missing = df.isnull().sum()

    missing_summary = {
        col: int(count)
        for col, count in missing.items()
        if count > 0
    }

    # --------------------------------
    # 3. DATE VALIDATION
    # --------------------------------

    txn_dates = parse_dates(df["TXN_DATE"])
    pay_dates = parse_dates(df["PAY_DATE"])

    payment_before_txn = (
        txn_dates.notna()
        & pay_dates.notna()
        & (pay_dates < txn_dates)
    )

    txn_month = txn_dates.dt.strftime("%Y_%m")

    source_month_mismatch = (
        txn_month.notna()
        & (txn_month != df["SOURCE_MONTH"].astype(str))
    )

    date_quality = {
        "invalid_transaction_dates": int(txn_dates.isna().sum()),
        "invalid_non_empty_payment_dates": int(
            (df["PAY_DATE"].notna() & pay_dates.isna()).sum()
        ),
        "missing_payment_dates": int(df["PAY_DATE"].isna().sum()),
        "payment_before_transaction": int(payment_before_txn.sum()),
        "source_month_mismatches": int(source_month_mismatch.sum()),
        "transaction_date_min": str(txn_dates.min().date()),
        "transaction_date_max": str(txn_dates.max().date()),
        "payment_date_min": str(pay_dates.min().date()),
        "payment_date_max": str(pay_dates.max().date())
    }

    # --------------------------------
    # 4. DUPLICATE ANALYSIS
    # --------------------------------

    duplicate_ids = df["TXN_NO"].duplicated(keep=False)

    duplicate_records = df[duplicate_ids].copy()

    exact_duplicate_records = int(
        df.duplicated(keep=False).sum()
    )

    extra_exact_duplicates = int(
        df.duplicated().sum()
    )

    duplicate_groups = duplicate_records.groupby("TXN_NO")

    duplicate_versions = int(
        duplicate_groups.apply(
            lambda group: len(group.drop_duplicates())
        ).gt(1).sum()
    )

    placeholder_pattern = r"demo|test"

    placeholder_mask = (
        duplicate_records["PARTY_NAME"]
        .astype("string")
        .str.contains(
            placeholder_pattern,
            case=False,
            na=False
        )
    )

    placeholder_ids = int(
        duplicate_records.loc[
            placeholder_mask, "TXN_NO"
        ].nunique()
    )

    duplicate_quality = {
        "records_in_duplicate_groups": int(duplicate_ids.sum()),
        "unique_repeated_transaction_ids": int(
            duplicate_records["TXN_NO"].nunique()
        ),
        "repeated_occurrences_beyond_first": int(
            df["TXN_NO"].duplicated().sum()
        ),
        "records_in_exact_duplicate_groups": exact_duplicate_records,
        "extra_exact_duplicate_copies": extra_exact_duplicates,
        "ids_with_different_record_versions": duplicate_versions,
        "ids_with_possible_placeholder_names": placeholder_ids
    }

    # --------------------------------
    # 5. MIXED DATA-TYPE ANALYSIS
    # --------------------------------

    mixed_quality = {}

    for col in ["MOISTURE", "DEDUCTION_KG"]:

        numeric_values = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        non_numeric = df[
            df[col].notna() & numeric_values.isna()
        ][col]

        mixed_quality[col] = {
            "non_empty_records": int(df[col].notna().sum()),
            "numeric_records": int(numeric_values.notna().sum()),
            "non_numeric_records": int(non_numeric.count()),
            "common_non_numeric_values": {
                str(key): int(value)
                for key, value in non_numeric.value_counts().head(10).items()
            }
        }

    # --------------------------------
    # 6. AMOUNT RATIO ANALYSIS
    # --------------------------------

    amount_df = df.copy()

    for col in ["QTY", "RATE", "AMOUNT"]:
        amount_df[col] = pd.to_numeric(
            amount_df[col],
            errors="coerce"
        )

    expected_amount = (
        amount_df["QTY"] * amount_df["RATE"]
    )

    valid_amount = (
        expected_amount.notna()
        & amount_df["AMOUNT"].notna()
        & (expected_amount != 0)
    )

    amount_df["AMOUNT_RATIO"] = pd.NA

    amount_df.loc[valid_amount, "AMOUNT_RATIO"] = (
        amount_df.loc[valid_amount, "AMOUNT"]
        / expected_amount[valid_amount]
    )

    ratio_summary = {}

    for unit, group in amount_df.groupby("UNIT"):

        ratios = group["AMOUNT_RATIO"].dropna()

        ratio_summary[str(unit)] = {
            "records": int(len(group)),
            "valid_ratios": int(ratios.count()),
            "median_ratio": round(float(ratios.median()), 3),
            "mean_ratio": round(float(ratios.mean()), 3),
            "common_ratios": {
                str(key): int(value)
                for key, value in
                ratios.round(2).value_counts().head(10).items()
            }
        }

    # --------------------------------
    # 7. FINAL REPORT
    # --------------------------------

    report = {
        "dataset_overview": overview,
        "missing_values": missing_summary,
        "date_quality": date_quality,
        "duplicate_quality": duplicate_quality,
        "mixed_data_types": mixed_quality,
        "amount_ratio_analysis": ratio_summary
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== DATA QUALITY REPORT ==========")

    print("Total records:", total_records)
    print("Source files:", overview["source_files"])

    print("\nDate quality:")
    print(date_quality)

    print("\nDuplicate quality:")
    print(duplicate_quality)

    print("\nAmount ratios by unit:")
    print(json.dumps(ratio_summary, indent=4))

    print("\nReport saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()