# calculator service

`GET /api/v1/calculator/estimate?locations=&avg_unit_revenue=&royalty_rate_pct=&close_days=` (used by the page; cacheable, `Cache-Control: public, max-age=600`) and `POST` with the same fields as JSON.

```
royalties due     = locations x avg_unit_revenue x royalty_rate%
annual leakage    = royalties due x understatement%                          expected 1%, low 0.5%, high 1.5%
hours per quarter = locations x 12 min x 3 months / 60 x automation share x (close_days / 20)    expected 70%, low 50%, high 85%
```

The answer holds the expected figure, the low and high ends, every assumption used, and `formula`: six readable steps built from the same numbers ("How this is calculated" on the page).
Example: 120 units x $900,000 x 6% x 1% = **$64,800** (range $32,400 to $97,200), about 50 hours a quarter (36 to 61).
Path: `locations <= 100` -> `full_system`, otherwise `overlay`. CTA hint: expected leakage >= `CALC_PILOT_THRESHOLD_USD` ($50,000) -> `pilot`, else `book`.

All assumptions are settings (`CALC_*`, see `docs/ENV_VARIABLES.md`); the service refuses to start if low <= expected <= high does not hold. They are assumptions, not measurements:
the sign-off table, the evidence still needed and the owner of each number are in `docs/CALCULATOR_ASSUMPTIONS.md` and `docs/CLAIMS_REGISTER.md` (rows 22-24).
Money is computed in `Decimal` and rounded half up. Test: `pytest services/calculator` (properties over 400 random inputs) and `tests/qa/test_calculator_ui.py` (live).
