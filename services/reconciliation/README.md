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

## The sandbox is public, so it is bounded
| Limit | Setting | Over the limit |
|---|---|---|
| Units per request or csv | `RECON_MAX_UNITS` (500) | 413 (json) / 422 (csv) with a plain sentence |
| csv text size | `RECON_MAX_CSV_BYTES` (200,000) | 413 |
| Amount | at most 10^12 | 422 |
| Request body at the gateway | 300 KB | 413 |
| Calls per address | nginx zone `sandbox`: 60 a minute, burst 20 | 429 |

csv input may carry `$` and thousands commas, is read with a row limit (never the whole file), and a missing column is reported by name. Nothing sent is stored or logged.
The worst legitimate request (500 units) costs about 14 ms of CPU; see `docs/STRESS_TESTS.md` Phase 7. The page that uses this is `wordpress/wp-content/themes/weam/single-weam_module.php` with `assets/js/sandbox.js`.
