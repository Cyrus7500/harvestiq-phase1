import re
from pathlib import Path
import pandas as pd

UNIT_TO_QUINTAL = {
    "quintal": 1.0,
    "qtl": 1.0,
    "kg": 0.01,
    "man": 0.2,
    "maund": 0.2,
}

PII_COLUMNS = {"party_name", "mobile", "phone", "address", "farmer_name"}
PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?\d[\d\s-]{8,}\d)(?!\d)")


def standardize_quantity_to_quintal(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    unit_clean = out["UNIT"].astype(str).str.strip().str.lower()
    multiplier = unit_clean.map(UNIT_TO_QUINTAL)
    if multiplier.isna().any():
        bad_units = sorted(unit_clean[multiplier.isna()].unique().tolist())
        raise ValueError(f"Unsupported units found: {bad_units}")

    qty_num = pd.to_numeric(out["QTY"], errors="coerce")
    out["quantity_quintal"] = qty_num * multiplier
    out["quantity_unit"] = "quintal"
    return out


def anonymize_farmers(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    source_key = out["PARTY_CODE"] if "PARTY_CODE" in out.columns else out["PARTY_NAME"]
    keys = source_key.fillna("UNKNOWN").astype(str).str.strip()
    unique_keys = sorted(keys.unique().tolist())
    code_map = {k: f"F{idx:03d}" for idx, k in enumerate(unique_keys, start=1)}

    out["farmer_code"] = keys.map(code_map)
    drop_cols = [c for c in out.columns if c.strip().lower() in PII_COLUMNS]
    return out.drop(columns=drop_cols, errors="ignore")


def sanitize_log_message(message: str) -> str:
    return PHONE_PATTERN.sub("[REDACTED]", message)


def run_task4(input_csv: str, output_parquet: str) -> None:
    df = pd.read_csv(input_csv)
    df = standardize_quantity_to_quintal(df)
    df = anonymize_farmers(df)
    Path(output_parquet).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_parquet, index=False)
    print(sanitize_log_message(f"Saved {len(df)} rows in quintal with farmer_code."))
