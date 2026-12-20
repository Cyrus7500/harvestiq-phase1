import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "staging" / "purchases_staging.csv"
OUTPUT_DIR = ROOT / "reports" / "procurement_profile"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    print("Loading staging dataset...")

    df = pd.read_csv(INPUT_FILE)

    print(f"\nTotal records: {len(df)}")

    # Fields to profile
    dimensions = [
        "UNIT",
        "TYPE",
        "VARIETY",
        "GRADE",
        "MARKET"
    ]

    for column in dimensions:

        print(f"\n{'=' * 55}")
        print(f"PROFILE: {column}")
        print("=" * 55)

        profile = (
            df.groupby(column, dropna=False)
            .agg(
                record_count=("TXN_NO", "size"),
                unique_transactions=("TXN_NO", "nunique")
            )
            .reset_index()
            .sort_values("record_count", ascending=False)
        )

        profile["percentage"] = (
            profile["record_count"] / len(df) * 100
        ).round(2)

        print(profile.to_string(index=False))

        output_file = OUTPUT_DIR / f"{column.lower()}_profile.csv"

        profile.to_csv(output_file, index=False)

    # Understand the relationship between UNIT and TYPE
    print(f"\n{'=' * 55}")
    print("UNIT VS TYPE DISTRIBUTION")
    print("=" * 55)

    unit_type = pd.crosstab(
        df["UNIT"],
        df["TYPE"],
        dropna=False
    )

    print(unit_type.to_string())

    unit_type.to_csv(OUTPUT_DIR / "unit_vs_type.csv")

    print("\nPROCUREMENT PROFILING COMPLETED")
    print(f"Reports saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()