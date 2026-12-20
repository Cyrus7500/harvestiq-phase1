from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

FILE = PROJECT_ROOT / "data/raw/raw_client_purchases.csv"

df = pd.read_csv(FILE)

print("\n========== 1. DUPLICATE TRANSACTION NUMBERS ==========")

duplicates = df[
    df["TXN_NO"].duplicated(keep=False)
]

print(f"Total duplicate records: {len(duplicates)}")

print(
    duplicates[
        ["TXN_NO", "TXN_DATE", "PARTY_NAME",
         "QTY", "RATE", "AMOUNT", "SOURCE_FILE"]
    ].head(20).to_string(index=False)
)


print("\n========== 2. PAYMENT DATE FORMATS ==========")

invalid_dates = pd.to_datetime(
    df["PAY_DATE"],
    errors="coerce"
)

invalid_payment = df[
    invalid_dates.isna() & df["PAY_DATE"].notna()
]

print("Unparseable payment dates:", len(invalid_payment))

print("\nSample values:")

print(
    invalid_payment["PAY_DATE"]
    .value_counts()
    .head(20)
)


print("\n========== 3. MOISTURE VALUES ==========")

moisture = pd.to_numeric(
    df["MOISTURE"],
    errors="coerce"
)

invalid_moisture = df[
    moisture.isna() & df["MOISTURE"].notna()
]

print("Unparseable moisture values:", len(invalid_moisture))

print(
    invalid_moisture["MOISTURE"]
    .value_counts()
    .head(20)
)


print("\n========== 4. DEDUCTION VALUES ==========")

deduction = pd.to_numeric(
    df["DEDUCTION_KG"],
    errors="coerce"
)

invalid_deduction = df[
    deduction.isna() & df["DEDUCTION_KG"].notna()
]

print("Unparseable deduction values:", len(invalid_deduction))

print(
    invalid_deduction["DEDUCTION_KG"]
    .value_counts()
    .head(20)
)


print("\n========== 5. QUANTITY UNITS ==========")

print(df["UNIT"].value_counts(dropna=False))


print("\n========== 6. AMOUNT MISMATCH INVESTIGATION ==========")

for col in ["QTY", "RATE", "AMOUNT"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["CALCULATED_AMOUNT"] = df["QTY"] * df["RATE"]

df["AMOUNT_DIFFERENCE"] = (
    df["AMOUNT"] - df["CALCULATED_AMOUNT"]
)

mismatch = df[
    df["AMOUNT_DIFFERENCE"].abs() > 1
]

print("Mismatch records:", len(mismatch))

print(
    mismatch[
        ["TXN_NO", "QTY", "UNIT", "RATE",
         "AMOUNT", "CALCULATED_AMOUNT",
         "AMOUNT_DIFFERENCE", "DEDUCTION_KG"]
    ].head(20).to_string(index=False)
)


print("\n========== INVESTIGATION COMPLETED ==========")