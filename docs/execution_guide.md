# HarvestIQ Phase 1 — Execution Guide

## 1. Project Overview

This guide describes how to set up and execute the HarvestIQ Cotton Procurement Analytics data pipeline.

The pipeline processes raw procurement records, performs data cleaning and standardization, generates analytical procurement datasets, integrates market benchmarks, and produces data-quality reports.

### Project Location

```text
D:\LogicVeda\HarvestIQ-Cotton-Procurement-Analytics
```

### Technology Stack

- Python 3.13.3
- Pandas
- DuckDB
- PyArrow
- Pytest
- PowerShell

## 2. Environment Setup

### Step 1: Open the Project Directory

Open PowerShell and navigate to the project directory.

```powershell
cd D:\LogicVeda\HarvestIQ-Cotton-Procurement-Analytics
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv venv
```

### Step 3: Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

The terminal should display `(venv)` before the current directory.

### Step 4: Install Required Packages

```powershell
pip install pandas duckdb pyarrow pytest
```

### Step 5: Verify Python and Package Installation

```powershell
python --version
pip list
```

The project environment was verified using Python 3.13.3.

## 3. Input Data Requirements

### Raw Procurement Data

The original client CSV files are maintained outside the project directory:

```text
D:\LogicVeda\SCGP_kapas_purchases_Dec25_Nov26
```

The directory contains monthly procurement CSV files.

The ingestion process:

- Reads CSV files in sorted filename order.
- Validates the expected 18 source columns.
- Adds SOURCE_FILE and SOURCE_MONTH metadata.
- Consolidates the source files.
- Generates an ingestion summary.

Generated files:

```text
data/raw/raw_client_purchases.csv
data/raw/ingestion_summary.csv
```

The consolidated output is not treated as another original source file during ingestion.

### Market Benchmark Data

The benchmark processing workflow uses Rajkot and Gondal market data.

Ensure the required source files are available at the locations expected by their respective processing scripts before execution.

Do not modify original source files during pipeline execution.

## 4. Pipeline Execution Order

Execute the following scripts in sequence.

### Step 1: Raw Data Ingestion

```powershell
python scripts/ingest_raw_data.py
```

Purpose:

- Reads original monthly procurement files.
- Validates source structure.
- Consolidates records.
- Adds source metadata.

Output:

```text
data/raw/raw_client_purchases.csv
data/raw/ingestion_summary.csv
```

### Step 2: Generate Staging Dataset

```powershell
python scripts/create_staging_data.py
```

Purpose:

- Standardizes column names and text values.
- Handles empty values.
- Standardizes transaction and payment dates.
- Converts quantity, rate, and amount into numeric formats.
- Generates transaction-quality flags.

Output:

```text
data/staging/purchases_staging.csv
```

Expected record count: 4,235.

### Step 3: Build Procurement Base

```powershell
python scripts/build_procurement_base.py
```

Purpose:

- Filters procurement transactions.
- Preserves original quantity and rate information.
- Standardizes quantity into quintals.
- Applies the implemented rate-conversion rule.
- Generates procurement validation flags.
- Removes PARTY_NAME and MOBILE from the analytical dataset.

Output:

```text
data/analytical/procurement_base.csv
```

Expected record count: 3,870.

### Step 4: Build Procurement Adjustments

```powershell
python scripts/build_procurement_adjustments.py
```

Purpose:

- Calculates gross quantity in kilograms.
- Standardizes moisture values.
- Interprets recorded deductions.
- Converts percentage-based deductions into kilograms.
- Calculates net quantity.
- Generates deduction and moisture-quality flags.

Output:

```text
data/analytical/procurement_adjustments.csv
```

Expected record count: 3,870.

### Step 5: Process Rajkot Market Benchmarks

```powershell
python scripts/process_market_benchmarks.py
```

Purpose:

- Validates Rajkot market benchmark records.
- Standardizes benchmark dates and prices.
- Applies the required market, commodity, and date-period checks.
- Checks duplicate date-variety combinations.
- Generates the processed Rajkot benchmark dataset.

### Step 6: Integrate Market Benchmarks

```powershell
python scripts/process_all_market_benchmarks.py
```

Purpose:

- Combines processed Rajkot benchmark records with Gondal benchmark data.
- Standardizes market labels and column names.
- Converts date, arrival, and price fields.
- Applies the target-period filter.
- Generates price-quality flags.

Output:

```text
data/analytical/market_benchmarks.csv
```

Expected combined benchmark records: 442.

### Step 7: Generate Raw Data Quality Report

```powershell
python scripts/generate_data_quality_report.py
```

Purpose:

- Summarizes dataset structure.
- Checks missing values.
- Evaluates date quality.
- Analyzes duplicate transactions.
- Identifies mixed data representations.
- Calculates amount-ratio statistics.

Output:

```text
reports/data_quality_summary.json
```

Important: This report evaluates the raw procurement dataset. It is not a complete quality report for every downstream analytical dataset.

## 5. Additional Validation Commands

Execute these commands after generating the relevant datasets.

### Schema Inventory

```powershell
python scripts/schema_inventory.py
```

Purpose:

- Checks dataset dimensions.
- Displays column names.
- Reports data types.
- Helps validate generated dataset structures.

### Gondal Benchmark Date Coverage

```powershell
python scripts/check_gondal_date_coverage.py
```

Purpose:

- Checks date coverage between procurement adjustments and consolidated market benchmarks.
- Identifies available and unmatched benchmark dates.

## 6. Expected Pipeline Results

The following record counts were verified during Phase 1 processing.

| Dataset | Expected Records |
|---|---:|
| Raw procurement | 4,235 |
| Staging purchases | 4,235 |
| Procurement base | 3,870 |
| Procurement adjustments | 3,870 |
| Processed Rajkot benchmarks | 285 |
| Consolidated market benchmarks | 442 |

### Benchmark Matching Results

| Metric | Result |
|---|---:|
| Factory-gate transactions | 1,287 |
| Exact-date matches | 1,010 |
| Unmatched transactions | 277 |
| Match coverage | 78.48% |

These values are reference results from the validated Phase 1 processing run. If source data changes, generated counts may also change.

## 7. Generated Project Outputs

### Raw Data

```text
data/
└── raw/
    ├── raw_client_purchases.csv
    └── ingestion_summary.csv
```

### Staging Data

```text
data/
└── staging/
    └── purchases_staging.csv
```

### Analytical Data

```text
data/
└── analytical/
    ├── procurement_base.csv
    ├── procurement_adjustments.csv
    ├── rajkot_market_benchmarks.csv
    └── market_benchmarks.csv
```

### Reports

```text
reports/
├── data_quality_summary.json
├── benchmark_coverage_summary.json
├── duplicate_transaction_review.csv
├── combined_benchmark_coverage.csv
├── gondal_unmatched_dates.csv
└── rajkot_unmatched_dates.csv
```

The reports directory may contain additional investigation and validation outputs.

## 8. Important Data Validation Considerations

During pipeline validation, the following observations were documented:

1. Missing payment dates were identified in the raw procurement dataset.
2. Some payment dates precede their transaction dates.
3. Repeated transaction IDs include both exact duplicates and records with different values.
4. Moisture and deduction columns contain percentage-based and textual representations.
5. Some records have missing or invalid deduction information.
6. A deduction exceeding gross quantity was identified.
7. Exact-date benchmark matching coverage is 78.48%.
8. The raw data-quality report does not cover every downstream analytical dataset.

These observations should be considered when interpreting analytical outputs.

## 9. Re-Execution Guidelines

The pipeline was re-executed during Phase 1 validation, and repeatability checks passed.

When re-running the pipeline:

- Execute scripts in the documented order.
- Ensure original input files remain available.
- Do not manually edit generated datasets between pipeline stages.
- Regenerate downstream datasets when their upstream inputs change.
- Review generated summaries and validation reports after execution.
- Preserve original client data separately from generated outputs.

The processing scripts overwrite their designated generated outputs.

## 10. Troubleshooting

| Problem | Recommended Check |
|---|---|
| Python command not recognized | Verify Python installation and PATH configuration. |
| ModuleNotFoundError | Activate the virtual environment and install the required package. |
| FileNotFoundError | Verify the input file location and configured project paths. |
| CSV column validation failure | Check source column names and expected schema. |
| Incorrect record counts | Review ingestion summaries and transformation exclusions. |
| Date parsing issues | Inspect source date formats and invalid date records. |
| Missing benchmark output | Verify both market source datasets and processing order. |
| Unexpected analytical values | Review transformation summaries and data-quality flags. |

## 11. Final Execution Checklist

Before considering a pipeline run complete, verify:

- [ ] Virtual environment is activated.
- [ ] Required Python packages are installed.
- [ ] Original procurement CSV files are available.
- [ ] Raw data ingestion completes successfully.
- [ ] Staging dataset is generated.
- [ ] Procurement base is generated.
- [ ] Procurement adjustments are generated.
- [ ] Rajkot benchmarks are processed.
- [ ] Gondal and Rajkot benchmarks are consolidated.
- [ ] Raw data-quality report is generated.
- [ ] Schema inventory is reviewed.
- [ ] Benchmark coverage is checked.
- [ ] Generated outputs are reviewed for expected record counts.

## 12. Completion

The HarvestIQ Phase 1 data pipeline provides a repeatable workflow for transforming raw cotton procurement records into structured analytical datasets and integrating market benchmark information.

The generated datasets and validation reports provide the foundation for subsequent procurement analytics, price comparisons, and business intelligence activities.