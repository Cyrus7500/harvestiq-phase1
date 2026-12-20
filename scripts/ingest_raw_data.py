from pathlib import Path
import pandas as pd
import logging

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_DIR = Path(
    r"D:\LogicVeda\SCGP_kapas_purchases_Dec25_Nov26"
)

RAW_DIR = PROJECT_ROOT / "data" / "raw"

EXPECTED_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE",
    "PARTY_NAME", "MOBILE", "VILLAGE", "VARIETY",
    "GRADE", "QTY", "UNIT", "RATE", "AMOUNT",
    "MARKET", "PAY_DATE", "REMARKS", "MOISTURE",
    "DEDUCTION_KG"
]

# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# --------------------------------------------------
# INGESTION
# --------------------------------------------------

def ingest_data():

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(SOURCE_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError("No CSV files found.")

    all_data = []

    for file in csv_files:

        logging.info(f"Reading: {file.name}")

        df = pd.read_csv(file)

        # Schema validation
        if list(df.columns) != EXPECTED_COLUMNS:
            raise ValueError(
                f"Schema mismatch detected in {file.name}"
            )

        # Source metadata
        df["SOURCE_FILE"] = file.name

        df["SOURCE_MONTH"] = file.stem.replace(
            "SCGP_kapas_", ""
        )

        all_data.append(df)

        logging.info(
            f"Loaded {len(df)} records from {file.name}"
        )

    # Combine monthly datasets
    combined_df = pd.concat(
        all_data,
        ignore_index=True
    )

    # Export raw consolidated data
    output_file = RAW_DIR / "raw_client_purchases.csv"

    combined_df.to_csv(
        output_file,
        index=False
    )

    # Ingestion summary
    summary = pd.DataFrame([
        {
            "total_source_files": len(csv_files),
            "total_records": len(combined_df),
            "total_columns": len(combined_df.columns),
            "output_file": str(output_file)
        }
    ])

    summary_file = RAW_DIR / "ingestion_summary.csv"

    summary.to_csv(
        summary_file,
        index=False
    )

    logging.info("=" * 50)
    logging.info("INGESTION COMPLETED")
    logging.info(f"Total files: {len(csv_files)}")
    logging.info(f"Total records: {len(combined_df)}")
    logging.info(f"Output: {output_file}")
    logging.info("=" * 50)


if __name__ == "__main__":
    ingest_data()
