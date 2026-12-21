# HarvestIQ – Decision Log

**Project:** HarvestIQ – Cotton Procurement Analytics  
**Release:** 1.0  
**Last Updated:** 21 December 2026  
**Decision Source:** Client clarification received from Hetal Patel on 17 December 2026 and change request discussion on 21 December 2026.

## 1. Confirmed Business Decisions

### D-01: High Moisture Treatment

- **Decision:** Records containing `High` in the moisture field will be assigned a moisture value of 12%.
- **Additional requirement:** Such records must be flagged using `moisture_assumed_high = True`.
- **Original data:** The original moisture value must remain preserved.
- **Status:** Confirmed by client.

### D-02: Broker Commission Treatment

- **Decision:** Broker commission of 1% is paid separately.
- **Calculation:** Broker commission must not be added to the recorded procurement rate.
- **Benchmarking:** Procurement rates will be compared without adding broker commission.
- **Status:** Confirmed by client.

### D-03: Weight Deduction Interpretation

- **Decision:** A deduction recorded as `1%` represents 1% of the purchased transaction weight.
- **Calculation:**

  Deduction Weight = Gross Purchase Weight × 1%

  Net Purchase Weight = Gross Purchase Weight − Deduction Weight

- **Status:** Confirmed by client.

### D-04: Gondal Yard Benchmark Selection

- **Decision:** Purchases made at Gondal Yard must be benchmarked against Gondal APMC market prices.
- **Status:** Confirmed by client.

### D-05: Gate Purchase Benchmark Selection

- **Decision:** Gate purchases must be benchmarked against Rajkot APMC market prices.
- **Status:** Confirmed by client.

## 2. Pending Business Decisions

The following items require further clarification and must not be treated as confirmed business rules.

| ID | Pending Decision | Status |
|---|---|---|
| P-01 | 12% standard moisture comparison basis | Confirmed |
| P-02 | Exact moisture-based rate-normalization formula | Pending |
| P-03 | Interpretation of the ₹3,000 rate threshold | Pending |
| P-04 | Selection of modal or grade-specific APMC prices | Pending |
| P-05 | Treatment of conflicting repeated transaction IDs | Pending |
| P-06 | Equivalence of Purchase, PUR and Kapas Kharidi | Pending |
| P-07 | Treatment of missing payment dates | Pending |
| P-08 | Proposed daily 9 AM report moisture rule: 8% standard basis with 1% gross-weight deduction per full percentage point above 8% (awaiting client confirmation) | Pending |

## 3. Implementation Guidelines

1. All original source files must remain unchanged.
2. Confirmed business rules must be implemented consistently across data processing and dashboard calculations.
3. Pending decisions must not be implemented as confirmed assumptions.
4. All transformations must maintain transaction-level traceability.
5. Any future client clarification must be added to this decision log with its decision ID, date, description and status.
6. **Note:** P-01 currently lists "12% standard moisture comparison basis" as Confirmed, which differs from the project brief's 8% moisture basis; confirm with Hetal Patel before locking final calculations.

---

**Document Control:** This decision log records client-confirmed business rules and outstanding clarifications for HarvestIQ Release 1.0.
