import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data/staging/purchases_staging.csv"
OUTPUT_DIR = ROOT / "reports/transaction_investigation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    df = pd.read_csv(INPUT_FILE)

    columns = [
        "TXN_NO",
        "TXN_DATE",
        "TYPE",
        "PARTY_NAME",
        "VARIETY",
        "GRADE",
        "QTY",
        "UNIT",
        "RATE",
        "AMOUNT",
        "MARKET"
    ]

    for txn_type in sorted(df["TYPE"].dropna().unique()):

        subset = df[df["TYPE"] == txn_type][columns].copy()

        print("\n" + "=" * 70)
        print(f"TRANSACTION TYPE: {txn_type}")
        print("=" * 70)

        print("Records:", len(subset))

        print("\nSample records:")
        print(subset.head(10).to_string(index=False))

        filename = (
            str(txn_type)
            .lower()
            .replace(" ", "_")
            + ".csv"
        )

        subset.to_csv(
            OUTPUT_DIR / filename,
            index=False
        )

    print("\nTransaction type investigation completed.")


if __name__ == "__main__":
    main()