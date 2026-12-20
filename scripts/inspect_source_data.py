from pathlib import Path
import pandas as pd

SOURCE_DIR = Path(
    r"D:\LogicVeda\SCGP_kapas_purchases_Dec25_Nov26"
)

csv_files = sorted(SOURCE_DIR.glob("*.csv"))

print("=" * 70)
print("HARVESTIQ - SOURCE DATA INSPECTION")
print("=" * 70)

print(f"\nTotal CSV files: {len(csv_files)}")

reference_columns = None
total_rows = 0

for file in csv_files:
    df = pd.read_csv(file)

    print(f"\nFile: {file.name}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    total_rows += len(df)

    if reference_columns is None:
        reference_columns = list(df.columns)

    elif list(df.columns) != reference_columns:
        print("WARNING: Schema mismatch detected!")

    print("Column names:")
    print(list(df.columns))

    print("\nMissing values:")
    missing = df.isnull().sum()
    print(missing[missing > 0])

print("\n" + "=" * 70)
print("FINAL SUMMARY")
print("=" * 70)

print(f"Total files: {len(csv_files)}")
print(f"Total records: {total_rows}")
print(f"Reference columns: {len(reference_columns)}")

print("\nReference schema:")
for column in reference_columns:
    print("-", column)

print("\nInspection completed.")
