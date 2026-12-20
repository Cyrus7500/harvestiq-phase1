import pandas as pd
from pathlib import Path

files = [
    "data/raw/raw_client_purchases.csv",
    "data/staging/purchases_staging.csv",
    "data/analytical/procurement_base.csv",
    "data/analytical/procurement_adjustments.csv",
    "data/analytical/rajkot_market_benchmarks.csv",
    "data/analytical/market_benchmarks.csv",
]

for file in files:
    path = Path(file)

    print("\n" + "=" * 80)
    print(f"FILE: {file}")
    print("=" * 80)

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\nCOLUMN INFORMATION:")
    for col in df.columns:
        print(f"\nColumn: {col}")
        print(f"Data type: {df[col].dtype}")
        print(f"Missing values: {df[col].isna().sum()}")
        print(f"Sample values: {df[col].dropna().head(3).tolist()}")