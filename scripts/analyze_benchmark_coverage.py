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

market["Arrival_Date"] = pd.to_datetime(
    market["Arrival_Date"]
)

# Factory gate transactions
factory = procurement[
    procurement["MARKET"] == "Factory gate"
].copy()

market_dates = set(market["Arrival_Date"])

factory["BENCHMARK_AVAILABLE"] = (
    factory["TXN_DATE"].isin(market_dates)
)

factory["DAY"] = factory["TXN_DATE"].dt.day_name()

# Overall summary
total = len(factory)
matched = int(factory["BENCHMARK_AVAILABLE"].sum())
unmatched = total - matched

summary = {
    "factory_gate_transactions": total,
    "exact_date_matches": matched,
    "unmatched_transactions": unmatched,
    "match_percentage": round(matched / total * 100, 2),
    "unmatched_percentage": round(unmatched / total * 100, 2)
}

print("\n========== BENCHMARK COVERAGE ==========")

for key, value in summary.items():
    print(f"{key}: {value}")

# Weekday-wise analysis
weekday_report = (
    factory[~factory["BENCHMARK_AVAILABLE"]]
    .groupby("DAY")
    .agg(
        UNMATCHED_TRANSACTIONS=("TXN_DATE", "count"),
        UNIQUE_DATES=("TXN_DATE", "nunique")
    )
    .reset_index()
)

weekday_report.to_csv(
    ROOT / "reports/benchmark_weekday_analysis.csv",
    index=False
)

# Save summary
import json

with open(
    ROOT / "reports/benchmark_coverage_summary.json",
    "w"
) as file:
    json.dump(summary, file, indent=4)

print("\nReports generated successfully.")