import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

procurement = pd.read_csv(
    ROOT / "data/analytical/procurement_adjustments.csv"
)

market = pd.read_csv(
    ROOT / "data/analytical/market_benchmarks.csv"
)

procurement["TXN_DATE"] = pd.to_datetime(
    procurement["TXN_DATE"]
)

market["ARRIVAL_DATE"] = pd.to_datetime(
    market["ARRIVAL_DATE"]
)

# Map procurement markets to benchmark markets
market_mapping = {
    "Factory gate": "Rajkot APMC",
    "Gondal yard": "Gondal APMC"
}

procurement["BENCHMARK_MARKET"] = (
    procurement["MARKET"].map(market_mapping)
)

# Create market-date combinations
available = set(
    zip(market["MARKET"], market["ARRIVAL_DATE"])
)

procurement["BENCHMARK_AVAILABLE"] = procurement.apply(
    lambda row: (
        (row["BENCHMARK_MARKET"], row["TXN_DATE"])
        in available
        if pd.notna(row["BENCHMARK_MARKET"])
        else False
    ),
    axis=1
)

# Coverage summary
report = (
    procurement.groupby(
        "BENCHMARK_MARKET",
        dropna=False
    )
    .agg(
        TOTAL_TRANSACTIONS=("TXN_NO", "count"),
        MATCHED_TRANSACTIONS=("BENCHMARK_AVAILABLE", "sum")
    )
    .reset_index()
)

report["UNMATCHED_TRANSACTIONS"] = (
    report["TOTAL_TRANSACTIONS"] -
    report["MATCHED_TRANSACTIONS"]
)

report["MATCH_PERCENTAGE"] = (
    report["MATCHED_TRANSACTIONS"] /
    report["TOTAL_TRANSACTIONS"] * 100
).round(2)

report.to_csv(
    ROOT / "reports/combined_benchmark_coverage.csv",
    index=False
)

print("\n========== COMBINED BENCHMARK COVERAGE ==========")
print(report.to_string(index=False))

print("\nReport saved successfully.")