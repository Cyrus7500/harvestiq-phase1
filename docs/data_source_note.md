# HarvestIQ – Public Market Data Source Note

## 1. Source and extraction method

- **Confirmed source:** Agmarknet 2.0 – Daily Price and Arrival Report.
- **Source URL:** https://agmarknet.gov.in/daily-price-and-arrival-report
- **Commodity:** Cotton (Kapas).
- **State:** Gujarat.
- **Project period:** 1 December 2025 to 30 November 2026 (inclusive).
- **Fields required:** Daily minimum, maximum and modal prices, and daily arrivals.
- **Public data handling:** The source CSVs were read for inspection and date-coverage checks. No public market values were edited by hand.

## 2. Source files, download dates and checksums

| Market / purpose | File name | Size | Download date | Project-period rows |
|---|---|---:|---|---:|
| Gondal APMC – fresh Agmarknet 2.0 export used for this note | `gondal_apmc_historical_data.csv` | 22,528 bytes | 30 December 2026 (confirmed by Ashirbad) | 157 |
| Rajkot APMC – Agmarknet export | `rajkot_apmc_historical_data.csv` | 52,297 bytes | Unconfirmed; not recorded in Ashirbad's notes | 285 |

### Gondal file lineage

The earlier file `Gondal_APMC_Cotton_Data.csv` (22,187 bytes) is **not the same file** as the fresh Agmarknet export above. It is retained separately as an earlier copy and is not used for the final Gondal coverage calculation.

The earlier file contains 164 rows in total, of which 157 fall within the project period and 7 fall outside it. The fresh file contains 157 rows, all within the project period. Across the 157 overlapping dates, minimum, maximum and modal prices match between the two files, while arrival quantities differ on 27 dates. Therefore, the fresh Agmarknet export is used as the current Gondal source for this note; the two files must not be treated as interchangeable.

### CSV header handling

The fresh Gondal export has a one-line report title before the actual column header:

`Daily Price Arrival Report-01-12-2025 to 30-11-2026 for Gujarat`

Load the fresh Gondal CSV with `skiprows=1` so pandas reads the correct header row. The file has 157 data rows and 14 columns after skipping the title line.

## 3. Markets, varieties and benchmark mapping

- **Gondal APMC:** Cotton; variety `H.B (Unginned)`; grade `FAQ`.
- **Rajkot APMC:** Cotton; variety `Narma BT Cotton`.
- **Client benchmark mapping:** Gondal Yard purchases map to Gondal APMC; Gate Purchases map to Rajkot APMC, as specified in the project design.

The market and variety selections above were confirmed by Ashirbad. The two markets use different varieties; comparisons must respect the approved market/variety mapping and should not silently mix varieties.

## 4. Date coverage and missing dates

Coverage was calculated by comparing every calendar date from 1 December 2025 through 30 November 2026 against dates present in each market file. The date-by-date list is in `reports/missing_market_days.csv`.

| Market | Total file rows | Rows in project period | Dates present | Absent calendar dates | Absent Sundays | Absent non-Sundays |
|---|---:|---:|---:|---:|---:|---:|
| Gondal APMC (fresh file) | 157 | 157 | 157 | 208 | 52 | 156 |
| Rajkot APMC | 300 | 285 | 285 | 80 | 52 | 28 |

### Monthly absent-date counts

Counts show `all absent calendar dates (Sundays / non-Sundays)`. These are gaps in the downloaded files, not confirmed market holidays.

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

### Interpretation of absent dates

Ashirbad confirmed that no official APMC working-day or holiday calendar is available to the team. Accordingly:

- Absent Sundays are marked as Sundays / potential regular market closures, but are **not confirmed** closures.
- Absent Monday–Saturday dates are marked as potential non-reporting days or market holidays, but are **not confirmed** market-working days.
- All 288 absent calendar dates remain unconfirmed pending client or market-calendar verification.
- Do not fill missing observations with zero, previous-day prices, or values from another market.

## 5. Basic file-quality checks

Checks were performed on the rows within the project period.

| Check | Gondal fresh file | Rajkot file |
|---|---:|---:|
| Rows in period | 157 | 285 |
| Duplicate date rows | 0 | 0 |
| Missing / unparseable minimum price | 0 | 0 |
| Missing / unparseable maximum price | 0 | 0 |
| Missing / unparseable modal price | 0 | 0 |
| Missing / unparseable arrivals | 0 | 0 |
| Non-positive price values | 0 | 0 |
| Price-order violations (`minimum <= modal <= maximum`) | 0 | 0 |

The Gondal export explicitly reports `Rs./Quintal` for prices and `Metric Tonnes` for arrivals. The Rajkot CSV provided to the team has no separate price-unit or arrivals-unit columns; verify those units from its source export/metadata before using it in any comparison.

## 6. SHA-256 checksums of original files

Hashes below were calculated from the exact local file bytes. The fresh Gondal hash applies to the 22,528-byte Agmarknet export with the report-title line intact; do not remove that line or resave the source file.

| File | SHA-256 |
|---|---|
| `gondal_apmc_historical_data.csv` (fresh, used) | `214C8AF3AA1C29D7F3EBD3D44615A6EF544D26E7F0F5C345F57F904AEFA87C5D` |
| `rajkot_apmc_historical_data.csv` (download date unconfirmed) | `0E6B9190DA64D783E59DAE6EA0757BFFD7413750EE96CF95C50FC1F78CB4AECF` |
| `Gondal_APMC_Cotton_Data.csv` (earlier copy, retained separately) | `8951B946C349BF30A5834C66E6987F8FFB2C39C62C4E17EE946F19AB06D1B3B8` |

## 7. Limitations and pending confirmations

1. The official APMC working-day/holiday calendar was not available. All absent dates remain unconfirmed gaps; they are not proven market holidays or scheduled trading days.
2. Rajkot's exact download date is unconfirmed and must remain labelled as such unless Ashirbad supplies it.
3. The Rajkot source CSV has no explicit unit columns. Confirm price and arrivals units from its Agmarknet export metadata before price/arrival comparisons.
4. Gondal and Rajkot use different varieties (`H.B (Unginned)` / FAQ and `Narma BT Cotton`). Do not combine or compare variety records without following the approved benchmark mapping and client rules.
5. Rows outside the project period are excluded from the 12-month date-coverage calculation only; the original source files are not changed.
6. Missing dates require client/market calendar confirmation before being classified as holidays or confirmed market-working days.

## 8. Repository handling

- Keep original market CSVs in `data/raw/public_market/` locally and excluded through `.gitignore`.
- Commit only this source note and the non-sensitive missing-date report.
- `reports/missing_market_days.csv` contains market names, dates, weekdays, gap classifications, and source filenames; it does not include farmer or client transaction records.
