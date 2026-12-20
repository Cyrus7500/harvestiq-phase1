import pandas as pd

# Load analytical datasets
p = pd.read_csv("data/analytical/procurement_adjustments.csv")
m = pd.read_csv("data/analytical/market_benchmarks.csv")

# Standardize dates
p["TXN_DATE"] = pd.to_datetime(p["TXN_DATE"])
m["ARRIVAL_DATE"] = pd.to_datetime(m["ARRIVAL_DATE"])

# Filter Gondal records
g = p[p["MARKET"] == "Gondal yard"]
b = m[m["MARKET"] == "Gondal APMC"]

# Identify available months
months = sorted(
    set(g["TXN_DATE"].dt.to_period("M"))
    | set(b["ARRIVAL_DATE"].dt.to_period("M"))
)

rows = []

# Compare procurement and benchmark dates month-wise
for month in months:

    pd_dates = set(
        g.loc[
            g["TXN_DATE"].dt.to_period("M") == month,
            "TXN_DATE"
        ].dt.normalize()
    )

    bm_dates = set(
        b.loc[
            b["ARRIVAL_DATE"].dt.to_period("M") == month,
            "ARRIVAL_DATE"
        ].dt.normalize()
    )

    rows.append({
        "MONTH": str(month),
        "PROCUREMENT_DATES": len(pd_dates),
        "BENCHMARK_DATES": len(bm_dates),
        "MATCHED_DATES": len(pd_dates & bm_dates),
        "UNMATCHED_DATES": len(pd_dates - bm_dates)
    })

# Generate report
result = pd.DataFrame(rows)

print("\n========== GONDAL DATE COVERAGE ==========\n")

print(result.to_string(index=False))

print("\n========== TOTALS ==========\n")

print(result.select_dtypes(include="number").sum().to_string())