# Claims register

Nothing in the **Status** column is "verified" yet. A claim stays out of production copy (or is labelled *illustrative* / *demo data*) until evidence is attached.

| # | Claim / number | Where used | Status now | Evidence needed | Safe wording if unproven |
|---|---|---|---|---|---|
| 1 | `$129,600` a year lost (120 units, $900K, 6%, 2%) | leak strip, calculator default | illustrative arithmetic | source for the 2% under-reporting assumption | "Illustrative: if 2% of royalty-bearing sales went unreported" (already in the footnote) |
| 2 | "3-way live match" | hero subtitle, leak strip, cards | product behaviour to confirm | working demo against a real pilot | "Reconciles reports against jobs and deposits" |
| 3 | "Same day instead of a 30-day close" | leak strip | target, not measured | measured close time in a pilot | "Aims to cut month-end close from weeks to days" |
| 4 | `$2.41M`, `1,284`, `37` on the hero screen | hero | demo data | n/a | screen is labelled DEMO DATA |
| 5 | `$6,550` variance (5.2%) | command card, sandbox | demo data | n/a | label as example |
| 6 | `$42,800` never invoiced | command card | demo data | n/a | label as example |
| 7 | "140 units ranked" | command card | demo | n/a | label as example |
| 8 | 33 connectors listed ("70+" is NOT used) | integrations data | all `planned` | per-connector production proof | "Connectors on request; N live" |
| 9 | Sync modes (Real-time, Daily, Scheduled) | wall | enforced: only for live + verified | production observation | "On request" |
| 10 | "324 capabilities / 23 modules" | not used on site | internal catalogue size | a shipped feature list | do not use |
| 11 | "SOC-aligned controls" / any certification | not used | not evidenced | audit report | "Security practices" with specifics |
| 12 | "24-36 months historical backfill" | not used | unconfirmed | delivery confirmation | "History is back-filled during the pilot" |
| 13 | "Variance report in 14 days" | not used | unconfirmed | delivery confirmation | "Timeline confirmed on the call" |
| 14 | "~110 hours per quarter reclaimed" | not used; calculator computes 12 min x 70% | assumption | time study | calculator shows its assumptions |
| 15 | "Customer data is not used to train models" | trust pillar 3 | policy, depends on AI vendor terms | contract clause / vendor terms | remove if not contractually true |
| 16 | "AI drafts, your team approves money movement" | trust pillar 2 | product design | approval flow shipped | "designed so people approve" until shipped |
| 17 | "Above 100 locations, no migration" | two tiers | positioning | architecture proof (read-only connections) | keep |
| 18 | Third-party logos (24 on hero) | hero, wall | not yet added | permission per vendor | text labels; footer non-affiliation line |
| 19 | Case study numbers / quotes | case studies | none yet | signed customer approval | do not publish placeholders |

Process: every change to a number in `inc/content-data.php`, `hero-data.php`, or `integrations.json` updates this table in the same pull request.
