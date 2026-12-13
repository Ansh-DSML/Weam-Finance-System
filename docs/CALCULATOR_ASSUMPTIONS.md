# Calculator assumptions (Task 5.1)

The calculator's result is only as good as three numbers. They are **our assumptions, not measurements**, and the page says so ("Illustrative estimate ... Your real figure comes from the pilot",
and the "How this is calculated" panel shows each number used). This page is the single place where finance and delivery sign them off.

## The formula (one function: `services/calculator/calculator_service/logic.py`)

```
royalties due per year   = locations x average sales per unit x royalty rate
annual leakage           = royalties due x understatement %                      (shown as expected, low and high)
hours reclaimed / quarter = locations x 12 minutes x 3 months / 60 x automation share x (close days / 20)   (expected, low, high)
best way in              = full system up to 100 locations, intelligence layer above
suggested button         = "Request a pilot" when expected leakage >= $50,000, otherwise "Book a call"
```

All money arithmetic uses decimals, rounds half up, and is checked against hand-worked cases and 400 random inputs (`services/calculator/tests/test_calculator.py`).
The page's first view (before any request) is the service's own answer for the default sliders; a test fails if the two ever differ.

## Decision: show a range (Task 5.1, third bullet)

**Decided: yes.** The page shows the expected figure large, with "Likely range $low to $high" under it, and the working below. Reasons: a single dollar figure invites "where does that come from?";
a range is honest about the uncertainty and costs nothing; sales teams can quote the low end. Low and high come from the settings below, validated at start-up (`low <= expected <= high`).

## The assumptions

| Assumption | Expected | Low | High | Setting names | Evidence so far | Sign-off |
|---|---|---|---|---|---|---|
| Share of royalty-bearing sales that goes unreported | 1% | 0.5% | 1.5% | `CALC_UNDERSTATEMENT_PCT`, `_LOW_PCT`, `_HIGH_PCT` | none (claims row 22) | **HUMAN: finance lead** |
| Manual reconciliation minutes per location per month | 12 | | | `CALC_MINUTES_PER_LOCATION_PER_MONTH` | none (claims row 23) | **HUMAN: delivery lead** |
| Share of that time Weam can automate | 70% | 50% | 85% | `CALC_AUTOMATION_SHARE`, `_LOW`, `_HIGH` | none (claims row 24) | **HUMAN: delivery lead** |
| Leakage at which "Request a pilot" is suggested | $50,000 | | | `CALC_PILOT_THRESHOLD_USD` | a sales judgement, not a claim | **HUMAN: sales lead** |

## What a human must do before launch

1. For each of the first three rows get **one real data point** (pilot reconciliation, customer interview, or the team's own books) and write it in the *Evidence so far* column with the date and who gave it.
2. If the data disagrees, change the setting (environment variable, no code change), update the row here and in `docs/CLAIMS_REGISTER.md`, and re-run `pytest services/calculator tests/qa/test_content.py`.
   Note that the calculator's panel is printed with the default case already in it ($64,800 from 120 units, $900K, 6%, 1%, range $32,400 to $97,200); changing the expected understatement means changing that copy in `section-calculator.php` too.
   The test `test_the_calculator_default_view_equals_what_the_service_computes` fails until both agree. (The leak strip above it quotes no figure, so nothing else repeats the number.)
3. Approve (or reword) the disclaimer in `logic.py`: "Illustrative estimate assuming 1% of royalty-bearing sales go unreported. Your real figure comes from the pilot."
4. Mark rows 22-24 *verified* in the claims register (`python scripts/check_claims.py --launch` then no longer lists them).

Until then the numbers are labelled illustrative everywhere they appear, which is what makes it safe to publish. Nothing here should be described as a customer result.
