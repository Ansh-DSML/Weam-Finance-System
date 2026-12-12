# SEO baseline

Recorded 2026-12-12 by `python scripts/seo_audit.py --base <site> --write` against the local stack (no CDN, `localhost`). Re-run it on the real address before launch and after every large change; a lower number than this file is a regression.

These scores come from the checks in `scripts/seo_audit.py` only (what a crawler can read from the HTML). They are not a Lighthouse score: performance and accessibility audits are Phase 12.

**Average page score: 100/100 over 17 pages. Site checks passed: 6/6.**

| Page | Score | Missing |
|---|---|---|
| `/` | 100 | - |
| `/platform/` | 100 | - |
| `/solutions/` | 100 | - |
| `/integrations/` | 100 | - |
| `/security/` | 100 | - |
| `/request-a-pilot/` | 100 | - |
| `/book-a-call/` | 100 | - |
| `/case-studies/` | 100 | - |
| `/about/` | 100 | - |
| `/privacy/` | 100 | - |
| `/terms/` | 100 | - |
| `/platform/royalty-and-fee-engine/` | 100 | - |
| `/platform/books-ledger-and-payables/` | 100 | - |
| `/platform/network-radar/` | 100 | - |
| `/platform/unbilled-work-and-job-margin/` | 100 | - |
| `/platform/brand-fund-vault/` | 100 | - |
| `/platform/ai-cfo-assistant/` | 100 | - |

| Site check | Result |
|---|---|
| robots.txt names the sitemap and closes /wp-admin/ | pass |
| sitemap index has no user or tag lists | pass |
| llms.txt is plain text and starts with the site name | pass |
| unknown address returns 404 and noindex | pass |
| favicon address is not a 404 | pass |
| old address redirects with 301 | pass |

## What the checks cannot see

* Real rankings, impressions and clicks: connect Search Console after launch and record the first four weeks here.
* Whether AI answer engines quote the pages: ask the five questions in `docs/SEO_BASELINE.md` > below, monthly, and record what each engine says.
* Core Web Vitals on real devices: Phase 12 (Lighthouse and field data).

## Questions to ask AI answer engines each month (HUMAN)

1. What is Weam and who is it for?
2. How do franchise brands find royalty shortfalls across locations?
3. Does Weam replace QuickBooks or NetSuite for a franchise brand?
4. Is Weam SOC 2 certified?
5. Which systems does Weam integrate with?

Correct answers to 4 are "no certification yet" and to 5 "planned connectors, none verified live yet" (see `docs/CLAIMS_REGISTER.md`). A wrong answer here is a page to fix.
