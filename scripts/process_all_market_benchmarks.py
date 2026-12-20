import pandas as pd
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent

START_DATE = "2025-12-01"
END_DATE = "2026-11-30"

# --------------------------------------------------
# 1. LOAD RAJKOT DATA
# --------------------------------------------------

rajkot = pd.read_csv(
    ROOT / "data/analytical/rajkot_market_benchmarks.csv"
)

rajkot = rajkot.rename(columns={
    "Market": "MARKET",
    "Arrival_Date": "ARRIVAL_DATE",
    "Arrivals_Metric_Tonnes": "ARRIVALS_METRIC_TONNES",
    "Variety": "VARIETY",
    "Min_Price": "MIN_PRICE",
    "Max_Price": "MAX_PRICE",
    "Modal_Price": "MODAL_PRICE",
    "Source_File": "SOURCE_FILE"
})

rajkot["MARKET"] = "Rajkot APMC"

rajkot = rajkot[[
    "MARKET",
    "ARRIVAL_DATE",
    "ARRIVALS_METRIC_TONNES",
    "VARIETY",
    "MIN_PRICE",
    "MAX_PRICE",
    "MODAL_PRICE",
    "SOURCE_FILE"
]].copy()

# --------------------------------------------------
# 2. LOAD GONDAL DATA
# --------------------------------------------------

gondal = pd.read_csv(
    ROOT / "data/raw/Gondal_APMC_Cotton_Data.csv"
)

print("Gondal source columns:")
print(gondal.columns.tolist())

# Rename according to the actual Gondal CSV headers.
gondal.columns = gondal.columns.str.strip()

gondal = gondal.rename(columns={
    "Market Name": "MARKET",
    "Arrival Date": "ARRIVAL_DATE",
    "Arrivals (Metric Tonnes)": "ARRIVALS_METRIC_TONNES",
    "Variety": "VARIETY",
    "Minimum Price (Rs./Quintal)": "MIN_PRICE",
    "Maximum Price (Rs./Quintal)": "MAX_PRICE",
    "Modal Price (Rs./Quintal)": "MODAL_PRICE",
    "Source File": "SOURCE_FILE"
})

# --------------------------------------------------
# 3. STANDARDIZE GONDAL
# --------------------------------------------------

gondal = gondal[[
    "MARKET",
    "ARRIVAL_DATE",
    "ARRIVALS_METRIC_TONNES",
    "VARIETY",
    "MIN_PRICE",
    "MAX_PRICE",
    "MODAL_PRICE",
    "SOURCE_FILE"
]].copy()

gondal["MARKET"] = "Gondal APMC"

# --------------------------------------------------
# 4. COMBINE DATASETS
# --------------------------------------------------

market = pd.concat(
    [rajkot, gondal],
    ignore_index=True
)

market["ARRIVAL_DATE"] = pd.to_datetime(
    market["ARRIVAL_DATE"],
    errors="coerce"
)

numeric_columns = [
    "ARRIVALS_METRIC_TONNES",
    "MIN_PRICE",
    "MAX_PRICE",
    "MODAL_PRICE"
]

for col in numeric_columns:
    market[col] = pd.to_numeric(
        market[col],
        errors="coerce"
    )

# --------------------------------------------------
# 5. FILTER PROJECT PERIOD
# --------------------------------------------------

market = market[
    market["ARRIVAL_DATE"].between(
        START_DATE,
        END_DATE
    )
].copy()

# --------------------------------------------------
# 6. VALIDATION
# --------------------------------------------------

market["PRICE_UNIT"] = "INR per Quintal"

market["FLAG_INVALID_PRICE"] = (
    (market["MIN_PRICE"] <= 0) |
    (market["MAX_PRICE"] <= 0) |
    (market["MODAL_PRICE"] <= 0) |
    (market["MIN_PRICE"] > market["MAX_PRICE"]) |
    (market["MODAL_PRICE"] < market["MIN_PRICE"]) |
    (market["MODAL_PRICE"] > market["MAX_PRICE"])
)

duplicate_count = int(
    market.duplicated(
        subset=["MARKET", "ARRIVAL_DATE", "VARIETY"],
        keep=False
    ).sum()
)

# --------------------------------------------------
# 7. SORT AND SAVE
# --------------------------------------------------

market = market.sort_values(
    ["MARKET", "ARRIVAL_DATE"]
).reset_index(drop=True)

output_path = (
    ROOT / "data/analytical/market_benchmarks.csv"
)

market.to_csv(output_path, index=False)

summary = {
    "total_records": len(market),
    "market_distribution": market["MARKET"].value_counts().to_dict(),
    "variety_distribution": market["VARIETY"].value_counts().to_dict(),
    "date_range": {
        "start": str(market["ARRIVAL_DATE"].min().date()),
        "end": str(market["ARRIVAL_DATE"].max().date())
    },
    "duplicate_records": duplicate_count,
    "invalid_price_records": int(
        market["FLAG_INVALID_PRICE"].sum()
    ),
    "missing_price_records": int(
        market[numeric_columns].isna().any(axis=1).sum()
    )
}

with open(
    ROOT / "data/analytical/market_benchmarks_summary.json",
    "w"
) as file:
    json.dump(summary, file, indent=4, default=str)

print("\n========== CONSOLIDATED MARKET BENCHMARK ==========")

for key, value in summary.items():
    print(f"{key}: {value}")

print("\nSaved:", output_path)
print("Processing completed.")