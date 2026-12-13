# Execution plan

How to read this: **Phase -> Task -> Subtasks (checklist)**. Every task lists the **variables to keep** (where they live) and **what it connects to**, then a **done when** checklist.
Sizes: **S** = up to 1 day, **M** = 2-3 days, **L** = 4-5 days, for one person. Roles: **WP** (WordPress/PHP), **PY** (Python), **DS** (design), **MK** (marketing/content), **OPS** (hosting/security).
Skills in *italics* are from your Claude Code skill list (see [SKILLS_PLAYBOOK.md](SKILLS_PLAYBOOK.md)).

Order of phases: 0 -> 1 -> 2 can overlap with 4 and 5. Phase 3 needs 1 and 2. Phases 6-9 need 3. Phases 10-12 run after content is in. Phase 13 last.

---

## Phase 0: Foundations (this scaffold)
**Goal:** every developer can run the site and the tests in under 30 minutes. **Exit:** `scripts/test.ps1` green, stack up, WordPress shows the hero.
**Skills:** *office-hours*, *site-architecture*, *product-marketing*, *constraint-driven-development*.

#### Task 0.1: Create the project and the Python environment `[PY · S]`
- [ ] Run `Setup-Weam.ps1` (creates `Desktop\weam-finance-platform`, `.venv`, installs `requirements.txt`)
- [ ] Activate: `.\.venv\Scripts\Activate.ps1`
- [ ] Run `.\scripts\test.ps1`; expect 27 passed, 3 skipped
- [ ] Run `ruff check services scripts tests`; expect clean

**Variables:** none. **Connects to:** `requirements.txt`, `pyproject.toml`, `scripts/bootstrap-env.ps1`.
**Done when:** - [ ] tests green on a second machine too (proves it is reproducible)

#### Task 0.2: Git, branches, CI `[OPS · S]`
- [ ] `git init`, first commit, create remote
- [ ] Protect `main`; require the `ci` workflow (`.github/workflows/ci.yml`)
- [ ] Decide branch naming (`feat/`, `fix/`, `content/`)
- [ ] Add CODEOWNERS (theme -> WP, services -> PY)

**Connects to:** `.gitignore`, `.github/workflows/ci.yml`. **Done when:** - [ ] a pull request runs ruff, pytest and the PHP lint

#### Task 0.3: Secrets and `.env` `[OPS · S]`
- [ ] Copy `.env.example` to `.env`; generate `HMAC_SECRET`, `INTERNAL_API_KEY`, DB passwords (`python -c "import secrets;print(secrets.token_urlsafe(32))"`)
- [ ] Never commit `.env`; store production values in the host's secret manager
- [ ] Keep the variable list in [ENV_VARIABLES.md](ENV_VARIABLES.md) up to date whenever a variable is added

**Variables:** `HMAC_SECRET`, `INTERNAL_API_KEY`, `WP_DB_*`, `POSTGRES_*`. **Connects to:** every service (`weam_common.config`), `docker-compose.yml`.
**Done when:** - [ ] no `change-me` left in `.env` - [ ] `.env` is git-ignored (verify with `git status`)

#### Task 0.4: Bring up the Docker stack `[OPS · M]`
- [ ] Install Docker Desktop (WSL2 backend)
- [ ] `.\scripts\dev-up.ps1`; wait for health
- [ ] `.\scripts\wp-bootstrap.ps1` (installs WP, activates theme + plugin, creates pages, sets front page)
- [ ] Open http://localhost:8080 (site), http://localhost:8025 (Mailhog)
- [ ] Run the smoke tests: `$env:GATEWAY_URL="http://localhost:8080"; pytest tests/e2e`

**Variables:** `WP_SITE_URL`, `WP_ADMIN_*`, `GATEWAY_URL` (tests). **Connects to:** `docker-compose.yml`, `infra/nginx/default.conf`, `infra/wordpress/bootstrap.sh`.
**Done when:** - [ ] hero visible at `/` - [ ] 3 e2e tests pass - [ ] a test lead shows up in Mailhog
**Known risk:** the compose file was syntax-checked but not run during scaffolding; expect small fixes on first start (volume permissions on Windows are the usual one).

---

## Phase 1: Brand, tokens and logos
**Goal:** one design system in code and every logo cleared for use. **Exit:** no hard-coded colours in templates; `check_logos.py` clean.
**Skills:** *design-consultation*, *brandkit*, *high-end-visual-design*, *minimalist-ui*.

#### Task 1.1: Lock tokens and self-host fonts `[DS+WP · S]`
- [ ] Confirm palette in [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) with stakeholders
- [ ] Download Anton and Montserrat (400/500/600/700/800) as woff2 into `assets/fonts`
- [ ] Replace the Google Fonts link in `inc/enqueue.php` with `@font-face` in `tokens.css`; `font-display:swap`
- [ ] Preload the Anton file used by the hero title

**Variables:** CSS custom properties in `assets/css/tokens.css` (`--coral`, `--butter`, `--wine`, `--font-display`, `--font-body`). **Connects to:** every stylesheet.
**Done when:** - [ ] no request to fonts.googleapis.com in DevTools - [ ] contrast table in the design doc still true

#### Task 1.2: Collect and clear logos `[MK+DS · L]`
- [ ] Work through `logos/tools.txt` (33 files; 24 are hero tiles, do those first)
- [ ] For each vendor: check its brand/partner page for logo rules; record permission status in a sheet (vendor, source URL, licence, date, who approved)
- [ ] Save as `logos/tools/<exact file name>.svg`; trim whitespace, keep original colours
- [ ] Add the Weam logo as `logos/company/weam.svg`
- [ ] Add a footer line: "Product names and logos are trademarks of their respective owners. Weam is not affiliated with or endorsed by them unless stated."
- [ ] Run `python scripts\check_logos.py` until it prints no missing files

**Variables:** file names in `logos/tools.txt`; `slug` / `logo` fields in `services/integrations/data/integrations.json`. **Connects to:** `inc/logo-helper.php`, `inc/hero-data.php`, `integrations.js`, `header.php`.
**Done when:** - [ ] 24 hero logos + Weam logo present - [ ] permission sheet complete - [ ] legal sign-off on the disclaimer line
**Note:** Intuit (QuickBooks) and several others restrict logo use without a licence; use the official brand portal or ask partner teams. Do not scrape logo-download sites.

#### Task 1.3: Component pass `[DS+WP · M]`
- [ ] Review `.btn`, `.pill`, `.card`, `.stat`, `.switch` against the design doc at 3 widths
- [ ] Add focus and hover states; check keyboard order
- [ ] Add a `/style-guide/` page (draft) that renders every component

**Connects to:** `assets/css/base.css`, `sections.css`. **Done when:** - [ ] design sign-off recorded in the PR

---

## Phase 2: Hero v2 in production
**Goal:** the landing hero matches the approved board and is fast and accessible. **Exit:** Lighthouse mobile performance >= 85 on `/`; hero passes manual keyboard test.
**Skills:** *design-html*, *gsap-timeline* (only if you replace CSS animation), *make-interfaces-feel-better*, *browser-testing-with-devtools*.

#### Task 2.1: Visual parity and logos in tiles `[WP+DS · M]`
- [ ] Compare the live hero with the Hero v2 board side by side at 1440, 1280, 1024
- [ ] With logos present, check each tile's padding and contrast (white tile, logo `object-fit: contain`)
- [ ] Remove the text fallback only for tiles that have a logo (already automatic)
- [ ] Review tile list in `inc/hero-data.php`; remove or swap any vendor you cannot show

**Variables:** `weam_hero_tools()` fields `x,y,s,r,mx,my,d,sd,md,fd` (position, size, rotation, merge target, delays). **Connects to:** `hero-connect.php`, `hero.css`.
**Done when:** - [ ] design approves screenshots

#### Task 2.2: Behaviour and accessibility `[WP · S]`
- [ ] Verify the five stages and timings in [HERO_V2_SPEC.md](HERO_V2_SPEC.md)
- [ ] Confirm **no replay path exists** (button disabled after click, CTAs replace it, refresh resets)
- [ ] Test `prefers-reduced-motion` (no shake, no bills, end state reached)
- [ ] Screen-reader pass: button, live counter, hidden decoration

**Variables:** `data-total` (tile count), stage timings in `hero.js` (900 / 1800 / 2700 ms). **Connects to:** `hero.js`.
**Done when:** - [ ] checklist in the spec ticked

#### Task 2.3: Mobile and tablet `[WP+DS · M]`
- [ ] Review the below-720 px treatment (monitor fills width, pills hidden, bills 60%)
- [ ] Decide whether phones get a simplified hero (fewer tiles) and, if yes, add a second data set
- [ ] Test on one real iPhone and one mid-range Android

**Variables:** `--k`, `--fall` (set by `hero.js`). **Done when:** - [ ] no horizontal scroll at 320 px - [ ] CTAs reachable without scrolling past the fold on a 390x844 screen after the sequence

#### Task 2.4: Hero events `[WP+PY · S]`
- [ ] Confirm `hero_complete` and `cta_click` events reach `POST /api/v1/leads/events`
- [ ] Add a `connect_click` event on the Connect button (new line in `hero.js`)
- [ ] Define the funnel: hero_view -> connect_click -> hero_complete -> cta_click -> lead_submitted

**Connects to:** `tracking.js`, lead service `events` endpoint. **Done when:** - [ ] events visible in the `events` table

---

## Phase 3: Home page sections
**Goal:** the ten-section home page in strategy order with approved copy. **Exit:** content sign-off; every number traceable in [CLAIMS_REGISTER.md](CLAIMS_REGISTER.md).
**Skills:** *copywriting*, *copy-editing*, *marketing-psychology*, *cro*, *dataviz*.

Section order (see [CONVERSION_STRATEGY.md](CONVERSION_STRATEGY.md)): hero, leak strip, two tiers, command cards, integrations wall, calculator, pilot path, trust, FAQ, final CTA.

#### Task 3.1: Copy and claims sign-off `[MK · M]`
- [ ] Walk the claims register; mark each row *verified*, *illustrative (labelled)* or *remove*
- [ ] Rewrite headings to the voice guide (plain words, numbers, no jargon)
- [ ] Legal reads the Trust and FAQ text

**Variables:** arrays in `inc/content-data.php`. **Done when:** - [ ] zero "unverified" rows left for launch scope

#### Task 3.2: Build and polish each section `[WP+DS · L]`
- [ ] Leak strip: three stats; footnote shows the formula
- [ ] Two tiers: tabs work with keyboard (arrow keys), default state chosen by `?size=` or the calculator result
- [ ] Command cards: link each card to its product page (Phase 7)
- [ ] Pilot path: confirm step names and durations with delivery
- [ ] Trust: one proof object per pillar (sample audit pack screenshot, approval log, lineage view)
- [ ] FAQ: JSON-LD matches visible text

**Connects to:** `template-parts/section-*.php`, `sections.css`. **Done when:** - [ ] each section reviewed at 3 widths

#### Task 3.3: Move content into WordPress `[WP · M]`
- [ ] Migrate command cards to `weam_module` posts, FAQ to `weam_faq`, integrations content to `weam_integration`
- [ ] Replace the PHP arrays with `WP_Query` loops (keep arrays as the fallback)
- [ ] Add ACF-style fields (or native meta) for KPI, bullet list, tier flags

**Variables:** CPT slugs `weam_module`, `weam_faq`, `weam_integration`, `weam_case_study` (`class-weam-cpt.php`). **Done when:** - [ ] marketing edits a card in wp-admin and the home page changes

---

## Phase 4: Lead capture and follow-up (the two CTAs)
**Goal:** every submission is stored, routed and answered. **Exit:** a test lead goes browser -> Postgres -> team email -> acknowledgement in under 10 seconds.
**Skills:** *signup*, *api-and-interface-design*, *security-and-hardening*, *test-driven-development*.

#### Task 4.1: Pages and forms `[WP · M]`
- [ ] Finish `/book-a-call/` and `/request-a-pilot/` (page templates exist)
- [ ] Add a visible privacy line and link; consent checkbox is already required by the API
- [ ] Add success state with next steps; keep the form on the page (no redirect) unless analytics needs one
- [ ] Prefill from query string (`?locations=120`, from calculator result)

**Variables:** form field names `name,email,company,locations,stack,message,consent,website(honeypot)`. **Connects to:** `form-lead.php`, `forms.js`, lead `LeadIn` schema.
**Done when:** - [ ] both forms pass keyboard and screen-reader checks

#### Task 4.2: Production database and migrations `[PY · M]`
- [ ] Point `LEAD_DATABASE_URL` at Postgres
- [ ] Create the first Alembic migration from `models.py`; remove `create_all` for non-dev
- [ ] Add indexes for `email`, `created_at`; add a retention job (delete leads after N months per policy)

**Variables:** `LEAD_DATABASE_URL` (`postgresql+psycopg://user:pass@postgres:5432/lead`). **Connects to:** `lead_service/main.py`, `infra/postgres/init.sql`.
**Done when:** - [ ] `alembic upgrade head` runs in CI against a Postgres service

#### Task 4.3: Notifications, CRM and calendar `[PY+MK · M]`
- [ ] Choose email provider; set `NOTIFY_SMTP_*`, `NOTIFY_FROM_EMAIL`, SPF/DKIM/DMARC on the domain
- [ ] Add Slack webhook (`NOTIFY_SLACK_WEBHOOK_URL`) for a #leads channel
- [ ] Add a CRM push (HubSpot or Salesforce) as a third channel in `notify_service/api.py`
- [ ] Booking: embed the scheduling tool URL on `/book-a-call/` (new variable `WEAM_BOOKING_URL`)
- [ ] Route by tier: `overlay` leads to enterprise owner, `full_system` to SMB owner

**Variables:** `NOTIFY_TEAM_EMAIL`, `NOTIFY_SMTP_HOST/PORT/USER/PASSWORD`, `NOTIFY_SLACK_WEBHOOK_URL`, `WEAM_BOOKING_URL`. **Connects to:** `notify_client.py` -> notify `/internal/lead`.
**Done when:** - [ ] lead appears in CRM with UTM and source path

#### Task 4.4: Enforce request signing on the WordPress proxy path `[PY+WP · S]`
- [ ] Decide: keep the `/wp-json/weam/v1/lead/*` proxy or delete it (browser already posts directly)
- [ ] If kept, verify `X-Weam-Signature` in the lead service using `weam_common.security.verify_signature` on a separate route
- [ ] Add a test with a bad signature

**Variables:** `HMAC_SECRET` (services) must equal `WEAM_HMAC_SECRET` (WordPress). **Connects to:** `class-weam-rest-proxy.php`, `weam_common/security.py`.
**Done when:** - [ ] unsigned proxy requests are rejected (or the proxy is removed)

#### Task 4.5: Abuse protection `[OPS+PY · S]`
- [ ] Keep nginx `limit_req` (10 per minute per IP on forms); tune after launch data
- [ ] Add Turnstile/hCaptcha only if spam appears (honeypot is on already)
- [ ] Alert when leads per hour spikes

**Done when:** - [ ] a scripted burst of 50 posts is throttled

---

## Phase 5: Calculator and the numbers
**Goal:** a calculator the CFO's team would trust. **Exit:** every default assumption is signed off by finance/delivery.
**Skills:** *free-tools*, *cro*, *dataviz*, *ab-testing*.

#### Task 5.1: Validate assumptions `[MK+PY · M]`
- [ ] Review the three defaults: understatement **1%**, **12** manual reconciliation minutes per location per month, **70%** automatable
- [ ] Get at least one real data point per assumption (pilot or customer interview) and write the source in the claims register
- [ ] Decide whether to show a range (low / expected / high) instead of one figure

**Variables:** `CALC_UNDERSTATEMENT_PCT`, `CALC_MINUTES_PER_LOCATION_PER_MONTH`, `CALC_AUTOMATION_SHARE`, `CALC_PILOT_THRESHOLD_USD`. **Connects to:** `calculator_service/config.py`, `logic.py`.
**Done when:** - [ ] disclaimer text approved - [ ] unit tests updated for new defaults

#### Task 5.2: UX `[WP+DS · M]`
- [ ] Number formatting, slider labels, keyboard control
- [ ] Show the formula in a "how this is calculated" disclosure
- [ ] Hand off the result: "Request a pilot" button carries `?locations=`; the CTA highlighted follows `recommended_cta`
- [ ] Fire `calc_used` event with the inputs (no PII)

**Connects to:** `calculator.js`, `section-calculator.php`. **Done when:** - [ ] result persists on reload via query string

---

## Phase 6: Integrations
**Goal:** a wall and page that are true. **Exit:** every connector shown as "live" really syncs.
**Skills:** *site-architecture*, *seo-programmatic*, *schema*.

#### Task 6.1: Make the catalogue honest `[PY+MK · M]`
- [ ] For each of the 33 entries record real status: `planned`, `beta`, `live`
- [ ] Set `verified: true` only after a production sync is observed; update `sync_mode`
- [ ] Cut the public count to what is live ("N connectors live, M on request")

**Variables:** `status`, `verified`, `sync_mode` in `data/integrations.json`. **Connects to:** `repository.py` (label rule), `integrations.js`.
**Done when:** - [ ] the wall never shows a sync mode for a non-live connector (a test enforces this)

#### Task 6.2: Integrations page and per-tool pages `[WP · M]`
- [ ] `/integrations/` uses `template-integrations.php`
- [ ] Create one `weam_integration` post per live connector: what it syncs, setup time, screenshots, FAQ
- [ ] Schema: `SoftwareApplication` + breadcrumbs

**Done when:** - [ ] each live connector has a page linked from the wall

---

## Phase 7: Product pages (the six command cards)
**Goal:** one deep-dive page per card using the four-block anatomy. **Exit:** royalty engine page live with a working sandbox.
**Skills:** *frontend-ui-engineering*, *dataviz*, *ui-component-libraries*.

Four blocks per page: (1) live sandbox, (2) before vs with Weam, (3) feature matrix filterable by tier (100 or fewer / over 100), (4) sticky CTA bar (both CTAs).

#### Task 7.1: Product page template `[WP · M]`
- [ ] Finish the product page template (now `single-weam_module.php`)
- [ ] Feature matrix from `weam_module` meta; tier filter as a switch
- [ ] Sticky bar already present; verify it never covers form fields on mobile

**Connects to:** `weam_module` CPT. **Done when:** - [ ] template renders for all six cards from content only

#### Task 7.2: Royalty sandbox `[WP+PY · L]`
- [ ] Fetch `GET /api/v1/reconciliation/sample`; render three columns (reported, system, deposits) and the variance
- [ ] Let visitors edit the reported figure; call `POST /match`; show status chip and shortfall
- [ ] Optional: CSV drop zone using `/match-csv` (demo only; never store uploads; show a "do not upload real data" notice)

**Variables:** `royalty_pct`, `tolerance_pct` (request body). **Connects to:** reconciliation service.
**Done when:** - [ ] reference example shows variance $6,550 (5.24%) and shortfall $393.00 at 6%

#### Task 7.3: The other five cards `[MK+WP · L]`
- [ ] Books/ledger/AP, Network radar, Unbilled work, Brand fund vault, AI CFO assistant
- [ ] Each page: one real-looking but labelled demo visual, before/after, matrix

**Done when:** - [ ] all six pages published and linked from the command cards

---

## Phase 8: "Ask Weam" assistant
**Goal:** a safe, useful demo of the AI layer. **Exit:** 50-question evaluation set passes; no invented numbers.
**Skills:** *api-and-interface-design*, *security-and-hardening*, *doubt-driven-development*.

#### Task 8.1: Widget `[WP · M]`
- [ ] Floating or inline widget; suggested questions; shows citations under each answer
- [ ] Label: "Demo data. Not your numbers."
- [ ] Feature switch in Settings > Weam (`enable_assistant`)

**Variables:** option `weam_settings[enable_assistant]`. **Connects to:** `POST /api/v1/assistant/ask`.
**Done when:** - [ ] widget off by default in production until Task 8.3 is done

#### Task 8.2: Guardrails and evaluation `[PY · M]`
- [ ] Write 50 test questions: 25 in scope, 15 off-topic, 10 injection attempts; store in `services/assistant/tests/`
- [ ] Extend `guardrails.py` from failures; keep refusals polite and short
- [ ] Add per-IP rate limit in nginx (already `forms` zone burst 5)

**Done when:** - [ ] all 50 behave as expected in demo mode

#### Task 8.3: Live model mode `[PY · S]`
- [ ] Set `ASSISTANT_ANTHROPIC_API_KEY` and `ASSISTANT_MODEL` in production secrets
- [ ] Add a monthly spend cap in the provider console and an alert
- [ ] Re-run the evaluation set in live mode; log refusals and fallbacks

**Variables:** `ASSISTANT_ANTHROPIC_API_KEY`, `ASSISTANT_MODEL`, `max_tokens` (400). **Done when:** - [ ] live answers cite only dataset units

---

## Phase 9: Inner pages
**Goal:** the full sitemap. **Exit:** every page in the list is published with unique title and description.
**Skills:** *site-architecture*, *seo-content*, *copywriting*.

| Page | Slug | Template | Key blocks | Primary job |
|---|---|---|---|---|
| Platform | `/platform/` | default | six cards, tier switch | explain |
| Solutions by scale | `/solutions/` | default | 100 or fewer vs over 100, comparison | self-segment |
| Integrations | `/integrations/` | integrations | wall, request-a-connector note | de-risk |
| Security and audit | `/security/` | default | controls, approval flow, audit pack, data handling | remove objections |
| Request a pilot | `/request-a-pilot/` | pilot | scope, timeline, form | CTA 2 |
| Book a call | `/book-a-call/` | book-call | what to expect, form or calendar | CTA 1 |
| Case studies | `/case-studies/` | CPT archive | numbers, quotes (real only) | prove |
| About / Contact | `/about/` | default | team, address | trust |
| Privacy, Terms | `/privacy/`, `/terms/` | default | legal text | compliance |

#### Task 9.1: Build pages `[WP+MK · L]` subtasks: [ ] content brief per page [ ] build in blocks/templates [ ] internal links from home sections [ ] unique `<title>` and meta description
#### Task 9.2: Navigation `[WP · S]` subtasks: [ ] primary menu = Platform, Solutions by scale, Integrations, Security and audit [ ] footer menu [ ] the front page keeps the minimal hero header
**Connects to:** `header.php`, `footer.php`, menus (`register_nav_menus`). **Done when:** - [ ] no orphan pages (each linked from at least two places)

---

## Phase 10: SEO, AI search (GEO) and analytics
**Goal:** be found by people and by AI answer engines; measure the funnel. **Exit:** audit scores recorded as baseline.
**Skills:** *seo-audit*, *seo-technical*, *seo-schema*, *seo-sitemap*, *ai-seo*, *geo-audit*, *geo-llmstxt*, *analytics*.

#### Task 10.1: Technical SEO `[WP · M]`
- [ ] XML sitemap, robots.txt, canonical URLs, 301 rules, 404 page
- [ ] Open Graph and Twitter images (1200x630)
- [ ] Core Web Vitals pass (see Phase 12)

#### Task 10.2: Structured data `[WP · S]`
- [ ] Keep Organization (`class-weam-schema.php`), FAQPage (FAQ section)
- [ ] Add BreadcrumbList, SoftwareApplication (product pages), Product/Service as appropriate

#### Task 10.3: GEO `[MK+WP · S]`
- [ ] Add `llms.txt` describing the site and key pages; allow reputable AI crawlers in `robots.txt` (your policy call)
- [ ] Write answer-first intros (40-60 words) on key pages; cite real sources

#### Task 10.4: Analytics and consent `[MK+WP · M]`
- [ ] Choose analytics (GA4, Plausible, PostHog); keep our `events` table as first-party backup
- [ ] Consent banner that blocks non-essential scripts until accepted (EU/UK/CA rules)
- [ ] Dashboards: hero completion rate, CTA split, form completion, calculator use

**Variables:** `GA_MEASUREMENT_ID` (new, optional), consent cookie name `weam_consent`. **Connects to:** `tracking.js`, lead `events`.
**Done when:** - [ ] baseline report saved in `docs/` - [ ] consent tested in three regions

---

## Phase 11: Security, privacy and compliance
**Goal:** nothing embarrassing in a finance buyer's due diligence. **Exit:** checklist below fully ticked; security page text matches reality.
**Skills:** *security-and-hardening*, *cso*, *security-review*.

#### Task 11.1: Platform hardening `[OPS · M]`
- [ ] TLS everywhere, HSTS, secure cookies; WordPress admin behind 2FA and IP allow-list if possible
- [ ] Disable unused plugins; auto-update minor core; weekly plugin review
- [ ] Content-Security-Policy in report-only mode first, then enforce
- [ ] Backups: daily DB + uploads, 30-day retention, restore drill once

#### Task 11.2: Application security `[PY · M]`
- [ ] Dependency audit (`pip-audit`) in CI; Dependabot on
- [ ] Secrets scan in CI
- [ ] Review all inputs for length and type (done for forms; recheck new endpoints)

#### Task 11.3: Privacy and claims `[MK+OPS · S]`
- [ ] Privacy policy lists leads data, retention, processors (email, CRM, analytics, AI provider)
- [ ] Do **not** claim SOC 2, ISO 27001 or "SOC-aligned" unless it is true and evidenced; use "security practices" language until then
- [ ] Confirm what the AI provider does with data; the "not used to train models" line must match the contract

**Done when:** - [ ] every statement on `/security/` has an owner and an evidence link in the claims register

---

## Phase 12: QA, performance, accessibility
**Goal:** ship without regressions. **Exit:** all green on the release checklist.
**Skills:** *qa*, *browse*, *benchmark*, *performance-optimization*, *design-review*.

#### Task 12.1: Functional QA `[QA · M]` - [ ] test matrix: Chrome, Safari, Firefox, Edge; iOS Safari, Android Chrome - [ ] forms: valid, invalid, offline, double-submit - [ ] calculator extremes - [ ] wall with a service down (shows the message, page still usable)
#### Task 12.2: Performance `[WP · M]` - [ ] Lighthouse mobile >= 85 home, >= 90 inner pages - [ ] LCP < 2.0 s, CLS < 0.05, INP < 200 ms - [ ] image/SVG sizes; defer non-critical JS; page cache (WP) + gzip/brotli (nginx)
#### Task 12.3: Accessibility `[DS+WP · M]` - [ ] WCAG 2.2 AA audit (contrast table in design doc; keyboard; focus; labels) - [ ] reduced-motion verified - [ ] screen reader pass on hero, forms, calculator
#### Task 12.4: Load and failure testing `[PY+OPS · S]` - [ ] 50 concurrent users on calculator and leads - [ ] kill each service in turn and confirm graceful messages

**Done when:** - [ ] release checklist signed

---

## Phase 13: Deploy, launch, improve
**Goal:** live, monitored, and learning. **Exit:** two weeks of stable traffic and the first CRO test running.
**Skills:** *setup-deploy*, *shipping-and-launch*, *land-and-deploy*, *canary*, *observability-and-instrumentation*, *ab-testing*.

#### Task 13.1: Hosting `[OPS · M]`
- [ ] Choose target (single VM with Docker Compose is enough to start; managed containers later)
- [ ] DNS, TLS, firewall (only 80/443 public), secrets in the host's store
- [ ] Production compose override: no Mailhog, real SMTP, restart policies, resource limits, log shipping
- [ ] Staging environment identical to production

#### Task 13.2: Release pipeline `[OPS · M]`
- [ ] CI builds images, pushes to a registry, deploys to staging on merge, to production on tag
- [ ] Smoke tests (`tests/e2e`) run against staging; rollback command documented

#### Task 13.3: Monitoring `[OPS+PY · S]`
- [ ] Uptime check on `/`, `/api/v1/calculator/estimate`, `/api/v1/integrations/catalogue`
- [ ] Error tracking (Sentry or similar) for PHP and Python
- [ ] Alerts: 5xx rate, lead volume drop to zero, disk, certificate expiry

#### Task 13.4: Launch checklist `[ALL · S]`
- [ ] Claims register clean - [ ] logos cleared - [ ] consent banner live - [ ] backups verified - [ ] 301s from the old site - [ ] analytics receiving events - [ ] on-call named for week one

#### Task 13.5: First experiments `[MK · ongoing]`
- [ ] Test 1: hero CTA wording; Test 2: calculator default scenario; Test 3: which CTA is emphasised after the sequence
- [ ] One change at a time, two full business cycles, decide on the lead rate (not clicks)

---

# Appendix A: Variable inventory (what to keep, where, who reads it)

| Variable | Defined in | Read by | Purpose | Example |
|---|---|---|---|---|
| `ENV`, `LOG_LEVEL` | `.env` | all services | environment name, verbosity | `dev`, `INFO` |
| `HMAC_SECRET` | `.env` | services (`weam_common`) | verify signed requests | 32+ random chars |
| `WEAM_HMAC_SECRET` | `.env` / WP settings | plugin proxy | sign requests, must equal `HMAC_SECRET` | same value |
| `INTERNAL_API_KEY` | `.env` | lead, notify, admin routes | service-to-service auth | 32+ random chars |
| `WEAM_GATEWAY_URL` | `.env` / WP settings | plugin proxy | server-side base URL | `http://gateway` |
| `WP_DB_*`, `WP_DB_ROOT_PASSWORD` | `.env` | WordPress, MySQL | WordPress database | |
| `WP_SITE_URL`, `WP_ADMIN_*` | `.env` | `wpcli` bootstrap | first install | `http://localhost:8080` |
| `POSTGRES_USER/PASSWORD` | `.env` | Postgres | service database | |
| `LEAD_DATABASE_URL` | `.env` | lead | SQLAlchemy URL | `postgresql+psycopg://weam:***@postgres:5432/lead` |
| `LEAD_NOTIFY_URL` | `.env` | lead | where to send notices | `http://notify:8000` |
| `CALC_*` (4) | `.env` | calculator | assumptions | see Task 5.1 |
| `INTEGRATIONS_DATA_FILE` | optional | integrations | alternate catalogue path | |
| `RECON_DEFAULT_TOLERANCE_PCT` | optional | reconciliation | default tolerance | `1.0` |
| `ASSISTANT_ANTHROPIC_API_KEY`, `ASSISTANT_MODEL` | `.env` | assistant | live mode | empty = demo |
| `NOTIFY_*` | `.env` | notify | email, Slack | |
| `WEAM_BOOKING_URL` (new) | `.env` / WP settings | theme | scheduling embed | |
| `GA_MEASUREMENT_ID` (new) | WP settings | theme | analytics | |
| `GATEWAY_URL` | shell | `tests/e2e` | smoke test target | `http://localhost:8080` |

# Appendix B: Release checklist

- [ ] `scripts/test.ps1` green; `ruff` clean; PHP lint clean
- [ ] `tests/e2e` green on staging
- [ ] No `change-me`, no demo keys, no Mailhog in production
- [ ] Claims register: all launch-scope rows verified or labelled
- [ ] Logos: permission sheet complete; footer disclaimer live
- [ ] Hero: five stages verified, no replay, reduced motion verified
- [ ] Two CTAs only on every page (search the DOM for `data-cta` values: only `book` and `pilot`)
- [ ] Lighthouse and accessibility scores recorded
- [ ] Backups restored once
- [ ] Rollback rehearsed

# Appendix C: Risks

| Risk | Likelihood | Effect | Mitigation |
|---|---|---|---|
| Logo permissions refused | medium | tiles show names instead of logos | design works with names; swap vendor; use generic icons |
| Claims not substantiated | high | credibility loss | claims register gate (Task 3.1) |
| Connector "live" before it is | medium | trust damage | automated test + `verified` flag |
| Docker on Windows file permissions | medium | slow first run | use WSL2 file system for the repo |
| AI answer invents a number | low (demo data only) | embarrassment | guardrails + evaluation + citations |
| Spam on forms | medium | noisy inbox | honeypot, rate limit, captcha if needed |
| Scope creep into the product | high | site never ships | product features stay as labelled demos |
