# HarvestIQ – Public Market Data Source Note

## 1. Source

- **Primary source:** Agmarknet 2.0 portal – Daily Price and Arrival Report.
- **Source URL:** https://agmarknet.gov.in/daily-price-and-arrival-report
- **Alternative sources:** data.gov.in and CEDA are not used for these two files, according to the source confirmation received from Ashirbad.
- **Commodity:** Cotton / Kapas.
- **State:** Gujarat.
- **Data fields:** daily arrivals and minimum, maximum and modal prices (INR per quintal).

## 2. Download dates and source files

| Market | Local file | Download date recorded | Notes |
|---|---|---|---|
| Gondal APMC | `Gondal_APMC_Cotton_Data.csv` | 30 December 2026 (per Ashirbad) | Ashirbad described the fresh Gondal file as `gondal_apmc_historical_data.csv`; the local uploaded filename differs. Confirm that these refer to the same file before treating the date-to-file link as final. |
| Rajkot APMC | `rajkot_apmc_historical_data.csv` | Not yet confirmed | Ashirbad did not separately confirm the Rajkot download date. Do not infer it from the embedded export filename. |

Both CSVs contain a `Source File` value referencing `Date_wise_Prices_for_Specified_Commodity_17-12-2026_02-43-58_PM.csv`. This is retained as source metadata and is **not** treated as proof of the download date.

## 3. Markets, varieties and project period

- **Project period checked:** 1 December 2025 to 30 November 2026 (inclusive).
- **Gondal APMC:** variety `H.B (Unginned)`; Ashirbad confirmed this is the intended H.B (Unginned) / FAQ variety for Gondal.
- **Rajkot APMC:** variety `Narma BT Cotton`; Ashirbad confirmed this is the intended variety for Rajkot.
- **Client benchmark mapping:** Gondal Yard purchases map to Gondal APMC; Gate Purchases map to Rajkot APMC, as specified in the project design.

## 4. Coverage and missing dates

Coverage was assessed by comparing every calendar date in the inclusive project period against the dates present in each market CSV. Every absent date is listed in `missing_market_days.csv` with its weekday and an unconfirmed gap classification.

| Market | Total rows in file | Rows in project period | Dates present in period | All absent calendar dates | Sunday absences | Non-Sunday absences |
|---|---:|---:|---:|---:|---:|---:|
| Gondal APMC | 164 | 157 | 157 | 208 | 52 | 156 |
| Rajkot APMC | 300 | 285 | 285 | 80 | 52 | 28 |

**Interpretation:** Ashirbad confirmed that no official APMC working-day or holiday calendar is available to the team. Therefore, absent Sundays are labelled as likely market-closure dates but remain unconfirmed; absent Monday–Saturday dates are potential non-reporting days or holidays and also remain unconfirmed. These must not be described as confirmed market holidays or confirmed trading days until the client/market verifies them.

### Monthly missing-date counts

Counts below show `all absent dates (Sunday absences / non-Sunday absences)`. The full date-by-date list is in `missing_market_days.csv`.

| Month | Gondal APMC | Rajkot APMC |
|---|---:|---:|
| 2025-12 | 10 (4 / 6) | 4 (4 / 0) |
| 2026-01 | 15 (4 / 11) | 6 (4 / 2) |
| 2026-02 | 19 (4 / 15) | 4 (4 / 0) |
| 2026-03 | 23 (5 / 18) | 11 (5 / 6) |
| 2026-04 | 16 (4 / 12) | 5 (4 / 1) |
| 2026-05 | 19 (5 / 14) | 5 (5 / 0) |
| 2026-06 | 13 (4 / 9) | 5 (4 / 1) |
| 2026-07 | 14 (4 / 10) | 5 (4 / 1) |
| 2026-08 | 21 (5 / 16) | 9 (5 / 4) |
| 2026-09 | 14 (4 / 10) | 10 (4 / 6) |
| 2026-10 | 17 (4 / 13) | 5 (4 / 1) |
| 2026-11 | 27 (5 / 22) | 11 (5 / 6) |

## 5. Basic data checks

Within the project period, the supplied files were checked for duplicate market dates, missing price/arrival fields, non-positive prices, and price ordering (`minimum <= modal <= maximum`). Results:

| Market | Duplicate date rows | Rows with price-rule violation | Missing price cells | Missing arrival values |
|---|---:|---:|---:|---:|
| Gondal APMC | 0 | 0 | 0 | 0 |
| Rajkot APMC | 0 | 0 | 0 | 0 |

No public market data was edited by hand. The original CSVs are retained locally as downloaded; the date coverage and quality checks were performed by reading the files and producing a separate missing-date report. Rows outside the project period were excluded from the 12-month coverage calculation only; the source files themselves were not changed.

## 6. Original file SHA-256 checksums

| Local file | SHA-256 |
|---|---|
| `Gondal_APMC_Cotton_Data.csv` | `8951b946c349bf30a5834c66e6987f8ffb2c39c62c4e17ee946f19ab06d1b3b8` |
| `rajkot_apmc_historical_data.csv` | `0e6b9190da64d783e59dae6ea0757bffd7413750ee96cf95c50fc1f78cb4aecf` |

## 7. Limitations and items to confirm

1. The official APMC working-day/holiday calendar was not available. Missing dates are unconfirmed gaps, not proven market holidays.
2. Ashirbad confirmed the Gondal download date as 30 December 2026 for a file called `gondal_apmc_historical_data.csv`; confirm that it is the same file as the local `Gondal_APMC_Cotton_Data.csv` before final sign-off.
3. The Rajkot file download date remains to be confirmed.
4. The project-period coverage ends on 30 November 2026. The Gondal file has 7 rows and the Rajkot file has 15 rows outside that period; these were not included in the gap calculation and were not deleted from the source files.
5. This note records the supplied source details and file observations; the missing-day classifications require client confirmation.

## 8. Related files

- `data/raw/public_market/Gondal_APMC_Cotton_Data.csv` (local only; ignored by Git).
- `data/raw/public_market/rajkot_apmc_historical_data.csv` (local only; ignored by Git).
- `reports/missing_market_days.csv` (date-by-date gap list; review for accidental sensitive data before committing).
