import pandas as pd

# Load datasets
p = pd.read_csv(
    "data/analytical/procurement_adjustments.csv"
)

m = pd.read_csv(
    "data/analytical/market_benchmarks.csv"
)

# Convert dates
p["TXN_DATE"] = pd.to_datetime(p["TXN_DATE"])
m["ARRIVAL_DATE"] = pd.to_datetime(m["ARRIVAL_DATE"])

# Filter Gondal
g = p[p["MARKET"] == "Gondal yard"].copy()
b = m[m["MARKET"] == "Gondal APMC"].copy()

# Unique dates
proc = pd.DataFrame({
    "PROCUREMENT_DATE":
    sorted(g["TXN_DATE"].dt.normalize().unique())
})

bench = pd.DataFrame({
    "BENCHMARK_DATE":
    sorted(m.loc[
        m["MARKET"] == "Gondal APMC",
        "ARRIVAL_DATE"
    ].dt.normalize().unique())
})

# Previous available benchmark only
result = pd.merge_asof(
    proc.sort_values("PROCUREMENT_DATE"),
    bench.sort_values("BENCHMARK_DATE"),
    left_on="PROCUREMENT_DATE",
    right_on="BENCHMARK_DATE",
    direction="backward"
)

# Calculate age of benchmark
result["DATE_GAP_DAYS"] = (
    result["PROCUREMENT_DATE"]
    - result["BENCHMARK_DATE"]
).dt.days

print("\n========== BACKWARD DATE COVERAGE ==========\n")

for days in [0, 1, 2, 3, 7]:

    matched = (
        result["DATE_GAP_DAYS"].between(0, days)
    ).sum()

    percentage = matched / len(result) * 100

    print(
        f"Within {days} day(s): "
        f"{matched}/{len(result)} "
        f"({percentage:.2f}%)"
    )

print("\n========== UNMATCHED PROCUREMENT DATES ==========\n")

print(
    result[
        result["DATE_GAP_DAYS"].isna()
        | (result["DATE_GAP_DAYS"] > 3)
    ].to_string(index=False)
)