# Monthly Procurement CSV - Column Validation Rules

| Column | Validation rule |
|---|---|
| TXN_NO | Must not be empty; duplicate IDs must be flagged for review, not deleted. |
| TXN_DATE | Must be a valid date between 2025-12-01 and 2026-11-30. |
| TYPE | Must not be empty; must contain a text transaction type. |
| PARTY_CODE | May be empty; if present, must be text. |
| PARTY_NAME | May be empty; if present, must be text. Flag TEST/DEMO names. |
| MOBILE | May be empty; if present, must contain a valid numeric phone value. |
| VILLAGE | May be empty; if present, must be text. |
| VARIETY | Must not be empty; if present, must be text. |
| GRADE | May be empty; if present, must be text. |
| QTY | Must be numeric and greater than zero when present. |
| UNIT | Must not be empty; expected units include Kg, Man, and Qtl. |
| RATE | Must be numeric and greater than zero when present. |
| AMOUNT | Must be numeric and non-negative when present. |
| MARKET | May be empty; if present, must be text. |
| PAY_DATE | May be empty; if present, must be a valid date and should not precede TXN_DATE. |
| REMARKS | May be empty; if present, must be text. |
| MOISTURE | May be empty; accept numeric values, percentage strings such as 12%, and descriptive values such as High. Do not force all values into numeric format. |
| DEDUCTION_KG | May be empty; accept numeric and percentage strings such as 1% and 2%. Preserve original values. |

## Row Status and Review Rules

- VALID: Record passes all applicable validation checks.
- INVALID: Record has one or more validation failures.
- CORRECTED: Use only when an actual correction has been applied and documented.
- SET_ASIDE: Record is excluded from downstream processing and must have a documented reason.
- DUPLICATE: Flag duplicate transaction IDs for manual review; do not automatically delete records.
- TEST_RECORD: Flag TEST/DEMO records with a clear review reason.

## Reconciliation and Source Integrity

- Generate SHA-256 checksums for all 12 original monthly source files.
- Compare current checksums with the original baseline.
- Mark files PASS only when the hashes match.
- Generate monthly reconciliation using original and loaded record counts.
- Verify that LOADED_RECORDS + SET_ASIDE_RECORDS equals ORIGINAL_RECORDS.
- Do not mark records as SET_ASIDE unless they are actually excluded.
- Preserve all original source files without modification.

## Validation Reports

The validation process generates:

- data_quality_report.json
- row_validation_status.csv
- duplicate_and_test_row_review.csv
- pay_date_validation_failures.csv
- current_source_file_checksums.csv
- checksum_verification.csv
- monthly_reconciliation.csv

Original source values must remain unchanged during validation. Validation should identify and report issues without silently modifying or dropping records.