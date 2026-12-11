# calculator service

`POST /api/v1/calculator/estimate`

```
annual_leakage = locations x avg_unit_revenue x royalty_rate% x understatement%
hours_per_quarter = locations x 12 min x 3 months / 60 x 0.70 (automation share) x (close_days / 20)
```

Defaults (**assumptions, all returned in the response and listed in docs/CLAIMS_REGISTER.md**): understatement 2%, 12 manual reconciliation
minutes per location per month, 70% automatable. Example: 120 units x $900,000 x 6% x 2% = **$129,600**.
Path: `locations <= 100` -> `full_system`, otherwise `overlay`. CTA hint: leakage >= $50,000 -> `pilot`, else `book`.
