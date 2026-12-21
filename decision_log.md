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
| P-01 | 12% standard moisture comparison basis (resolved with 12% high-moisture basis; brief's 8% reference superseded for this comparison pending final sign-off) | Confirmed |
| P-02 | Exact moisture-based rate-normalization formula | Pending |
| P-03 | Interpretation of the ₹3,000 rate threshold | Pending |
| P-04 | Selection of modal or grade-specific APMC prices | Pending |
| P-05 | Treatment of conflicting repeated transaction IDs | Pending |
| P-06 | Equivalence of Purchase, PUR and Kapas Kharidi | Pending |
| P-07 | Treatment of missing payment dates | Pending |
| P-08 | Daily 9 AM report moisture rule: high-moisture lots use 12% basis and are flagged (`moisture_assumed_high = True`), resolving P-01/8% difference in this entry (worked example: 100 quintals gross at 12% moisture basis with 1% deduction = 1 quintal deduction, 99 quintals net before Rajkot comparison). No sheet will display a price comparison built on incomplete data (7:30 AM cut-off; 9:00 AM delay notice if late). | Pending sign-off |

## 3. Implementation Guidelines

1. All original source files must remain unchanged.
2. Confirmed business rules must be implemented consistently across data processing and dashboard calculations.
3. Pending decisions must not be implemented as confirmed assumptions.
4. All transformations must maintain transaction-level traceability.
5. Any future client clarification must be added to this decision log with its decision ID, date, description and status.

---

**Document Control:** This decision log records client-confirmed business rules and outstanding clarifications for HarvestIQ Release 1.0.
