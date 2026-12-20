import pandas as pd

# Load datasets
p = pd.read_csv("data/analytical/procurement_adjustments.csv")
m = pd.read_csv("data/analytical/market_benchmarks.csv")

# Convert dates
p["TXN_DATE"] = pd.to_datetime(p["TXN_DATE"])
m["ARRIVAL_DATE"] = pd.to_datetime(m["ARRIVAL_DATE"])

# Filter Gondal records
g = p[p["MARKET"] == "Gondal yard"].copy()
b = m[m["MARKET"] == "Gondal APMC"].copy()

# Get unique dates
procurement_dates = sorted(g["TXN_DATE"].dt.normalize().unique())
benchmark_dates = sorted(b["ARRIVAL_DATE"].dt.normalize().unique())

# Convert to DataFrames
proc = pd.DataFrame({"PROCUREMENT_DATE": procurement_dates})
bench = pd.DataFrame({"BENCHMARK_DATE": benchmark_dates})

# Find nearest benchmark date
result = pd.merge_asof(
    proc.sort_values("PROCUREMENT_DATE"),
    bench.sort_values("BENCHMARK_DATE"),
    left_on="PROCUREMENT_DATE",
    right_on="BENCHMARK_DATE",
    direction="nearest"
)

# Calculate absolute date difference
result["DATE_GAP_DAYS"] = (
    result["PROCUREMENT_DATE"] - result["BENCHMARK_DATE"]
).abs().dt.days

print("\n========== NEAREST DATE COVERAGE ==========\n")

for days in [0, 1, 2, 3, 7]:
    matched = (result["DATE_GAP_DAYS"] <= days).sum()
    percentage = matched / len(result) * 100

    print(
        f"Within {days} day(s): "
        f"{matched}/{len(result)} "
        f"({percentage:.2f}%)"
    )

print("\n========== UNMATCHED DATE DETAILS ==========\n")

print(
    result[result["DATE_GAP_DAYS"] > 0]
    .sort_values("DATE_GAP_DAYS")
    .head(20)
    .to_string(index=False)
)
