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
| 8 | 34 connectors listed (count comes from the catalogue; "70+" is NOT used) | integrations wall, `docs/INTEGRATION_STATUS.md` | all `planned`; the site says "No connectors are live yet" | per-connector production proof (`verified_on` + `evidence` in the catalogue) | "Connectors on request; N live" (the wall computes N) |
| 9 | Sync modes (Real-time, Daily, Scheduled) | wall | enforced: only for live + verified | production observation | "On request" |
| 10 | "324 capabilities / 23 modules" | not used on site | internal catalogue size | a shipped feature list | do not use |
| 11 | "SOC-aligned controls" / any certification | not used | not evidenced | audit report | "Security practices" with specifics |
| 12 | "24-36 months historical backfill" | not used | unconfirmed | delivery confirmation | "History is back-filled during the pilot" |
| 13 | "Variance report in 14 days" | not used | unconfirmed | delivery confirmation | "Timeline confirmed on the call" |
| 14 | "~110 hours per quarter reclaimed" | not used; calculator computes 12 min x 70% | assumption | time study | calculator shows its assumptions |
| 15 | "Customer data is not used to train models" | trust pillar 3 | policy, depends on AI vendor terms | contract clause / vendor terms | remove if not contractually true |
| 16 | "AI drafts, your team approves money movement" | trust pillar 2 | product design | approval flow shipped | "designed so people approve" until shipped |
| 17 | "Above 100 locations, no migration" | two tiers | positioning | architecture proof (read-only connections) | keep |
| 18 | Third-party logos (24 on hero) | hero, wall | not yet added | permission per vendor | text labels; footer non-affiliation line (added to footer.php 2026-12-11, wording awaits legal sign-off; per-vendor status in LOGO_PERMISSIONS.csv) |
| 19 | Case study numbers / quotes | not used until a customer approves in writing | none yet | signed customer approval | do not publish placeholders |
| 20 | "0% commingling" (brand fund vault KPI) | command card | unverified product claim | ledger design review plus a demo showing segregated sub-ledgers | "Segregated fund sub-ledger" without a number |
| 21 | "13-week cash view" / "Rolling 13-week cash forecast" | command card | feature to confirm as shipped | forecast working in a pilot | "Cash forecast" until shipped |
| 22 | Calculator: 2% of royalty-bearing sales go unreported (range 1% to 3%) | calculator, leak strip | assumption chosen by us; the range is a judgement, not data | at least one real data point (pilot reconciliation or customer interview) written under *Evidence* in `docs/CALCULATOR_ASSUMPTIONS.md` | "Illustrative estimate assuming 2% of royalty-bearing sales go unreported. Your real figure comes from the pilot." (already shown with the range) |
| 23 | Calculator: 12 minutes of manual reconciliation per location per month | calculator ("how this is calculated") | assumption | time study with a finance team (or two customer interviews) | shown as an assumption in the working; never as a measured fact |
| 24 | Calculator: 70% of that time can be automated (range 50% to 85%) | calculator ("how this is calculated") | assumption | measured automation rate from a pilot | shown as an assumption with its range |
| 25 | Product page demo data: unbilled jobs add up to $42,800, 140 demo units with health scores, fund balances, three-entity close table | `/platform/<card>/` demo tables | invented demo figures, labelled "Demo data, not customer results" on every page | an anonymised pilot dataset with the customer's written approval, or keep the label | shown with the label; the card figures and the table totals are kept equal by a test |
| 26 | Product page capability lists (before and with Weam, feature matrix with the 100-or-fewer / over-100 split) | `/platform/<card>/` | description of the intended product; which capabilities are shipped is for product to confirm | product sign-off per capability line (editable in WordPress per card) | remove or reword a line the product does not do yet |
| 27 | AI CFO assistant demo conversation | `/platform/ai-cfo-assistant/` | hand-written, not live output; says so under the table | the assistant's live mode passing its evaluation (Phase 8) | stays labelled "hand-written demo conversation, not live output" |
| 28 | Ask Weam widget: answers come only from six fictional units and say "Demo data. Not your numbers."; in live mode a model answer is shown only if every figure and unit in it is in that data | `/platform/ai-cfo-assistant/` (when switched on) | behaviour of our own code, verified by 160 service tests and a 60-question run; **a real model has not been run** | one real run of `scripts/assistant_eval.py --live` with the production key, a spend cap in the provider console, and the decision to switch the widget on | the widget stays off (default); the hand-written demo table shows instead |
| 29 | Security and audit page: approval flow ("nothing is posted or paid automatically"), read-only connections, logs that cannot be edited, figures that trace to source records, "customer data is not used to train models"; what the website does with data; "does not yet hold" any certification | `/security/` | design intent of the product (the same lines are in the trust section on the home page); the website part is checked against the code and settings | product owner confirms each line is true of the product as it will ship; security lead reviews the page; replace the certification sentence the day a certificate is issued, naming it and its scope | edit or remove the line in Settings or the page editor; the page text is only a default |
| 30 | Privacy notice and terms of use: drafted from what the site really collects (form fields, page counts, retention 24 months and 90 days); processors listed by kind (hosting, email, customer records and team chat, analytics, AI provider) | `/privacy/`, `/terms/` | matches the code and the retention settings (a test compares the numbers; another requires every processor kind and what the AI provider receives); **not reviewed by a lawyer** | legal sign-off on both; name each processor once chosen (the page says it will); the controller's legal name and contact route | the pages show the default text until an editor saves their own text in the page editor |
| 31 | About and contact: what Weam is building and who it is for; contact email and postal address; team | `/about/` | no address, email or team is written in the code: the contact block appears only when Settings > Weam is filled in | the legal entity name, a real contact email and postal address (Settings > Weam), and a team list if wanted (add it in the page editor) | the block stays hidden until filled in |
| 32 | Case studies: only real customers, with written permission, numbers they confirmed | `/case-studies/` | enforced in code: no permission date, no listing and a 404; the empty list says so and is `noindex` | the first customer's written permission and confirmed numbers; enter the date on the story | the list shows its empty state |
| 33 | Usage counts: "we count nothing and store nothing until you accept"; "Decline is as easy as Accept"; Global Privacy Control is honoured; the choice cookie lasts 180 days; counts are kept 90 days | footer banner, `/privacy/`, `/security/` | enforced by code and tested in Chrome in four regions (UK, France, Canada, US) with identical behaviour everywhere; the 90 days is the lead service's retention setting | legal review that a global opt-in banner is the policy wanted (stricter than the US needs, simpler than detecting regions); the real retention job scheduled (LEAD_PIPELINE.md) | remove the banner only together with all counting |
| 34 | AI crawler policy: AI answer engines and training crawlers are allowed by default (`/robots.txt`) | `/robots.txt`, Settings > Weam | a business decision, not a fact: default is "allow" so that assistants can read and cite the public pages | the owner picks allow, answer engines only, or block (Settings > Weam > AI crawlers) | switch it in Settings, no code change |

Cards carry the footnote "Figures on the cards are examples from demo data, not customer results." (rows 5-7). The launch gate is `python scripts/check_claims.py --launch`: it lists every row that is used on the site and not yet *verified* and exits 1 while any remain.

Process: every change to a number in `inc/content-data.php`, `hero-data.php`, or `integrations.json` updates this table in the same pull request.

## Every statement on `/security/`: owner and evidence (Task 11.3)

One row per sentence or list item on the Security and audit page. **Owner** is a role that answers for the statement (people are named by the company once the team exists: HUMAN). **Evidence** names a
file in this repository that holds the proof, or, for a statement that is still a design intent, the document that says what proof is missing. A test (`tests/qa/test_security.py`) fails when the page
gains a statement that has no row here, or a row loses its owner or its evidence file. "Verified by test" means our own code does it and a test shows it; it does not mean an outside party has audited it.

| ID | Statement starts with | Owner | Evidence | Status |
|---|---|---|---|---|
| S1 | Weam is designed so that software drafts and people approve | Product owner | `docs/CLAIMS_REGISTER.md` row 29, `docs/PAGE_BRIEFS.md` | summary of S2-S13; each part has its own row |
| S2 | Weam drafts. Journals, statements and notices are prepared | Product owner | `docs/PAGE_BRIEFS.md` | design intent; confirm in a pilot |
| S3 | A named person approves. Anything that moves money | Product owner | `docs/PAGE_BRIEFS.md` | design intent; confirm in a pilot |
| S4 | Everything is logged. The record shows who drafted | Engineering lead | `docs/PAGE_BRIEFS.md` | design intent; confirm in a pilot |
| S5 | Read-only connections when Weam sits on top | Engineering lead | `docs/INTEGRATION_STATUS.md` | design intent; no connector is live yet |
| S6 | Every variance becomes an exception with an owner | Product owner | `docs/PAGE_BRIEFS.md` | design intent; confirm in a pilot |
| S7 | Your customer data is not used to train models. | Engineering lead and the person who signs the AI provider contract | `docs/CLAIMS_REGISTER.md` row 29 | unverified: must match the provider contract (HUMAN) |
| S8 | Logs cannot be edited after the fact, and each figure | Engineering lead | `docs/PAGE_BRIEFS.md` | design intent; confirm in a pilot |
| S9 | The only things we collect are what you type | Privacy owner | `tests/qa/test_forms.py`, `tests/qa/test_consent.py` | verified by test |
| S10 | Questions typed into the demo assistant are not stored | Engineering lead | `services/assistant/tests/test_assistant.py` | verified by test (the question text is never logged or stored) |
| S11 | Our internal services are not reachable from the internet. | Engineering lead | `tests/qa/test_security.py`, `infra/nginx/weam-server.conf` | verified by test (notify not routed, lead admin routes blocked, limits per address) |
| S12 | Leads are deleted after 24 months and usage counts | Privacy owner | `services/lead/tests/test_leads_v2.py`, `tests/qa/test_inner_pages.py` | verified by test that the commands delete on schedule; running them on a schedule on the live host is HUMAN (`docs/LEAD_PIPELINE.md`) |
| S13 | Weam does not yet hold a third-party security certification | Founder | `tests/qa/test_inner_pages.py` | verified by test (no standard is named anywhere on the site) |

