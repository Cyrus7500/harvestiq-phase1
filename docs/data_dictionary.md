# HarvestIQ — Data Dictionary

## 1. Overview

This document describes the structure, data types, business meanings, units, and transformation rules of the datasets generated during HarvestIQ Phase 1.

The data dictionary covers six datasets:

1. Raw client procurement data
2. Staging procurement data
3. Procurement base
4. Procurement adjustments
5. Rajkot market benchmarks
6. Consolidated market benchmarks

Definitions are based on the observed dataset schemas and the corresponding Python processing scripts.

## 2. Dataset Inventory

| Dataset | File | Records | Columns |
|---|---|---:|---:|
| Raw procurement | `data/raw/raw_client_purchases.csv` | 4,235 | 20 |
| Staging procurement | `data/staging/purchases_staging.csv` | 4,235 | 26 |
| Procurement base | `data/analytical/procurement_base.csv` | 3,870 | 35 |
| Procurement adjustments | `data/analytical/procurement_adjustments.csv` | 3,870 | 47 |
| Rajkot benchmarks | `data/analytical/rajkot_market_benchmarks.csv` | 285 | 15 |
| Consolidated benchmarks | `data/analytical/market_benchmarks.csv` | 442 | 10 |

---

# 3. Raw Procurement Dataset

**File:** `data/raw/raw_client_purchases.csv`

**Purpose:** Consolidates monthly client procurement CSV files while preserving original source values and source-file information.

### Column Definitions

| Column | Data Type | Description |
|---|---|---|
| TXN_NO | String | Unique transaction reference recorded in the source data. |
| TXN_DATE | String | Original transaction date. |
| TYPE | String | Transaction type, such as Purchase, PUR, or Kapas Kharidi. |
| PARTY_CODE | String | Farmer, supplier, or party identification code. |
| PARTY_NAME | String | Name of the associated party. |
| MOBILE | Float64 | Mobile number recorded in the source data. |
| VILLAGE | String | Village associated with the transaction. |
| VARIETY | String | Cotton variety recorded for the transaction. |
| GRADE | String | Cotton quality grade recorded in the source data. |
| QTY | Integer | Original transaction quantity. |
| UNIT | String | Original quantity unit, such as Kg, Man, or Qtl. |
| RATE | Float64 | Original transaction rate. |
| AMOUNT | Integer | Original transaction amount. |
| MARKET | String | Market or procurement location recorded in the source data. |
| PAY_DATE | String | Original payment date. |
| REMARKS | String | Additional transaction remarks. |
| MOISTURE | String | Original moisture information, potentially containing numeric or descriptive values. |
| DEDUCTION_KG | String | Original deduction information, potentially containing kilograms or percentages. |
| SOURCE_FILE | String | Name of the original monthly source CSV file. |
| SOURCE_MONTH | String | Source month derived from the monthly filename. |

### Important Notes

- Original source values are retained.
- Empty values may be present.
- Dates are not standardized at the ingestion stage.
- Moisture and deduction fields are retained as strings because their original formats vary.
- `SOURCE_FILE` and `SOURCE_MONTH` provide source traceability.
- Mobile numbers are removed from downstream analytical procurement datasets.

---

# 4. Staging Procurement Dataset

**File:** `data/staging/purchases_staging.csv`

**Purpose:** Standardizes raw procurement data, parses dates, converts numeric fields, and creates initial data-quality flags.

The staging dataset retains all 4,235 input records.

## 4.1 Inherited Procurement Columns

The staging dataset contains all 20 raw procurement columns.

Their definitions are the same as those documented in Section 3.

The following transformations are applied:

| Column | Staging Transformation |
|---|---|
| TXN_DATE | Parsed into a standardized date format: YYYY-MM-DD. |
| PAY_DATE | Parsed into a standardized date format: YYYY-MM-DD. |
| QTY | Converted to numeric. |
| RATE | Converted to numeric. |
| AMOUNT | Converted to numeric. |
| Text columns | Leading and trailing whitespace removed. |
| Empty strings | Converted to missing values. |

## 4.2 Staging Quality Flags

| Column | Data Type | Description |
|---|---|---|
| FLAG_MISSING_PAYMENT_DATE | Boolean | True when payment date is missing. |
| FLAG_PAYMENT_BEFORE_TRANSACTION | Boolean | True when payment date is earlier than transaction date, provided both dates are available. |
| FLAG_DUPLICATE_TXN_NO | Boolean | True for every record whose transaction number appears more than once. |
| FLAG_PLACEHOLDER_PARTY | Boolean | True when party name is TEST, DEMO, or TEST ENTRY, ignoring case and surrounding whitespace. |
| FLAG_NON_POSITIVE_QTY | Boolean | True when quantity is available and is less than or equal to zero. |
| FLAG_NON_POSITIVE_RATE | Boolean | True when rate is available and is less than or equal to zero. |

### Staging Validation

| Metric | Value |
|---|---:|
| Input records | 4,235 |
| Output records | 4,235 |
| Input columns | 20 |
| Output columns | 26 |

No records are removed during staging generation.

---

# 5. Procurement Base Dataset

**File:** `data/analytical/procurement_base.csv`

**Purpose:** Extracts procurement transactions, standardizes quantity and rate measurements, preserves original values, and identifies records requiring review.

The dataset contains 3,870 records and 35 columns.

## 5.1 Inherited Columns

The procurement base inherits staging fields, with the following personal-information columns removed:

- PARTY_NAME
- MOBILE

The remaining inherited fields retain their original definitions and staging transformations.

## 5.2 Original Value Preservation

| Column | Data Type | Description |
|---|---|---|
| QTY_ORIGINAL | Integer | Quantity before unit standardization. |
| UNIT_ORIGINAL | String | Original quantity unit before standardization. |
| RATE_ORIGINAL | Float64 | Original rate before rate standardization. |
| TYPE_ORIGINAL | String | Original transaction type before filtering and transformation. |

## 5.3 Standardized Procurement Fields

| Column | Data Type | Description | Unit / Rule |
|---|---|---|---|
| QTY_QTL | Float64 | Transaction quantity converted into quintals. | Quintal |
| RATE_PER_QTL | Float64 | Standardized transaction rate per quintal. | INR per Quintal |
| RATE_BASIS | String | Indicates the original rate basis. | Per Man, Per Qtl, or Missing |
| TRANSACTION_CATEGORY | String | Identifies the transaction category. | Procurement |

### Quantity Conversion Rules

| Original Unit | Conversion Factor | Result |
|---|---:|---|
| Kg | 0.01 | Quintals |
| Man | 0.20 | Quintals |
| Qtl | 1.00 | Quintals |

Formula:

`QTY_QTL = QTY × Conversion Factor`

### Rate Standardization Rules

The processing script applies the following rule:

| Original Rate | Standardization |
|---|---|
| Below 3,000 | Multiply by 5 |
| 3,000 or above | Retain unchanged |
| Missing | Missing |

Formula:

`RATE_PER_QTL = RATE × 5` when RATE is below 3,000.

Otherwise, the original rate is retained.

`RATE_BASIS` records:

- `Per Man` when the original rate is below 3,000.
- `Per Qtl` when the original rate is 3,000 or above.
- `Missing` when the original rate is missing.

**Note:** These are the implemented processing rules. Their business assumptions should be confirmed with the client before treating them as universal pricing conventions.

## 5.4 Procurement Base Quality Flags

| Column | Data Type | Description |
|---|---|---|
| FLAG_INVALID_UNIT | Boolean | True when the unit is present but is not Kg, Man, or Qtl. |
| FLAG_MISSING_QTY | Boolean | True when quantity cannot be converted to a numeric value. |
| FLAG_MISSING_RATE | Boolean | True when rate cannot be converted to a numeric value. |

## 5.5 Procurement Filtering

Only the following transaction types are included:

- Kapas Kharidi
- Purchase
- PUR

| Metric | Records |
|---|---:|
| Staging records | 4,235 |
| Procurement records | 3,870 |
| Excluded records | 365 |

The analytical procurement output excludes `PARTY_NAME` and `MOBILE`.

---

# 6. Procurement Adjustments Dataset

**File:** `data/analytical/procurement_adjustments.csv`

**Purpose:** Extends the procurement base dataset with standardized moisture information, gross quantity in kilograms, deduction calculations, net quantity, and additional quality flags.

The dataset contains 3,870 records and 47 columns.

It inherits all 35 columns from the procurement base.

## 6.1 Derived Quantity Fields

| Column | Data Type | Description | Unit |
|---|---|---|---|
| GROSS_QTY_KG | Float64 | Gross procurement quantity converted from quintals into kilograms. | Kg |
| NET_QTY_KG | Float64 | Gross quantity after subtracting the recorded deduction. | Kg |

Formula:

`GROSS_QTY_KG = QTY_QTL × 100`

`NET_QTY_KG = GROSS_QTY_KG - DEDUCTION_RECORDED_KG`

Net quantity remains missing when the deduction is missing or invalid.

## 6.2 Moisture Fields

| Column | Data Type | Description |
|---|---|---|
| MOISTURE_STANDARDIZED | Float64 | Parsed numeric moisture value. |
| FLAG_MOISTURE_ASSUMED | Object in observed CSV | Indicates whether moisture was assumed from a descriptive value. |
| FLAG_MISSING_MOISTURE | Boolean | True when the original moisture value is missing or empty. |
| FLAG_INVALID_MOISTURE | Boolean | True when a non-missing moisture value cannot be parsed. |

### Moisture Parsing Rules

- Numeric values are converted to floating-point numbers.
- A percentage sign is accepted.
- The text value `High` is converted to 12.0.
- Unrecognized values become missing.

`FLAG_MOISTURE_ASSUMED` is intended to identify records where `High` was interpreted as 12.0.

**Data-quality note:** The inspected output contains 473 missing values in this flag column. Its saved representation should be treated cautiously until the missing-value behaviour is resolved.

## 6.3 Deduction Fields

| Column | Data Type | Description | Unit |
|---|---|---|---|
| DEDUCTION_RECORDED_KG | Float64 | Standardized deduction converted into kilograms. | Kg |
| DEDUCTION_SOURCE_TYPE | String | Indicates how the original deduction was interpreted. | Category |

### Deduction Source Categories

| Category | Meaning |
|---|---|
| MISSING | Original deduction is missing or empty. |
| PERCENT | Original deduction is expressed as a percentage. |
| KG | Original deduction is a numeric kilogram value. |
| INVALID | Original deduction cannot be interpreted using the supported formats. |

### Deduction Conversion Rules

**Percentage deduction:**

`DEDUCTION_RECORDED_KG = GROSS_QTY_KG × Percentage / 100`

**Numeric deduction:**

A numeric deduction is treated directly as kilograms.

**Missing or invalid deduction:**

The standardized deduction remains missing.

A missing deduction is not automatically assumed to be zero.

## 6.4 Deduction and Net Quantity Quality Flags

| Column | Data Type | Description |
|---|---|---|
| FLAG_MISSING_DEDUCTION | Boolean | True when deduction source type is MISSING. |
| FLAG_INVALID_DEDUCTION | Boolean | True when deduction source type is INVALID. |
| FLAG_DEDUCTION_EXCEEDS_GROSS | Boolean | True when recorded deduction exceeds gross quantity. |
| FLAG_INVALID_NET_QTY | Boolean | True when calculated net quantity is negative. |

### Interpretation

- A missing deduction prevents net quantity calculation.
- An invalid deduction also prevents net quantity calculation.
- A deduction greater than gross quantity results in a negative net quantity.
- Such records should be investigated rather than silently corrected.

---

# 7. Rajkot Market Benchmark Dataset

**File:** `data/analytical/rajkot_market_benchmarks.csv`

**Purpose:** Contains processed historical cotton market benchmark records for Rajkot APMC.

The dataset contains 285 records and 15 columns.

## 7.1 Column Definitions

| Column | Data Type | Description |
|---|---|---|
| State | String | State associated with the market record. |
| District | String | District associated with the market record. |
| Market | String | Market name. |
| Commodity | String | Commodity represented by the benchmark record. |
| Variety | String | Cotton variety represented in the market record. |
| Arrival_Date | String | Date of market arrival. |
| Min_Price | Float64 | Minimum recorded market price. |
| Max_Price | Float64 | Maximum recorded market price. |
| Modal_Price | Float64 | Modal market price. |
| Arrivals_Metric_Tonnes | Float64 | Quantity of arrivals recorded in metric tonnes. |
| Is_Duplicate | Boolean | Duplicate indicator present in the processed dataset. |
| Quality_Flags | Float64 | Source field present in the output; all 285 values are missing in the inspected dataset. |
| Source_File | String | Original source filename. |
| Source_Market_Label | String | Original market label from the source data. |
| Source_Row_Number | Integer | Original source row reference. |

### Benchmark Processing Rules

- Required source columns are validated.
- Arrival dates are parsed.
- Invalid arrival dates cause processing to fail.
- Records are restricted to 1 December 2025 through 30 November 2026.
- State, district, market, and commodity are validated against Gujarat, Rajkot, Rajkot, and Cotton.
- Minimum, maximum, and modal prices must be numeric and positive.
- Modal price must fall between minimum and maximum prices.
- Duplicate arrival-date and variety combinations cause processing to fail.
- Output is sorted by arrival date and variety.

### Units

| Field | Unit |
|---|---|
| Min_Price | INR per Quintal |
| Max_Price | INR per Quintal |
| Modal_Price | INR per Quintal |
| Arrivals_Metric_Tonnes | Metric Tonnes |

**Note:** The processed dataset retains source-related fields. The processing script does not establish a definition for `Quality_Flags`; this column requires source clarification.

---

# 8. Consolidated Market Benchmark Dataset

**File:** `data/analytical/market_benchmarks.csv`

**Purpose:** Combines processed Rajkot and Gondal cotton market benchmark records into a standardized analytical dataset.

The dataset contains 442 records and 10 columns.

## 8.1 Column Definitions

| Column | Data Type | Description |
|---|---|---|
| MARKET | String | Standardized market name: Rajkot APMC or Gondal APMC. |
| ARRIVAL_DATE | String | Standardized market arrival date. |
| ARRIVALS_METRIC_TONNES | Float64 | Market arrival quantity in metric tonnes. |
| VARIETY | String | Cotton variety represented in the benchmark record. |
| MIN_PRICE | Float64 | Minimum recorded market price. |
| MAX_PRICE | Float64 | Maximum recorded market price. |
| MODAL_PRICE | Float64 | Modal market price. |
| SOURCE_FILE | String | Original source filename. |
| PRICE_UNIT | String | Standardized price unit: INR per Quintal. |
| FLAG_INVALID_PRICE | Boolean | Identifies invalid price values or inconsistent price ranges. |

## 8.2 Benchmark Standardization

The consolidated dataset standardizes the following fields:

| Field | Standardization |
|---|---|
| MARKET | Rajkot APMC or Gondal APMC |
| ARRIVAL_DATE | Parsed as a date and saved in CSV date format |
| ARRIVALS_METRIC_TONNES | Numeric |
| MIN_PRICE | Numeric |
| MAX_PRICE | Numeric |
| MODAL_PRICE | Numeric |
| PRICE_UNIT | INR per Quintal |

### Invalid Price Conditions

`FLAG_INVALID_PRICE` is True if any of the following conditions apply:

1. Minimum price is less than or equal to zero.
2. Maximum price is less than or equal to zero.
3. Modal price is less than or equal to zero.
4. Minimum price exceeds maximum price.
5. Modal price is below minimum price.
6. Modal price exceeds maximum price.

### Consolidated Benchmark Coverage

| Market Source | Records |
|---|---:|
| Rajkot | 285 |
| Gondal | 157 |
| Consolidated | 442 |

The project benchmark period is:

- Start: 1 December 2025
- End: 30 November 2026

---

# 9. Common Data Types

The following data types are used across the datasets:

| Data Type | Description |
|---|---|
| String | Text-based values, identifiers, categories, and dates stored as text. |
| Integer | Whole-number values. |
| Float64 | Numeric values supporting decimal precision. |
| Boolean | True/False quality indicators. |
| Object | Mixed or nullable representation in the generated CSV when pandas cannot retain a simple Boolean type. |

CSV files do not independently preserve a complete database schema. The data types listed in this document represent the types observed when the files were loaded using pandas.

---

# 10. Important Data-Quality Considerations

The following points must be considered when using these datasets:

1. Some procurement records contain missing moisture values.
2. Some procurement records contain missing deduction values.
3. Moisture values may contain descriptive entries such as `High`.
4. Deduction values may be recorded as kilograms or percentages.
5. At least one deduction was identified as exceeding its corresponding gross quantity.
6. Missing deductions result in missing net quantities.
7. The Rajkot `Quality_Flags` column contains no populated values in the inspected output.
8. The observed `FLAG_MOISTURE_ASSUMED` column contains missing values and requires further review.
9. Benchmark matching does not cover every factory-gate transaction.
10. Data-quality flags identify conditions for investigation; they do not automatically establish that a transaction is invalid.

---

# 11. Reference Files

| Purpose | File |
|---|---|
| Raw procurement data | `data/raw/raw_client_purchases.csv` |
| Staging procurement data | `data/staging/purchases_staging.csv` |
| Procurement base | `data/analytical/procurement_base.csv` |
| Procurement adjustments | `data/analytical/procurement_adjustments.csv` |
| Rajkot market benchmarks | `data/analytical/rajkot_market_benchmarks.csv` |
| Consolidated market benchmarks | `data/analytical/market_benchmarks.csv` |
| Staging processing summary | `data/staging/staging_summary.json` |
| Procurement base summary | `data/analytical/procurement_base_summary.json` |
| Procurement adjustment summary | `data/analytical/procurement_adjustments_summary.json` |
| Rajkot benchmark summary | `data/analytical/rajkot_market_benchmarks_summary.json` |
| Consolidated benchmark summary | `data/analytical/market_benchmarks_summary.json` |
| Raw procurement quality report | `reports/data_quality_report.json` |

---

## 12. Documentation Scope

This data dictionary describes the observed Phase 1 dataset structures and the transformations implemented in the processing scripts.

Where a business definition or source-system meaning could not be established from the available code and data, it is explicitly identified as requiring clarification rather than assumed.