# HarvestIQ — Data Pipeline Documentation

## 1. Overview

HarvestIQ Phase 1 implements a Python-based data processing pipeline for cotton procurement and market benchmark analytics.

The pipeline transforms original client procurement files and market benchmark datasets into standardized, validated, and analysis-ready CSV datasets.

The processing workflow consists of:

1. Raw data ingestion
2. Staging data generation
3. Procurement base generation
4. Procurement adjustments
5. Rajkot market benchmark processing
6. Consolidated market benchmark generation
7. Data-quality reporting and validation

## 2. Pipeline Architecture

```text
Original Client CSV Files
          |
          v
  ingest_raw_data.py
          |
          v
  data/raw/raw_client_purchases.csv
          |
          v
  create_staging_data.py
          |
          v
  data/staging/purchases_staging.csv
          |
          v
  build_procurement_base.py
          |
          v
  data/analytical/procurement_base.csv
          |
          v
  build_procurement_adjustments.py
          |
          v
  data/analytical/procurement_adjustments.csv


Rajkot Historical Data
          |
          v
  process_market_benchmarks.py
          |
          v
  data/analytical/rajkot_market_benchmarks.csv


Rajkot + Gondal Data
          |
          v
  process_all_market_benchmarks.py
          |
          v
  data/analytical/market_benchmarks.csv


Raw Procurement Data
          |
          v
  generate_data_quality_report.py
          |
          v
  reports/data_quality_report.json
```

## 3. Pipeline Processing Stages

### Stage 1: Raw Data Ingestion

**Script:** `scripts/ingest_raw_data.py`

**Purpose:**
- Reads monthly CSV files from the configured original client source directory.
- Processes source files in sorted filename order.
- Adds source-tracking columns: `SOURCE_FILE` and `SOURCE_MONTH`.
- Validates the expected 18-column structure.
- Consolidates the source files into one raw procurement dataset.
- Generates an ingestion summary.

**Output:**
- `data/raw/raw_client_purchases.csv`
- `data/raw/ingestion_summary.csv`

**Validation checkpoint:**
- Expected raw records: 4,235
- All monthly source files are consolidated.
- Source-file and source-month information is retained.

The ingestion script reads from the configured original source directory, not from its own generated consolidated output.

### Stage 2: Staging Data Generation

**Script:** `scripts/create_staging_data.py`

**Input:**
- `data/raw/raw_client_purchases.csv`

**Purpose:**
- Standardizes column names.
- Trims unnecessary whitespace.
- Handles missing values.
- Parses transaction and payment dates.
- Converts quantity, rate, and amount fields into numeric formats.
- Creates data-quality flags for identified issues.
- Preserves the original record count.

**Output:**
- `data/staging/purchases_staging.csv`
- `data/staging/staging_summary.json`

**Validation checkpoint:**
- Input records: 4,235
- Output records: 4,235

No records are removed during staging generation.

### Stage 3: Procurement Base Generation

**Script:** `scripts/build_procurement_base.py`

**Input:**
- `data/staging/purchases_staging.csv`

**Purpose:**
- Applies procurement-specific inclusion and exclusion rules.
- Converts procurement quantities into Quintals.
- Standardizes rates into INR per Quintal.
- Excludes records that do not satisfy the procurement base criteria.
- Generates a processing summary.

**Output:**
- `data/analytical/procurement_base.csv`
- `data/analytical/procurement_base_summary.json`

**Validation checkpoint:**

| Metric | Records |
|---|---:|
| Staging records | 4,235 |
| Procurement base records | 3,870 |
| Excluded records | 365 |

**Standardized units:**
- Quantity: Quintal
- Rate: INR per Quintal

### Stage 4: Procurement Adjustments

**Script:** `scripts/build_procurement_adjustments.py`

**Input:**
- Procurement base dataset

**Purpose:**
- Applies the configured procurement adjustment logic.
- Generates the adjusted procurement dataset.
- Produces a processing summary for validation.

**Output:**
- `data/analytical/procurement_adjustments.csv`
- `data/analytical/procurement_adjustments_summary.json`

**Validation checkpoint:**
- Procurement base records: 3,870
- Procurement adjustment records: 3,870

### Stage 5: Rajkot Market Benchmark Processing

**Script:** `scripts/process_market_benchmarks.py`

**Input:**
- `data/raw/rajkot_apmc_historical_data.csv`

**Purpose:**
- Processes historical Rajkot APMC cotton market data.
- Standardizes the benchmark dataset.
- Generates a processed Rajkot benchmark dataset and summary.

**Output:**
- `data/analytical/rajkot_market_benchmarks.csv`
- `data/analytical/rajkot_market_benchmarks_summary.json`

**Validation checkpoint:**
- Processed Rajkot benchmark records: 285

### Stage 6: Consolidated Market Benchmark Processing

**Script:** `scripts/process_all_market_benchmarks.py`

**Inputs:**
- Processed Rajkot benchmark data
- Gondal APMC cotton market data

**Purpose:**
- Integrates Rajkot and Gondal market benchmark records.
- Produces a consolidated benchmark dataset.
- Generates a processing summary.

**Output:**
- `data/analytical/market_benchmarks.csv`
- `data/analytical/market_benchmarks_summary.json`

**Validation checkpoint:**

| Source | Records |
|---|---:|
| Rajkot | 285 |
| Gondal contribution | 157 |
| Consolidated benchmarks | 442 |

### Stage 7: Data-Quality Reporting

**Script:** `scripts/generate_data_quality_report.py`

**Purpose:**
- Generates a data-quality report for raw procurement data.
- Summarizes identified procurement data-quality issues.
- Saves the report in JSON format.

**Output:**
- `reports/data_quality_report.json`
- `reports/data_quality_summary.json`

**Important scope limitation:**

This report describes raw procurement data quality. It should not be interpreted as a complete quality assessment of every final analytical dataset. Individual processing summaries and validation outputs must also be considered.

## 4. Reference Record Counts

The following counts represent the validated pipeline outputs.

| Processing Stage | Expected Records |
|---|---:|
| Raw procurement | 4,235 |
| Staging | 4,235 |
| Procurement base | 3,870 |
| Procurement adjustments | 3,870 |
| Rajkot benchmarks | 285 |
| Consolidated benchmarks | 442 |
| Gondal contribution | 157 |

These values serve as reference checkpoints during pipeline execution.

## 5. Execution Order

Run the scripts from the project root directory.

Activate the Python virtual environment first:

```powershell
.\venv\Scripts\Activate.ps1
```

Execute the pipeline in the following order:

```powershell
python scripts/ingest_raw_data.py

python scripts/create_staging_data.py

python scripts/build_procurement_base.py

python scripts/build_procurement_adjustments.py

python scripts/process_market_benchmarks.py

python scripts/process_all_market_benchmarks.py

python scripts/generate_data_quality_report.py
```

Review the generated summaries and validation outputs after execution.

## 6. Important Data-Quality Considerations

The following issues were identified during data investigation and should remain documented:

- Some procurement records contain missing moisture and deduction values.
- At least one deduction value exceeds its corresponding gross quantity and requires careful interpretation.
- Market benchmark matching is not complete for all factory-gate transactions.
- Benchmark coverage analysis identified 1,287 factory-gate transactions, of which 1,010 had exact-date matches and 277 remained unmatched.

The exact-date benchmark match percentage is 78.48%.

Unmatched transactions should not automatically be treated as invalid procurement records.

## 7. Reproducibility and Data Integrity

The pipeline was re-executed to verify repeatability.

The generated record counts matched the established reference counts.

Important operational considerations:

- Run scripts from the project root directory.
- Follow the documented execution order.
- Preserve the original client source files.
- Processing scripts overwrite their designated generated outputs.
- Do not manually modify generated datasets unless the change is part of a documented processing procedure.
- Review processing summaries after each major transformation.
- Keep source data separate from generated analytical outputs.

## 8. Final Pipeline Outputs

The primary analytical datasets are:

| Dataset | Location |
|---|---|
| Procurement base | `data/analytical/procurement_base.csv` |
| Procurement adjustments | `data/analytical/procurement_adjustments.csv` |
| Rajkot benchmarks | `data/analytical/rajkot_market_benchmarks.csv` |
| Consolidated benchmarks | `data/analytical/market_benchmarks.csv` |

Supporting summaries and quality reports are stored alongside their respective datasets or in the `reports/` directory.

## 9. Documentation Scope

This document describes the Phase 1 data ingestion and transformation pipeline.

It does not define downstream dashboard calculations, business KPIs, predictive models, or future production deployment architecture.