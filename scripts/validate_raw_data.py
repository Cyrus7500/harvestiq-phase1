from pathlib import Path
import pandas as pd
import json
import hashlib

from ingest_raw_data import parse_mixed_dates

# ---------------------------------------
# CONFIGURATION
# ---------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

SOURCE_DIR = Path(
    r"D:\Logicveda\SCGP_kapas_purchases_Dec25_Nov26"
)

REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------
# SHA-256 CHECKSUM FUNCTION
# ---------------------------------------

def calculate_sha256(file_path):
    sha256_hash = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()

def generate_checksum_report():

    checksum_rows = []

    for file_path in sorted(SOURCE_DIR.glob("*.csv")):

        checksum_rows.append({
            "SOURCE_FILE": file_path.name,
            "SHA256": calculate_sha256(file_path)
        })

    checksum_df = pd.DataFrame(checksum_rows)

    report_path = REPORT_DIR / "current_source_file_checksums.csv"

    checksum_df.to_csv(report_path, index=False)

    print(f"Checksum report saved: {report_path}")

    return checksum_df

def compare_checksum_reports(current_df):

    baseline_file = REPORT_DIR / "source_file_checksums.csv"

    if not baseline_file.exists():
        raise FileNotFoundError(
            "Original checksum baseline report not found."
        )

    baseline_df = pd.read_csv(baseline_file)

    # Original report columns: Path, Hash
    baseline_df["SOURCE_FILE"] = (
        baseline_df["Path"].astype(str).apply(
            lambda path: Path(path).name
        )
    )

    comparison = baseline_df.merge(
        current_df,
        on="SOURCE_FILE",
        how="outer",
        suffixes=("_ORIGINAL", "_CURRENT"),
        indicator=True
    )

    comparison["HASH_MATCH"] = (
    (comparison["_merge"] == "both")
    & (
        comparison["Hash"].astype("string").str.upper()
        == comparison["SHA256"].astype("string").str.upper()
    )
)

    comparison["STATUS"] = comparison["HASH_MATCH"].map({
        True: "PASS",
        False: "FAIL"
    })

    output_file = REPORT_DIR / "checksum_verification.csv"

    comparison.to_csv(output_file, index=False)

    print(f"Checksum verification saved: {output_file}")

    return comparison

def generate_monthly_reconciliation(loaded_df):

    reconciliation_rows = []

    for file_path in sorted(SOURCE_DIR.glob("*.csv")):

        original_df = pd.read_csv(file_path)

        original_count = len(original_df)

        loaded_count = int(
            (loaded_df["SOURCE_FILE"] == file_path.name).sum()
        )

        # No records are excluded by the ingestion pipeline.
        set_aside_count = 0

        reconciliation_status = (
            "PASS"
            if loaded_count + set_aside_count == original_count
            else "FAIL"
        )

        reconciliation_rows.append({
            "SOURCE_FILE": file_path.name,
            "SOURCE_MONTH": file_path.stem.replace(
                "SCGP_kapas_", ""
            ),
            "ORIGINAL_RECORDS": original_count,
            "LOADED_RECORDS": loaded_count,
            "SET_ASIDE_RECORDS": set_aside_count,
            "RECONCILED_RECORDS": loaded_count + set_aside_count,
            "STATUS": reconciliation_status
        })

    reconciliation_df = pd.DataFrame(reconciliation_rows)

    output_file = REPORT_DIR / "monthly_reconciliation.csv"

    reconciliation_df.to_csv(output_file, index=False)

    print(f"Monthly reconciliation saved: {output_file}")

    return reconciliation_df

# ---------------------------------------
# LOAD DATA
# ---------------------------------------

df = pd.read_csv(INPUT_FILE)

# Generate and verify source checksums
current_checksum_df = generate_checksum_report()

checksum_comparison = compare_checksum_reports(
    current_checksum_df
)

# Generate monthly reconciliation
reconciliation_df = generate_monthly_reconciliation(df)

print("=" * 65)
print("HARVESTIQ - DATA QUALITY VALIDATION")
print("=" * 65)

print(f"\nTotal records: {len(df)}")
print(f"Total columns: {len(df.columns)}")

issues = {}

# ---------------------------------------
# COLUMN VALIDATION SUMMARY
# ---------------------------------------

column_validation = {}

for column in df.columns:
    missing_count = int(
        df[column].isna().sum()
    )

    column_validation[column] = {
        "total_records": int(len(df)),
        "missing_values": missing_count,
        "non_missing_values": int(len(df) - missing_count),
        "status": "PASS" if missing_count == 0 else "REVIEW"
    }

    print(
        f"{column}: "
        f"{column_validation[column]['status']} "
        f"| Missing: {missing_count}"
    )

issues["column_validation"] = column_validation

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

txn_dates = parse_mixed_dates(df["TXN_DATE"])
pay_dates = parse_mixed_dates(df["PAY_DATE"])

txn_present = (
    df["TXN_DATE"].notna()
    & df["TXN_DATE"].astype("string").str.strip().ne("")
)

pay_present = (
    df["PAY_DATE"].notna()
    & df["PAY_DATE"].astype("string").str.strip().ne("")
)

issues["missing_txn_dates"] = int((~txn_present).sum())

issues["invalid_txn_dates"] = int(
    (txn_present & txn_dates.isna()).sum()
)

issues["missing_payment_dates"] = int((~pay_present).sum())

issues["invalid_payment_dates"] = int(
    (pay_present & pay_dates.isna()).sum()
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
    "AMOUNT"
]

for column in numeric_columns:
    numeric_values = pd.to_numeric(
        df[column],
        errors="coerce"
    )

    present = (
        df[column].notna()
        & df[column].astype("string").str.strip().ne("")
    )

    issues[f"invalid_{column.lower()}"] = int(
        (present & numeric_values.isna()).sum()
    )

# MOISTURE: numeric, percentage or descriptive values
moisture = df["MOISTURE"].astype("string").str.strip()

moisture_numeric = pd.to_numeric(
    moisture,
    errors="coerce"
)

moisture_percentage = moisture.str.match(
    r"^\d+(\.\d+)?\s*%$",
    na=False
)

moisture_text = moisture.str.fullmatch(
    r"[A-Za-z][A-Za-z\s-]*",
    na=False
)

moisture_present = (
    df["MOISTURE"].notna()
    & moisture.ne("")
)

issues["invalid_moisture"] = int(
    (
        moisture_present
        & ~(
            moisture_numeric.notna()
            | moisture_percentage
            | moisture_text
        )
    ).sum()
)

# DEDUCTION_KG: numeric or percentage values
deduction = df["DEDUCTION_KG"].astype("string").str.strip()

deduction_numeric = pd.to_numeric(
    deduction,
    errors="coerce"
)

deduction_percentage = deduction.str.match(
    r"^\d+(\.\d+)?\s*%$",
    na=False
)

deduction_present = (
    df["DEDUCTION_KG"].notna()
    & deduction.ne("")
)

issues["invalid_deduction_kg"] = int(
    (
        deduction_present
        & ~(
            deduction_numeric.notna()
            | deduction_percentage
        )
    ).sum()
)

# ---------------------------------------
# 5. PROCUREMENT VALIDATION
# ---------------------------------------

qty = pd.to_numeric(df["QTY"], errors="coerce")
rate = pd.to_numeric(df["RATE"], errors="coerce")
amount = pd.to_numeric(df["AMOUNT"], errors="coerce")

issues["non_positive_quantity"] = int(
    (qty.notna() & (qty <= 0)).sum()
)

issues["non_positive_rate"] = int(
    (rate.notna() & (rate <= 0)).sum()
)

issues["negative_amount"] = int(
    (amount.notna() & (amount < 0)).sum()
)

# DEDUCTION_KG percentage values are valid.
# Negative numeric values are flagged separately.
deduction_numeric = pd.to_numeric(
    df["DEDUCTION_KG"],
    errors="coerce"
)

issues["negative_deduction"] = int(
    (deduction_numeric.notna() & (deduction_numeric < 0)).sum()
)

# ---------------------------------------
# 6. AMOUNT CONSISTENCY
# ---------------------------------------

qty = pd.to_numeric(df["QTY"], errors="coerce")
rate = pd.to_numeric(df["RATE"], errors="coerce")
amount = pd.to_numeric(df["AMOUNT"], errors="coerce")

calculated_amount = qty * rate

amount_mismatch = (
    amount.notna()
    & calculated_amount.notna()
    & (
        (amount - calculated_amount).abs()
        > 1.0
    )
)

issues["amount_mismatch_over_1"] = int(
    amount_mismatch.sum()
)

# ---------------------------------------
# 7. MOISTURE VALIDATION
# ---------------------------------------

moisture_numeric = pd.to_numeric(
    df["MOISTURE"],
    errors="coerce"
)

issues["negative_moisture"] = int(
    (moisture_numeric.notna() & (moisture_numeric < 0)).sum()
)

issues["moisture_above_100"] = int(
    (moisture_numeric.notna() & (moisture_numeric > 100)).sum()
)


# ---------------------------------------
# 8. ROW-LEVEL STATUS VALIDATION
# ---------------------------------------

# Duplicate flags
duplicate_txn = df["TXN_NO"].duplicated(keep=False)
duplicate_full = df.duplicated(keep=False)

# Required field validation
missing_txn_no = df["TXN_NO"].isna() | (
    df["TXN_NO"].astype(str).str.strip() == ""
)

missing_type = df["TYPE"].isna() | (
    df["TYPE"].astype(str).str.strip() == ""
)

missing_variety = df["VARIETY"].isna() | (
    df["VARIETY"].astype(str).str.strip() == ""
)

invalid_unit = ~df["UNIT"].astype(str).str.strip().str.lower().isin(
    ["kg", "man", "qtl"]
)

# Confirmed validation failures
row_invalid = (
    missing_txn_no
    | missing_type
    | missing_variety
    | invalid_unit
    | (~txn_present)
    | (txn_present & txn_dates.isna())
    | (pay_present & pay_dates.isna())
    | (
        pay_dates.notna()
        & txn_dates.notna()
        & (pay_dates < txn_dates)
    )
)

# Numeric validation failures
for column in numeric_columns:
    values = pd.to_numeric(df[column], errors="coerce")
    present = (
        df[column].notna()
        & df[column].astype("string").str.strip().ne("")
    )
    row_invalid |= present & values.isna()

row_invalid |= (
    moisture_present
    & ~(
        moisture_numeric.notna()
        | moisture_percentage
        | moisture_text
    )
)

row_invalid |= (
    deduction_present
    & ~(
        deduction_numeric.notna()
        | deduction_percentage
    )
)

# Procurement validation failures
row_invalid |= qty.notna() & (qty <= 0)
row_invalid |= rate.notna() & (rate <= 0)
row_invalid |= amount.notna() & (amount < 0)
row_invalid |= (
    deduction_numeric.notna()
    & (deduction_numeric < 0)
)

row_invalid |= (
    moisture_numeric.notna()
    & (
        (moisture_numeric < 0)
        | (moisture_numeric > 100)
    )
)

# Test record flag
party_name = df.get(
    "PARTY_NAME",
    pd.Series("", index=df.index)
).fillna("").astype(str)

test_record = party_name.str.contains(
    r"TEST|DEMO",
    case=False,
    regex=True
)


# Create reasons
row_reasons = []

for i in df.index:
    reasons = []

    if missing_txn_no.iloc[i]:
        reasons.append("Missing TXN_NO")

    if missing_type.iloc[i]:
        reasons.append("Missing TYPE")

    if missing_variety.iloc[i]:
        reasons.append("Missing VARIETY")

    if invalid_unit.iloc[i]:
        reasons.append("Invalid UNIT")

    if not txn_present.loc[i]:
        reasons.append("Transaction date missing")

    if txn_present.loc[i] and txn_dates.isna().loc[i]:
        reasons.append("Transaction date invalid")

    if pay_present.loc[i] and pay_dates.isna().loc[i]:
        reasons.append("Payment date invalid")

    if (
        pay_dates.notna().loc[i]
        and txn_dates.notna().loc[i]
        and pay_dates.loc[i] < txn_dates.loc[i]
    ):
        reasons.append("Payment before transaction")

    for column in numeric_columns:
        value = pd.to_numeric(
            pd.Series([df.loc[i, column]]),
            errors="coerce"
        ).iloc[0]

        present = (
            pd.notna(df.loc[i, column])
            and str(df.loc[i, column]).strip() != ""
        )

        if present and pd.isna(value):
            reasons.append(f"Invalid {column} value")

    if moisture_present.loc[i] and not (
        moisture_numeric.notna().loc[i]
        or moisture_percentage.loc[i]
        or moisture_text.loc[i]
    ):
        reasons.append("Invalid MOISTURE value")

    if deduction_present.loc[i] and not (
        deduction_numeric.notna().loc[i]
        or deduction_percentage.loc[i]
    ):
        reasons.append("Invalid DEDUCTION_KG value")

    if qty.notna().loc[i] and qty.loc[i] <= 0:
        reasons.append("Non-positive quantity")

    if rate.notna().loc[i] and rate.loc[i] <= 0:
        reasons.append("Non-positive rate")

    if amount.notna().loc[i] and amount.loc[i] < 0:
        reasons.append("Negative amount")

    if (
        deduction_numeric.notna().loc[i]
        and deduction_numeric.loc[i] < 0
    ):
        reasons.append("Negative deduction")

    if (
        moisture_numeric.notna().loc[i]
        and moisture_numeric.loc[i] < 0
    ):
        reasons.append("Negative moisture")

    if (
        moisture_numeric.notna().loc[i]
        and moisture_numeric.loc[i] > 100
    ):
        reasons.append("Moisture above 100")

    if duplicate_txn.loc[i]:
        reasons.append("Duplicate transaction ID - manual review")

    if duplicate_full.loc[i]:
        reasons.append("Duplicate full row - manual review")

    if test_record.loc[i]:
        reasons.append("Test/Demo record - manual review")

    row_reasons.append("; ".join(reasons))


# Create row-level report
row_report = pd.DataFrame({
    "SOURCE_ROW": range(2, len(df) + 2),
    "TXN_NO": df["TXN_NO"],
    "SOURCE_FILE": df["SOURCE_FILE"],
    "SOURCE_MONTH": df["SOURCE_MONTH"],
    "ROW_STATUS": [
        "INVALID" if row_invalid.loc[i] else "VALID"
        for i in df.index
    ],
    "DUPLICATE_TXN": duplicate_txn,
    "DUPLICATE_FULL_ROW": duplicate_full,
    "TEST_RECORD": test_record,
    "AMOUNT_MISMATCH": amount_mismatch,
    "REVIEW_REASON": row_reasons
})

row_report_file = REPORT_DIR / "row_validation_status.csv"

row_report.to_csv(row_report_file, index=False)

print(f"\nRow-level report saved: {row_report_file}")

# ---------------------------------------
# 9. REPORT GENERATION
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
