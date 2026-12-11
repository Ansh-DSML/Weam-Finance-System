# reconciliation service

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/reconciliation/sample` | Demo data (also drives the product-page sandbox) |
| POST | `/api/v1/reconciliation/match` | Three-way match for a list of unit-periods |
| POST | `/api/v1/reconciliation/match-csv` | Same, from CSV text (columns: unit, period, reported, system, deposits) |

Rule: *evidence* is the job-system figure when it agrees with deposits within tolerance; if they disagree the unit is `needs_review`.
A unit is `matched` when the franchisee report is within tolerance of the evidence, otherwise `variance`.
Reference example: reported $118,400 vs system $124,950 vs deposits $124,950 = variance $6,550 (5.2%); at 6% royalty the shortfall is $393.00.
All money uses `Decimal`.
