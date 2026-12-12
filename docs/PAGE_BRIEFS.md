# Page briefs (Task 9.1)

One row per page: what it is for, who reads it, what it may say, what it links to. The words themselves live in `wordpress/wp-content/themes/weam/inc/page-data.php`
(defaults) and in the page editor (an editor's text replaces the default). Every page has its own search title and description (`Search title and description` box on the edit screen).

| Page | Job (plan) | Reader and the question they bring | May say | Must not say | Links out to | Linked from | Facts a human must supply |
|---|---|---|---|---|---|---|---|
| `/` Home | pick a path | an owner or CFO deciding whether to look further | the six sections already in `docs/HERO_V2_SPEC.md` | any figure not marked as demo | the two CTAs, `/solutions/`, `/security/`, `/platform/`, `/integrations/` | everywhere (wordmark) | none |
| `/platform/` | explain | "what do I get?" | six command cards, each with a demo | customer results | each card page, the two CTAs | header, footer, home | product sign-off on capability lines (claims row 26) |
| `/solutions/` | self-segment | "is this for a brand my size?" | the two starting points, side by side | prices, durations | platform, integrations, the two CTAs | header, footer, home (two-ways-in) | none |
| `/integrations/` | de-risk | "does it work with what we run?" | status of each connector as the catalogue says | "live" for anything not verified in production | request a connector via the CTAs | header, footer, home | which connectors are live (human, per connector) |
| `/security/` | remove objections | a CFO or an IT lead | approval flow, controls, what the website does with data, "no certification yet" | any certificate, audit report, penetration test or standard by name | privacy, the CTAs | header, footer, home (trust) | product owner confirms each design line; security contact email (Settings) |
| `/request-a-pilot/` | CTA 2 | someone ready to try it on real locations | scope, what we need, that the timeline is agreed on the call | a duration or a price | the form | header, home, everywhere (CTA) | the real pilot terms before any duration is promised |
| `/book-a-call/` | CTA 1 | someone who wants to talk first | what to expect, no obligation | a call length, a promise of a quote | the form, the booking page when `WEAM_BOOKING_URL` is set | header, home, everywhere (CTA) | the booking link |
| `/case-studies/` | prove | a sceptical buyer | stories with the customer's written permission and numbers they confirmed | anything anonymous or invented | the CTAs, platform | footer, about, security-adjacent pages | the first customer and their permission date (on the story) |
| `/about/` | trust | "who are these people?" | what we build, who it is for, how we work, contact details if set | a team, an address or a year we cannot back | case studies, integrations, security, the CTAs | footer, privacy | legal entity name, contact email, postal address, team list |
| `/privacy/` | compliance | anyone who sent a form | exactly what the code collects, retention (24 months, 90 days), who handles it | a processor not yet chosen, a retention period the code does not apply | about (contact), terms | footer, both forms | **lawyer review**, named processors, controller details |
| `/terms/` | compliance | anyone using the demos | demos are illustrative; use of the site; names and logos | warranties, SLAs, prices | privacy | footer, privacy | **lawyer review** |

Rules for all pages: one `h1`; the two CTAs are `data-cta="book"` and `data-cta="pilot"` and nothing else is styled as a CTA; every page is linked from at least two kinds of place
(header, footer or page content; tested by `tests/qa/test_inner_pages.py`); numbers, certificates, customers and logos follow `docs/CLAIMS_REGISTER.md`.
