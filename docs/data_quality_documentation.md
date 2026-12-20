# Data Quality Documentation

## 1. Purpose

This document describes the data-quality checks performed during the HarvestIQ cotton procurement analytics project.

The objective is to identify missing information, date inconsistencies, duplicate transactions, mixed data formats, amount-ratio variations, and benchmark matching limitations.

Data-quality findings are documented separately from data transformation rules. Identifying an issue does not automatically mean that the original record is incorrect.

## 2. Dataset Coverage

The raw procurement dataset is:

`data/raw/raw_client_purchases.csv`

| Metric | Value |
|---|---:|
| Total records | 4,235 |
| Total columns | 20 |
| Source files | 12 |
| Source months | 12 |
| First transaction date | 2025-12-01 |
| Last transaction date | 2026-11-30 |

The dataset consolidates procurement records from December 2025 through November 2026.

## 3. Missing Value Analysis

The following missing values were identified in the raw procurement dataset.

| Column | Missing Records |
|---|---:|
| REMARKS | 1,784 |
| MARKET | 1,291 |
| DEDUCTION_KG | 1,028 |
| MOBILE | 978 |
| MOISTURE | 838 |
| VILLAGE | 365 |
| PAY_DATE | 346 |
| PARTY_CODE | 162 |

### Observations

- REMARKS has the highest number of missing values.
- MARKET information is missing in 1,291 records.
- Moisture and deduction information is incomplete in a substantial number of records.
- Missing payment dates require attention when analyzing payment timelines.
- Missing values are retained as missing rather than automatically replaced with assumed values.

## 4. Date Quality Analysis

| Quality Check | Result |
|---|---:|
| Invalid transaction dates | 0 |
| Invalid non-empty payment dates | 0 |
| Missing payment dates | 346 |
| Payment before transaction | 43 |
| Source-month mismatches | 0 |

### Observations

1. No invalid transaction dates were identified.
2. No invalid non-empty payment dates were identified.
3. There are 346 records without payment dates.
4. There are 43 records where payment dates precede transaction dates.
5. No transaction-date and source-month mismatches were identified.

Transaction dates range from 1 December 2025 to 30 November 2026.

Payment dates range from 1 December 2025 to 21 December 2026.

Records with payment dates before transaction dates should be reviewed because they may indicate data-entry or date-recording inconsistencies.

## 5. Duplicate Transaction Analysis

Duplicate analysis was performed using transaction IDs and complete-record comparisons.

| Metric | Result |
|---|---:|
| Records in repeated transaction-ID groups | 131 |
| Unique repeated transaction IDs | 64 |
| Repeated occurrences beyond the first | 67 |
| Records in exact duplicate groups | 110 |
| Extra exact duplicate copies | 56 |
| IDs with different record versions | 11 |
| IDs with possible placeholder names | 11 |

### Interpretation

Two different types of duplication were investigated:

**A. Repeated transaction IDs**

A transaction ID appearing multiple times is treated as a repeated ID. However, repeated IDs do not necessarily represent identical records.

**B. Exact duplicate records**

Complete records with identical values are identified separately from repeated IDs containing different values.

### Duplicate Review

The file:

`reports/duplicate_transaction_review.csv`

contains 131 records belonging to repeated transaction-ID groups.

The review identified 11 transaction IDs with different record versions and possible placeholder party names, including TEST, Demo, and test entry.

Some groups contain both named-party and placeholder-party entries with different quantities.

These records require manual or client-side verification. They should not automatically be deleted or merged because the correct business values cannot be established from the available data alone.

## 6. Mixed Data Type Analysis

The MOISTURE and DEDUCTION_KG columns contain both numeric and non-numeric representations.

### Moisture

| Metric | Count |
|---|---:|
| Non-empty records | 3,397 |
| Numeric records | 2,439 |
| Non-numeric records | 958 |

Common non-numeric values:

| Value | Count |
|---|---:|
| 12% | 494 |
| High | 464 |

### Deduction

| Metric | Count |
|---|---:|
| Non-empty records | 3,207 |
| Numeric records | 1,944 |
| Non-numeric records | 1,263 |

Common non-numeric values:

| Value | Count |
|---|---:|
| 1% | 649 |
| 2% | 614 |

### Interpretation

Non-numeric values do not necessarily indicate invalid data.

For example:

- `12%` represents a percentage-based moisture value.
- `High` is a textual moisture category handled by the downstream transformation.
- `1%` and `2%` represent percentage-based deduction entries.

The procurement adjustment process interprets supported percentage-based values according to its transformation rules.

## 7. Amount Ratio Analysis

The quality report calculates:

`AMOUNT / (QTY × RATE)`

The results are grouped by the original UNIT column.

| Unit | Records | Valid Ratios | Median Ratio | Mean Ratio |
|---|---:|---:|---:|---:|
| Kg | 428 | 428 | 0.05 | 0.098 |
| Man | 2,537 | 2,537 | 1.00 | 0.982 |
| Qtl | 1,270 | 1,270 | 5.00 | 4.216 |

### Interpretation

The observed ratios vary by unit.

The analysis is intended to identify patterns that require further investigation. It is not proof of incorrect transaction amounts.

Differences may be associated with unit conventions and rate-conversion practices.

The raw-data quality report does not apply the procurement base transformation's unit and rate conversion rules before calculating these ratios.

Therefore, the results should be interpreted as exploratory indicators rather than confirmed financial discrepancies.

## 8. Procurement Transformation Quality Considerations

Additional observations were identified during downstream dataset validation.

### 8.1 Moisture and deduction information

The procurement adjustment dataset standardizes moisture and deduction information.

- Gross quantity is calculated in kilograms.
- Percentage-based deductions are converted into kilograms.
- Recorded numeric deductions are interpreted as kilograms.
- Net quantity is calculated by subtracting the recorded deduction from gross quantity.

Missing or invalid deduction information can prevent net quantity from being calculated reliably.

### 8.2 Deduction exceeding gross quantity

One record was identified where the recorded deduction exceeds the gross quantity.

This condition is flagged using:

`FLAG_DEDUCTION_EXCEEDS_GROSS`

Such records require investigation because they can produce invalid net quantities.

### 8.3 Moisture assumption flag

During schema validation, the `FLAG_MOISTURE_ASSUMED` field was observed to contain 473 missing values.

Its output behavior requires further investigation before treating it as a fully reliable Boolean quality indicator.

The existing transformation script should not be modified without first identifying the reason for these missing values.

## 9. Market Benchmark Matching Quality

Benchmark matching was evaluated using factory-gate procurement transactions and available market benchmark dates.

| Metric | Result |
|---|---:|
| Factory-gate transactions | 1,287 |
| Exact-date matches | 1,010 |
| Unmatched transactions | 277 |
| Match coverage | 78.48% |
| Unmatched percentage | 21.52% |

### Interpretation

A total of 1,010 factory-gate transactions have an exact-date benchmark match.

The remaining 277 transactions do not have an exact-date match in the available benchmark data.

An unmatched transaction is not automatically an invalid procurement record. It indicates that a corresponding benchmark observation was unavailable for the matching date.

Benchmark coverage should be considered when interpreting procurement-versus-market price comparisons.

## 10. Scope and Limitations

The automated report generated by:

`scripts/generate_data_quality_report.py`

evaluates the raw procurement dataset only.

It does not calculate a complete quality assessment across every downstream analytical dataset.

Additional validation is performed through individual transformation scripts and supporting reports.

Important limitations include:

1. Missing values do not always represent errors; some fields may be optional or unavailable in the source.
2. Repeated transaction IDs require individual interpretation.
3. Exact duplicate records and repeated IDs with different values are separate conditions.
4. Mixed textual and numeric values may represent valid business formats.
5. Amount-ratio variations require consideration of unit and rate conventions.
6. Benchmark matching coverage is incomplete.
7. Some downstream quality flags require additional investigation.

The available reports do not establish the correct business values for every flagged transaction.

## 11. Generated Quality Reports

| File | Purpose |
|---|---|
| `reports/data_quality_summary.json` | Raw procurement data-quality summary |
| `reports/benchmark_coverage_summary.json` | Benchmark matching coverage statistics |
| `reports/duplicate_transaction_review.csv` | Detailed review of repeated transaction IDs |

These reports provide supporting evidence for the documented quality findings.

## 12. Conclusion

The raw procurement dataset contains 4,235 records consolidated from 12 source files.

The automated checks identified missing information, payment-date inconsistencies, repeated transaction IDs, mixed data representations, and variations in amount ratios.

Downstream validation additionally identified deduction-related concerns and incomplete benchmark matching coverage.

The project preserves these observations through quality flags and supporting reports rather than automatically removing or changing potentially meaningful business records.

These findings should be considered when interpreting procurement quantities, net quantities, payment timelines, and market benchmark comparisons.