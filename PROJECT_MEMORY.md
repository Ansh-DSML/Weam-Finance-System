# PROJECT MEMORY: Weam Finance Platform

> Living log of everything understood, decided, built, tested and stress-tested.
> Update this file after **every** task. Newest information goes in the task table (section 6) and the task log (section 7).
> Started: 2026-12-11. Owner: Ansh (ansh@weam.ai).

---

## 1. Ground rules given by the owner (do not forget)

1. **No Docker. Ever.** Docker Desktop crashes the laptop. Use lightweight alternatives (portable PHP, nginx for Windows, SQLite) kept **outside** the repo in `C:\Users\ansh\weam-tools\`.
2. No other heavy work (no VMs, no WSL2, no huge installs). Load tests are modest and in-process.
3. Work the plan in `docs/EXECUTION_PLAN.md` task by task, in order.
4. After each task: (a) write QA-style tests, (b) run them, fix until green, (c) stress-think as a system design engineer: "100,000 users open the site, does it still work?", (d) update this file, (e) next task.
5. Architecture to follow: **WordPress (theme + plugin) for pages, six small FastAPI microservices behind one nginx gateway on one origin** (`/` = WordPress, `/api/v1/<service>/` = service). See `docs/ARCHITECTURE.md`, ADR 0001.
6. Only two CTAs exist on the site: **Book a call** and **Request a pilot** (`data-cta="book"|"pilot"`).
7. Never claim certifications, unverified numbers, unlicensed logos or "live" connectors that are not live (`docs/CLAIMS_REGISTER.md`).

## 2. Environment (activated)

| Item | Value |
|---|---|
| OS / shell | Windows 11, PowerShell (+ Git Bash) |
| Project root | `C:\Users\ansh\OneDrive\Desktop\weam-finance-platform` (inside OneDrive: keep heavy folders such as WordPress core and `node_modules` OUT of it) |
| Python venv | `.venv` (Python 3.14.7). Activate: `.\.venv\Scripts\Activate.ps1` |
| Run tests | `.\.venv\Scripts\python.exe -m pytest` (or `scripts\test.ps1`) |
| Lint | `.\.venv\Scripts\ruff.exe check services scripts tests` |
| Node | v26 available (used for JS tests) |
| PHP / nginx / WordPress / wp-cli | portable copies in `C:\Users\ansh\weam-tools\` (outside OneDrive). See section 2b |
| Docker | present on the machine but **forbidden** |

Baseline at start: `27 passed, 3 skipped`, ruff clean.

### 2b. No-Docker toolchain (installed 2026-12-11, all checksum-verified)

| Tool | Version | Location (`%USERPROFILE%\weam-tools`) | Source |
|---|---|---|---|
| PHP (NTS x64, matches Docker's 8.3) | 8.3.37 | `php\` (php.ini edited: curl, mbstring, openssl, pdo_sqlite, gd, intl, zip, opcache) | windows.php.net |
| nginx for Windows | 1.30.9 | `nginx\` | nginx.org |
| WordPress (latest 6.x, as the Docker tag `6`) | 6.9.12 | `wp\` (core + SQLite drop-in `wp-content\db.php` + plugin `sqlite-database-integration`) | wordpress.org |
| WP-CLI | phar | `wp-cli.phar` | github wp-cli/builds |
| Runtime data | | `run\` (logs, pids, nginx conf, caches), `data\lead.db` | |

* The repo theme, plugin and mu-plugins are **junctions** inside `wp\wp-content` pointing at `wordpress\wp-content` in the repo: edit in the repo, see it live.
* Commands (PowerShell): `.\scripts\local-stack.ps1 setup | up | reload | down | status`. Flags: `up --no-limits` (load tests from one IP), `--no-cache` (template development), `--php-workers N`.
* Site `http://localhost:8080` (use `localhost`, not `127.0.0.1`: WordPress redirects to its configured URL). Mail viewer `http://127.0.0.1:8025/messages`. Admin password is `WP_ADMIN_PASSWORD` in `.env`.
* Gotchas learned: PowerShell 5.1 `Set-Content -Encoding utf8` writes a **BOM** that breaks PHP headers and WP-CLI output (use .NET `UTF8Encoding($false)`); mypy's SQLite cache is corrupted by OneDrive (`sqlite_cache = false` set); WP guesses siteurl from the folder name (pinned `WP_HOME`/`WP_SITEURL`).
* Browser checks without extra installs: `chrome.exe --headless=new --screenshot=... --window-size=1440,900 http://localhost:8080/`, then Read the PNG.

## 3. Libraries (what each is for)

| Library | Version | Role |
|---|---|---|
| fastapi / starlette / uvicorn | 0.166 / 1.10 / 0.56 | HTTP framework and ASGI server for every microservice |
| pydantic / pydantic-settings / email-validator | 2.14 / 2.16 / 2.4 | Validation (request bounds) and env-driven settings |
| sqlalchemy / alembic / psycopg | 2.1 / 1.20 / 3.3 | Lead service ORM, migrations, Postgres driver |
| httpx | 0.29 | lead -> notify calls, Slack post, tests' TestClient transport |
| pandas / rapidfuzz | 3.1 / 3.14 | reconciliation CSV parsing, fuzzy unit-name matching |
| jinja2 / tenacity | 3.1 / 9.2 | email templates, retries |
| anthropic | 2.19 | optional live mode of the assistant |
| pytest / pytest-cov / ruff / mypy | 9.2 / 7.1 / 0.17 / 2.4 | tests, coverage, lint, types |
| WordPress theme `weam` + plugin `weam-core` + mu-plugin `weam-hardening` | | front end, content, shortcodes, signed proxy, schema |

## 4. Architecture in one screen

```
Browser -> nginx gateway (one origin)
  /                       -> WordPress (PHP-FPM) + MySQL        pages, theme, plugin
  /api/v1/leads/          -> lead service (8001) -> Postgres     forms + events
  /api/v1/calculator/     -> calculator service (8002)           pure maths
  /api/v1/integrations/   -> integrations service (8003)         JSON catalogue
  /api/v1/reconciliation/ -> reconciliation service (8004)       3-way match
  /api/v1/assistant/      -> assistant service (8005)            "Ask Weam"
  (internal only)         -> notify service (8006)               email, Slack
```
Shared package: `services/common/weam_common` (settings base, app factory, logging, db, security).
Rule: a service reads another service's data only via its API. WordPress holds no business logic.

## 5. File map (short)

See `docs/FILE_GUIDE.md` (authoritative, every file) and `docs/ENV_VARIABLES.md` (every variable).
Every code file starts with a `FILE / DOES / HOLDS` header. Keep that convention and keep FILE_GUIDE and ENV_VARIABLES updated in the same change.

## 6. Task status board

Legend: DONE = built and tested. PARTIAL = built, remaining part needs a human. HUMAN = cannot be done by code alone.

| Task | Status | Tests | Notes |
|---|---|---|---|
| 0.1 Environment | DONE | `tests/qa/test_environment.py`, `test_repo_conventions.py` | venv active, mypy clean, guards for headers/FILE_GUIDE/ENV docs |
| 0.2 Git, branches, CI | DONE (remote + branch protection = HUMAN) | `tests/qa/test_governance.py` | local repo, CODEOWNERS (placeholder teams), PR template, CI: ruff, mypy, pytest, php -l, node check |
| 0.3 Secrets and `.env` | DONE | `tests/qa/test_secrets.py`, `services/common/tests/test_common_config.py` | `gen_env.py`, `check_env.py`, prod fail-fast, `.env` generated locally (git-ignored) |
| 0.4 Stack (no Docker) | DONE (Docker variant untested by design) | `tests/qa/test_local_stack.py`, `test_loadtest_tool.py`, `tests/e2e/*` (13 live) | nginx+PHP+WP/SQLite+6 services+mail sink, page cache, rate-limit zones |
| 6.1 Honest catalogue | PARTIAL (HUMAN: which connectors are live, with production proof) | `services/integrations/tests/test_integrations.py` (26), `tests/qa/test_integrations_wall.py` | all 34 stay `planned` (no evidence exists); rules enforced in code; wall says "No connectors are live yet. 34 are on request."; `docs/INTEGRATION_STATUS.md` generated |
| 6.2 Wall and connector pages | DONE for the mechanism (no live connector yet, so no real page exists; HUMAN: page text, screenshots, setup times per connector) | `test_integrations_wall.py` (28 incl. fixtures for live/beta, 5 ways of not being verified, service down) | server-rendered wall, `single-weam_integration.php`, SoftwareApplication + BreadcrumbList, 404 rule, link only when live and page exists |
| 7.1 Product page template | DONE (HUMAN: product sign-off on every capability line, claims row 26) | `tests/qa/test_product_pages.py` (55: static, anatomy of all six, content edits, emptied field, unfinished card, breadcrumbs, cache, 4 widths) | `single-weam_module.php` (sandbox or demo table, before / with Weam, feature matrix with the size filter, sticky bar), content from the `weam_module` post with defaults in `inc/product-data.php`, editor meta box, `/platform/` overview, BreadcrumbList |
| 7.2 Royalty sandbox | DONE (HUMAN: screen-reader listen-through) | same file: reference example $6,550 / 5.24% / $393.00 in a real browser, edits, bad input, late answers, failures, reset, csv drop, phone sticky bar | `sandbox.js`, hardened reconciliation service (500 units, 200 KB, 413/422), gateway `sandbox` zone + cached sample, demo-only csv with a "do not upload real data" notice |
| 7.3 Other five product pages | DONE (HUMAN: the demo figures and capability lines are ours, claims rows 25-27) | same file (six pages, tables equal the card figures, labelled demo) | each page has a labelled demo table, four before / with pairs, a size-tagged matrix; all six linked from the home and `/platform/` cards |
| 8.1 Widget | DONE (switched OFF by default; HUMAN: switch it on after 8.3, screen-reader listen-through) | `tests/qa/test_assistant_widget.py` (34: static, gateway limits, 15 live Chrome journeys at 4 widths) | `template-parts/section-assistant.php` + `assistant.js` on the AI CFO page only, six suggested questions, citations under each answer, "Demo data. Not your numbers.", `enable_assistant` switch, no storage, analytics carry intent/mode only |
| 8.2 Guardrails and evaluation | DONE | `services/assistant/tests` (166: 50-question set + 10 open questions, guardrail tricks, false positives, ReDoS, fuzz), `scripts/assistant_eval.py` (60 questions through the gateway: PASS) | intent rules answer from the same engine as the sandbox; 25 in scope answered with figures, 15 off topic and 10 injections refused briefly; nginx `assistant` zone 20r/m burst 5 + 8 KB body |
| 8.3 Live model mode | PARTIAL (mechanism DONE and tested with a fake model; HUMAN: API key, provider spend cap + alert, one real `assistant_eval.py --live` run) | `test_live_mode.py` (grounding rejections, fallbacks, cache, daily cap, concurrency with 200 threads, breaker, SDK request) | model only for in-scope questions no rule answers; output shown only if every figure/unit is in the dataset; 8 s timeout, 6 in flight, 2000 calls/day, cache 1 h, breaker 3 failures/60 s |
| 9.1 Build pages | DONE (HUMAN: legal review of privacy/terms, entity name + contact email + address, team list, first customer permission, product sign-off on the security lines; claims rows 29-32) | `tests/qa/test_inner_pages.py` (31: unique title and description on all 11 pages + 6 cards, one h1 each, claim and duration guards, retention numbers match settings, case-study gate with 4 states, overrides escaped, contact block only when set, comparison table headers) | `inc/page-data.php` (text + menus), plugin `class-weam-seo.php` (title, description, noindex for the empty list), `page.php`, `archive/single-weam_case_study.php`, `docs/PAGE_BRIEFS.md` |
| 9.2 Navigation | DONE (HUMAN: build the real menus in Appearance > Menus if wanted; defaults work) | same file: primary menu order, footer links, no orphan pages (two kinds of place), no broken internal link, phone Menu (44 px links, keyboard Enter, hidden on desktop and on the landing hero), no sideways scroll at 320/390/1280 | `register_nav_menus` primary + footer; an assigned WordPress menu wins over the defaults; `details` phone menu with no script |
| 10.1 Technical SEO | DONE (HUMAN: real Search Console baseline, Core Web Vitals field data in Phase 12; all live files re-run green) | `tests/qa/test_seo.py` (64: canonical, robots, sitemap trimming, 301 map, 404 + noindex, Open Graph and Twitter tags, picture 1200x630, escaping), `scripts/seo_audit.py` (17 pages 100/100, 6/6 site checks) | `Weam_SEO::head()`, `Weam_Discovery` (robots, sitemap trimming), nginx `$weam_redirect` 301 map, `404.php`, `assets/img/og-default.png` + `favicon.svg` (`scripts/make_og_image.py`), `docs/SEO_BASELINE.md`; product descriptions trimmed by `weam_snippet()`; hero layout shift 0.107 -> <=0.0016 |
| 10.2 Structured data | DONE | same file: JSON-LD parses, one of each type, no price/rating/review/offers, `</script>` cannot break out | `class-weam-schema.php`: Organization (contact point only if set), WebSite, BreadcrumbList, SoftwareApplication on /platform/ + each card, FAQPage kept |
| 10.3 GEO / AI search | DONE (HUMAN: AI crawler policy decision, default allow; product page ledes of 40-60 words are PARTIAL, editor-owned) | same file: `/llms.txt` (plain text, only public pages, no unverified connectors or unapproved stories), robots groups per policy, answer-first intros 40-60 words on 7 pages, FAQ "What is Weam?" first | `Weam_Discovery::llms()` via rewrite rule, Settings `ai_crawlers`, `answer` field in `weam_page_data()` |
| 10.4 Analytics and consent | DONE (HUMAN: analytics vendor + `GA_MEASUREMENT_ID`, legal review of banner wording per region, real baseline numbers after launch) | `tests/qa/test_consent.py` (21: nothing sent before accept, decline = accept in weight, GPC, reopen, 4 regions UK/FR/CA/US behave identically, Escape, keyboard), `test_hero.py` Node tests (nothing sent unset/denied), `services/lead/tests/test_report.py` (6) | `consent.js`, rewritten `tracking.js`, `analytics.js` (GA4 only if id valid AND accepted), banner in `footer.php`, `GET /admin/report` + `scripts/analytics_report.py` (hero completion, CTA split, form completion, calculator use), claims rows 33-34 |
| 11.1 Platform hardening | PARTIAL (code DONE and tested; HUMAN: two-factor plugin chosen and enforced, admin address list, real-proxy `set_real_ip_from` = LAUNCH BLOCKER, production TLS, full restore drill on production dumps, encrypted off-site backup storage) | `tests/qa/test_security.py` (44: headers on 10 route kinds, HSTS only over https, CSP in 3 modes + GA/booking hosts + hostile values, signed-in editor skips it, Chrome crawl of 18 pages = 0 violations with a control, whole-site journey, sign-in flood, private user names, blocked internal routes, plugin list), `tests/qa/test_backup.py` (17 incl. a drill on the real local database) | `class-weam-security.php` (policy, modes, `WEAM_CSP_MODE`), JSON config block + `config.js` (no inline script), WordPress inline styles/speculation rules removed, `weam-headers.conf` (Permissions-Policy, COOP, HSTS), login limit + admin allow-list hook + `/csp-report` + lead admin block in nginx, `weam-hardening.php` (user names, one login message, no app passwords, minor auto-updates, FORCE_SSL_ADMIN in production), `scripts/backup.py`, `docs/SECURITY.md` |
| 11.2 Application security | DONE (pip-audit: no known vulnerabilities today; Dependabot and secrets scan run on GitHub = HUMAN to enable the repository setting) | `test_scan_secrets.py` (29), `test_input_bounds.py` (18: 11 model reviews + live hostile bodies on 7 routes), `test_security.py` (CI and Dependabot files) | `scripts/scan_secrets.py` (13 credential shapes + the real `.env` values), CI `security` job, `.github/dependabot.yml`, bounds added to `LeadIn.website`, `EventIn.ts`, `LeadNotice`, `MatchRequest.units`, `CsvRequest.csv_text` |
| 11.3 Privacy and claims | PARTIAL (HUMAN: legal review; name the processors; the provider contract for "not used to train models" = S7 unverified; owners named for S1-S13) | `test_security.py` (privacy notice lists data, retention = code values, every processor kind, what the AI provider receives; every sentence on `/security/` has a row with owner, evidence file and status) | privacy "Who handles it" list, claims register table S1-S13, row 30 updated, `docs/SECURITY.md` section 7 |
| 12.1 Functional QA | PARTIAL (HUMAN: Firefox, Safari, iOS Safari, Android Chrome with the script in `docs/QA_MATRIX.md` section 4; the wall with a REAL service killed belongs to 12.4) | `test_forms.py` +2 (real offline, both forms); the same five journey files run in Edge: forms 41, calculator 33, wall 28, hero 31, product pages 55 = 188 green | `Page.offline()` in the probe (CDP `Network.emulateNetworkConditions`), `WEAM_CHROME` selects Edge, `docs/QA_MATRIX.md` (browser table, test map, manual script, release checklist) |
| 5.1 Validate assumptions | PARTIAL (HUMAN: a real data point per assumption, finance/delivery sign-off, approve the disclaimer) | `services/calculator/tests/test_calculator.py` (properties over 400 inputs, range, rounding), `test_content.py` (default scenario = headline number) | decision made: show a range (1-3% leakage, 50-85% automation); settings validated at start-up; `docs/CALCULATOR_ASSUMPTIONS.md`, claims rows 22-24 |
| 5.2 Calculator UX | DONE (HUMAN: screen-reader listen-through; A/B of defaults waits for traffic) | `tests/qa/test_calculator_ui.py` (33: static, gateway cache, 20 live Chrome journeys at 4 widths) | formatted values, keyboard, working shown, suggested button follows result, `?locations=` on both CTAs, `calc_used` once per burst, scenario kept in `#calc=` hash |
| 4.1 Pages and forms | DONE (HUMAN: NVDA/VoiceOver, real phones) | `tests/qa/test_forms.py` (live Chrome: keyboard order, empty/server/network errors, double click, prefill, calculator hand-over, UTM, tap/contrast at 3 widths) | per-field errors, summary + focus, thank-you panel in place, `?locations=`/`?stack=`, privacy line, booking embed when `WEAM_BOOKING_URL` is https |
| 4.2 Database + migrations | DONE (Postgres in CI = workflow written, runs on GitHub) | `services/lead/tests/test_migrations.py` (11, 8 on real Postgres 16), `test_leads_v2.py` (retention) | Alembic 0001, drift test, prod refuses un-migrated DB, indexes, retention + erase CLI, `local_stack.py up --postgres` |
| 4.3 Notifications, CRM, calendar | PARTIAL (HUMAN: provider account + SPF/DKIM/DMARC, Slack webhook, HubSpot token, booking URL, first real lead check) | `services/notify/tests` (15), `services/lead/tests/test_leads_v2.py`, `test_forms.py` (10-second path) | routing by tier, Reply-To, parallel channels, HubSpot upsert (tested against a simulated API), outbox with retry, circuit breaker, spike alert |
| 4.4 Signed proxy | DONE | `test_forms.py` (PHP vs Python HMAC, live proxy), `test_leads_v2.py` (6 rejection cases) | decision: keep and enforce; fails closed without a secret |
| 4.5 Abuse protection | DONE (Turnstile only if spam appears) | `test_forms.py` (50-post burst, WordPress route burst) | nginx forms limit on both routes, dedupe, honeypot, header-injection and Slack-markup safety |
| 3.1 Copy and claims sign-off | PARTIAL (HUMAN: decide each claim, legal read) | `test_content.py` (forbidden claims, register vs copy, gate) | `scripts/check_claims.py --launch` blocks on 11 open claims |
| 3.2 Section polish | DONE except HUMAN items (pilot durations, Trust proof screenshots; card links wait for Phase 7 product pages) | `test_content.py` (tabs, FAQ JSON-LD, leak strip vs calculator) | `tiers.js`, `/solutions/`, footnote on cards |
| 3.3 Content in WordPress | DONE | `test_content.py` (WP-CLI edit tests, fallback, escaping) | cards + FAQ editable in wp-admin, defaults as fallback, idempotent seed |
| 2.1 Visual parity + logos in tiles | PARTIAL (HUMAN: design approval of screenshots; needs real logos) | `tests/qa/test_hero.py` scene-data tests | 24 tiles validated in code; logo fallback automatic |
| 2.2 Behaviour + accessibility | DONE (HUMAN: NVDA/VoiceOver listen-through) | `test_hero.py` (timings, no replay, reduced motion, SR markup, keyboard) | announcer, focus hand-over, subtitle size |
| 2.3 Mobile and tablet | DONE (HUMAN: real iPhone + Android) | `test_hero.py` 7 widths + 390x844 fold test | fixed home page sideways scroll on phones |
| 2.4 Hero events | DONE | `test_hero.py` (Node + end-to-end funnel), `services/lead/tests/test_events.py` (15) | sid, allow-list, buffered batch writer, funnel report |
| 1.3 Component pass | DONE (design sign-off in the PR = HUMAN) | `tests/qa/test_components.py` (48: 21 static, 27 live Chrome) | focus/hover/skip link, surface-aware CTAs, 44 px targets, `/style-guide/` draft, AA contrast audit at 3 widths |
| 1.2 Logos | PARTIAL (HUMAN: permissions, 33 files, Weam master logo, legal sign-off) | `tests/qa/test_logos.py` (32: 29 offline, 3 live) | pipeline, register, SVG safety + sandbox, footer line, wall fix all DONE |
| 1.1 Self-hosted fonts | DONE | `tests/qa/test_fonts.py` (8 static + 3 live Chrome) | Anton + Montserrat woff2 in theme, no Google request, preload, mtime cache-busting |

## 7. Task log

### Task 0.1 Environment
Activated `.venv` (Python 3.14.7). Baseline 27 passed/3 skipped. Added `tests/qa/` guard tests: interpreter, every `requirements.txt` pin installed, every service builds and answers `/health`, `FILE/DOES/HOLDS` header on every code file, every file in `FILE_GUIDE.md`, every setting in `ENV_VARIABLES.md`. They immediately found drift: 12 theme templates without headers, undocumented `ASSISTANT_MAX_TOKENS`, grouped `NOTIFY_SMTP_*`. Fixed. Fixed 22 mypy errors (assistant, reconciliation, integrations) and set `sqlite_cache=false`.

### Task 0.2 Git, CI
`git init -b main`, baseline commit, `.gitattributes`. `.github/CODEOWNERS`, PR template, `docs/CONTRIBUTING.md` (branch prefixes feat/fix/content/chore). CI now: ruff (services, scripts, tests), mypy, pytest, `php -l`, `node --check`. Human left: create remote, protect `main`, replace placeholder teams.

### Task 0.3 Secrets
`scripts/gen_env.py` (strong secrets, keeps `HMAC_SECRET = WEAM_HMAC_SECRET` and DB-URL password = `POSTGRES_PASSWORD`, never prints values), `scripts/check_env.py` (+`--production`). `weam_common.config`: root `.env` found from any cwd, `WEAM_ENV_FILE` override (root `conftest.py` sets it empty so tests are hermetic), services refuse to start in prod/production/staging with default or <24-char secrets (RuntimeError, no values in message). Security fix: non-ASCII `X-Internal-Key` caused a 500 (`compare_digest` TypeError); now 401.

### Task 0.4 Stack without Docker
Built `scripts/local_stack.py` (+ `.ps1`), `scripts/smtp_sink.py` (Mailhog replacement), `infra/nginx/local.conf`, and refactored nginx into shared snippets used by BOTH Docker and local (`weam-http`, `weam-server`, `weam-proxy`, `weam-headers`, `weam-php`). `bootstrap.sh` now takes `WP_PATH` and works on SQLite. Verified: home page renders in real Chrome (24 tiles, both CTAs), lead -> notify -> mail in seconds, 13 live e2e tests pass.
Stress (see `docs/STRESS_TESTS.md`): 100,000 virtual users on the calculator in-process = 0 errors; home page cache hit ratio 100%; uncached WordPress = 51 req/s (so the page cache is mandatory). Bugs found and fixed: lead service crashed under concurrent writes (shared SQLite connection), beacons throttled by the form rate limit, duplicated security headers, `xmlrpc.php` reachable. Open for later tasks: batch event writes (2.4), cacheable calculator (5), catalogue ETag (6.1), real client IP behind CDN (13.1).


### Task 1.1 Self-hosted fonts
Downloaded Anton 400 and Montserrat 400-800 woff2 (Latin subset, 18-19 KB each) plus both OFL licences into `assets/fonts/`. `tokens.css` now holds the `@font-face` rules (`font-display: swap`); `inc/enqueue.php` no longer links Google Fonts, preloads Anton (hero title = LCP) and versions every theme asset by file mtime (needed because assets are served `immutable` for 30 days). New `scripts/browser_probe.py` drives headless Chrome through the DevTools protocol (no installs): network hosts, console errors, loaded fonts, LCP, CLS, overflow; reused by the next tasks' live tests. Verified in Chrome: only our own origin contacted, Anton and all Montserrat weights `loaded`, CLS 0, LCP 400-560 ms on the cached local stack. Known gaps owned by later tasks: logo SVGs 404 (Task 1.2, HUMAN permissions), favicon 404 (Task 10.1) - filtered explicitly in the test, so any NEW 404 still fails it.
Stress: see `docs/STRESS_TESTS.md` Task 1.1. Key finding: removing Google Fonts moves about 110 KB per first visit onto our egress, so a CDN is mandatory at 100,000 visitors (about 13.5 GB). 0 errors over 20,000 static requests via the gateway.


### Task 1.2 Logos (PARTIAL: needs humans)
Not done by design: collecting vendor logos (needs each vendor's permission; the plan forbids scraping logo sites), `logos/company/weam.svg` (the real master file), legal sign-off. Next human step: open `docs/LOGO_PERMISSIONS.csv`, work down the 24 hero rows first, put approved files in `logos/tools/<file>.svg`, set `status=approved` plus source URL, rule, date, approver, run `scripts\sync-logos.ps1` then `python scripts\check_logos.py` (must print `ok` for permission, safety, sync).
Built: `docs/LOGO_PERMISSIONS.csv` (33 vendors + Weam, all `not_started`); `scripts/check_logos.py` audits missing files, permission rows, SVG safety, theme sync; footer trademark line (exact wording from the plan, in `footer.php` + CSS); `logo-helper.php` scans the folder once per request; `enqueue.php` exposes the existing-file map as `WEAM.logos`; `integrations.js` fixed to use the catalogue `logo` field and to request only files that exist; nginx sandboxes all SVGs with a CSP. Bugs found: wall used `slug` not `logo` (QuickBooks never matched), 34 wasted 404 requests per visit. Verified in Chrome with a throw-away grey placeholder: tile and both QuickBooks wall entries picked it up, one request, file removed again. Stress detail in `docs/STRESS_TESTS.md`.


### Task 1.3 Component pass
Added: focus ring per surface (wine / butter on dark), skip link, hover/active states for buttons, switch, wall pills, FAQ, form fields, linked cards; three contrast-checked hover tokens (`--butter-light`, `--coral-dark`, `--wine-soft`); CTA colours now follow the surface automatically (`:is(.sec--white, .panel, .card ...)`); nav links 19 px bold (white on coral is only legal as large text); outline button switches to butter ink on dark surfaces; 44 px tap targets; draft `/style-guide/` (template `template-style-guide.php`, created as a **draft** by `bootstrap.sh`, noindex, editors only; every component class in CSS must have a specimen or a test fails). `bootstrap.sh` also deletes WordPress's public "Sample Page" and "Hello world".
`browser_probe.py` grew in-page audits: WCAG contrast of every text node against the real background (reports unknown for images/gradients, has a negative-control test), tap targets, Tab walking with focus-ring detection, hover state capture, admin cookies (`qa_helpers.wp_admin_cookies`, uses `.env` admin login).
Gateway findings while stress-thinking this task (details in `docs/STRESS_TESTS.md`): WordPress sends no-cache on anonymous 404s so the gateway never cached them (a dead link or scanner = a PHP render per hit) -> `fastcgi_ignore_headers Cache-Control Expires` (never Set-Cookie) + 404 cached 10 s; new per-address `pages` limit (30 r/s, burst 60): 400-request flood = 308 throttled, home still 200; Cache-Control is now status-aware (errors `no-store`). `docs/CAPACITY_PLAN.md` written: includes the **real-client-IP launch blocker** (all per-IP limits see the CDN's address unless `set_real_ip_from` is configured, Task 13.1).


### Phase 2 Hero v2 (Tasks 2.1-2.4)
Real-browser tests of the whole hero (`tests/qa/test_hero.py`, 29 tests): scene geometry from `hero-data.php`, five stage timings, no replay, reduced motion, screen-reader semantics, keyboard-only run, seven viewport widths, the 390x844 fold, `tracking.js` under Node (blocked storage and missing `sendBeacon` too), and an end-to-end run hero -> connect -> CTA -> form -> lead read back through the funnel report.
Fixes: **home page scrolled sideways on phones** (inline `grid-template-columns` in `section-trust.php` beat the media query; the old overflow check missed it because Chrome grows `innerWidth` on phones; now compares with device width), subtitle >= 19 px, announcer region instead of a ticking live counter, focus hand-over, illustration `aria-hidden`. Lead service: events now have an anonymous `sid`, an allow-list of names, a bounded in-memory buffer with a background batch writer (no request waits on the database; 945 req/s per core, max 421 ms, 0 loss under test), `GET /api/v1/leads/admin/funnel` and `/admin/event-stats`; `create_app` gained an optional `lifespan`. New settings `LEAD_EVENTS_FLUSH_SECONDS`, `LEAD_EVENTS_BATCH_SIZE`, `LEAD_EVENTS_BUFFER_MAX` (optional). **Existing dev databases need the `sid` column**: delete `~/weam-tools/data/lead.db` (Alembic arrives in Task 4.2). Not done: Lighthouse score (Task 12.2), real devices, side-by-side design review, SR listen-through (all HUMAN, listed in `docs/HERO_V2_SPEC.md`).


### Phase 3 Home content (Tasks 3.1-3.3)
`tests/qa/test_content.py` (37 tests). Nav bugs fixed (header `/platform/`, `/integrations/` redirected and `/solutions/` was 404): real page slugs created by `bootstrap.sh` (old `-page` slugs migrated, gateway 301s from the old URLs), new Solutions template. Command cards and FAQ are now `weam_module` / `weam_faq` posts (meta box for KPI, modules, bullets, link; nonce + capability checks) read with `get_posts`, falling back to arrays in `inc/content-data.php`; `weam_seed_content()` (run by bootstrap) creates missing posts and never overwrites. CPT rewrite: no archive on `/platform/` and `/integrations/`, FAQ private. Tier switcher moved out of an inline script into `tiers.js` (WAI-ARIA tabs, `?size=small|large`, follows the calculator slider until the visitor chooses). Claims: rows 20-21 added, footnote under the cards, `scripts/check_claims.py` launch gate. WP-CLI tests call `php wp-cli.phar` directly (never `wp.cmd`: cmd.exe mangles `<`, `>` and newlines in arguments). IDs of seeded posts change when tests delete and re-seed them: always look them up by `--name`.


### Phase 4 Lead capture (Tasks 4.1-4.5), details in `docs/LEAD_PIPELINE.md`
* **Real PostgreSQL without Docker**: `pip install pixeltable-pgserver` (30 MB wheel, in `requirements.txt`). `python scripts/local_stack.py up --postgres` starts it (data in `~/weam-tools/data/pg`, database `lead`, Alembic applied); `down` stops it. Migration tests start a throw-away server in a temp dir. Note: `postgres` is the default database, the tables are in `lead`.
* Lead service: `weam_common/validation.py` (422 with `errors{field}`), cleaning validators, 10-minute duplicate window, `outbox.py` (Dispatcher with 4 worker threads, sweep, SpikeGuard), `notify_client.Breaker`, `retention.py`, `migrate.py`, `migrations/`. New columns: `notify_status`, `notify_result`, `notify_attempts`. Existing dev databases need `alembic upgrade head` or deleting `lead.db`.
* Notify service: routing by tier (`NOTIFY_TEAM_EMAIL_SMB/ENTERPRISE`), parallel channels, `channels` retry filter, HubSpot upsert (`crm.py`), `/internal/alert`, fixed EHLO name (the DNS lookup cost 0.85 s per email), header/Slack escaping.
* WordPress: `form-lead.php` + `forms.js` rewritten (per-field errors, summary, success panel), `weam_booking_url()`, tracking.js remembers UTM and the clicked CTA for the session (`source_path` = `/#calculator` style), calculator CTAs carry `?locations=`, proxy signs raw body bytes and refuses an empty secret, nginx gives `/wp-json/weam/v1/lead/` the forms limit.
* Test infrastructure: each live API test uses its own loopback source address (`127.0.0.N`) so per-IP limits never cross-contaminate; the probe's Enter key is now a full keyDown (buttons activate); mail sink records `reply_to` and header names; loadtest `lead` scenario uses a per-run salt (same seed would be collapsed by the duplicate window).
* Regressions found and fixed on the way: a CSS replace in Phase 3 broke `.sec--coral .sec__lead` (contrast failure on the home page); old e2e tests assumed `-page` URLs and a fixed email.
* Phase 11 reminder: block `/api/v1/leads/admin/*` at the gateway (internal key protects it today); CSP `frame-src` for the booking host; privacy text must state the retention periods.
* Latest full live run: 591 passed + e2e fixes verified (1 failure at the time was the old `-page` test, fixed).


### Phase 5 Calculator (Tasks 5.1-5.2), details in `docs/CALCULATOR_ASSUMPTIONS.md`
* Service: `logic.py` returns expected/low/high leakage and hours plus `formula` (six readable steps built from the same numbers); GET `/estimate` (cacheable, `Cache-Control: public, max-age=600`) next to POST; settings `CALC_UNDERSTATEMENT_LOW/HIGH_PCT`, `CALC_AUTOMATION_SHARE_LOW/HIGH` (start-up check low <= expected <= high). `friendly_errors` also handles query-parameter errors.
* Gateway: `location = /api/v1/calculator/estimate` caches GET answers 10 minutes keyed on the four inputs only; **page cache key is now the path only** (no query string) with WordPress's own query parameters bypassing the cache; `$weam_no_store_redirect` keeps redirects with a query string out of the cache.
* Page: `section-calculator.php` prints the default scenario's numbers server-side (a test fails if they differ from the service), `calculator.js` (lazy first request, numbered requests so stale answers are dropped, failure message, hash persistence, aria-valuetext, polite announcement, `calc_used`), style-guide specimen extended.
* Decision: the scenario is stored in the URL **hash** not the query string (plan said query string): hash is never sent to the server and cannot fragment a CDN's page cache.
* Lead service: new `/admin/event-counts` (events and distinct sessions per name). Load test `calculator` journey is now GET (50% default scenario); `calculator_post` keeps the old behaviour.
* Test lessons: a probe browser can only hold one page per `Browser()` (second page's load event never fires: use one Browser per page); navigating to the same URL + hash is a fragment jump (go to `about:blank` first); form prefill after a click-through needs `wait_for`, not a fixed sleep; tests that count `<details>` must look inside `#faq`.
* HUMAN: evidence + sign-off for 2% / 12 min / 70% and ranges, disclaimer approval, claims rows 22-24 to *verified*; Phase 11 reminder (CDN must honour `Cache-Control` from the origin).


### Phase 6 Integrations (Tasks 6.1-6.2), details in `docs/INTEGRATION_STATUS.md`
* Service: `repository.py` validates the catalogue (slug, category, status, sync_mode, verified + `verified_on` + `evidence`), shapes public output (`status` live|beta|on_request; `sync_mode` null unless live+verified), counts, ordering, parse-once cache by mtime, last-good copy; `build_app()` refuses an invalid file. `/catalogue?status=` filter, `counts`, category counts.
* WordPress: `inc/catalogue.php` (`weam_catalogue()` via gateway, transient 5 min + stale option + 30 s back-off, `weam_catalogue_line()`, `weam_integration_page_url()`, 404 rule on `template_redirect`), server-rendered `section-integrations-wall.php`, filter-only `integrations.js` (no fetch), `single-weam_integration.php`, CPT meta box (verified date, what it syncs, setup time, questions), `Weam_Schema::emit/breadcrumbs/integration`.
* **Incident: the page cache key (my Phase 5 change) used `$uri` = `/index.php`, which made all pages share one cache entry. Fixed with the `$weam_cache_path` map; regression tests in `tests/e2e/test_gateway_smoke.py` and `tests/qa/test_local_stack.py`. Always verify cache changes with several different URLs and no `nocache` parameter.**
* Tools: `scripts/catalogue_report.py --write|--check`; load tester scenarios `pages` and `uncached`; claims row 8 now says 34 (count comes from the catalogue; a test keeps them equal).
* Test technique: fixtures for live connectors are created with WP-CLI (post + meta) and a catalogue placed in the WordPress transient; always cleaned in `finally`; requests use `?nocache=1` so a fixture can never leak into the page cache.

### Phase 7 Product pages (Tasks 7.1-7.3)
* Content model: the six `weam_module` posts ARE the product pages (`/platform/<slug>/`, `single-weam_module.php`). The summary line is the post excerpt; `_weam_before_after`, `_weam_matrix` (`Feature | small|large|both`), `_weam_demo_title/_demo/_demo_note` (a table, `meter:NN` cells) and `_weam_sandbox` (`royalty` or empty) are meta fields with an edit-screen box. `weam_seed_content()` fills only what is missing (`metadata_exists`), so an editor's change, even an emptied field, is never overwritten; an emptied field removes its block, a never-filled one falls back to the default in `inc/product-data.php`. `/platform/` is `template-platform.php` (the same card section as the home page); the old `template-product.php` is gone.
* Sandbox: `sandbox.js` fetches the cached `/reconciliation/sample`, builds the table once (inputs are never redrawn while typing), debounced numbered POSTs (`seq++` on every edit drops late answers), plain-language errors for 413/422/429/5xx, reset button (a text button, not a CTA), demo-only csv drop zone. Reference example: Unit 042 reported 118,400 vs 124,950 = variance $6,550.00 (5.24%), shortfall $393.00; sample total $399.00. Variance % is measured against the evidence figure.
* Service and gateway: `RECON_MAX_UNITS=500`, `RECON_MAX_CSV_BYTES=200000`, amounts <= 10^12, csv read with `nrows`; nginx `sandbox` zone 60r/m burst 20, body limit 300k, sample cached 10 min, POSTs never cached. One address can use ~1.4% of a core with the heaviest request.
* Also fixed: WordPress emoji script removed (inline script, CSP); breadcrumb links and file chooser tap targets; size switch overflow at 320 px; style-guide calculator specimen moved to the blush band it really sits on; style-guide audit now uses the same 24 px input rule as the calculator tests.
* Lessons: a rate-limit test must know the burst (60r/m with burst 20 lets ~21 through, not 60); a mobile layout rule must never override the `hidden` attribute; sticky bars on a specimen page cover other specimens, so keep them in the flow there; read a failing assertion's own message first (my `-3.88%` was wrong arithmetic, the page's `-4.04%` was right).
* Tools: load tester scenarios `product`, `sandbox`, `sandbox_max`. Stress numbers in `docs/STRESS_TESTS.md` Phase 7.

### Phase 8 Ask Weam (Tasks 8.1-8.3), details in `services/assistant/README.md`
* Design: rules first, model second. `guardrails.classify` (unsafe / off_topic / in_scope) -> `intents.answer` (about thirty rules over `analysis.rows()`, the reconciliation engine's rule applied to six demo units) -> only if no rule fits and a key is set: `live.LiveGate` + model + `grounding.validate`. Anything else: "I can't answer that from the demo data" (`guarded` / `no_data`). Question text is never logged or stored; analytics get intent, mode and source only.
* Widget: inline block on `/platform/ai-cfo-assistant/` (meta `_weam_widget` = `assistant`), shown only while Settings > Weam > AI assistant widget is on (default off; bootstrap never turns it on; it replaces the labelled demo table). The script is enqueued from `weam_product_page()` (effective value), not raw meta.
* Incident found by `scripts/assistant_eval.py` disagreeing with in-process tests: **`local_stack.py up` started a second copy of each service, which died on the busy port and overwrote the pid file; `down` then killed a corpse and the first copy kept serving OLD code (two PHP workers also shared a port).** Fixed: `up` stops what the previous run left under its names and refuses to start while a port is held by an unknown process (`free_ports_or_explain`, tests in `test_local_stack.py`). Lesson: after any restart, check that the running code is the code on disk (compare process start time with file time, or ask the service something only the new code answers).
* Rule bugs the open questions exposed: `ok` inside "look", bare region mentions, what-ifs answered as facts, `_` in `API_KEY`. Each has a regression test. Style-guide specimen wrapper must not reuse a class that exists in hero.css (`.ask`).
* Stress numbers and the thinking for 100,000 visitors: `docs/STRESS_TESTS.md` Phase 8. New env vars: `ASSISTANT_LIVE_TIMEOUT_S/DAILY_CAP/MAX_CONCURRENT/CACHE_TTL_S`.
* Test technique: browser tests that ask many questions stub the backend (a stand-in `fetch`) when the test is about the page, so they do not use the per-address limit; tests about the limit use their own `127.0.0.N` address.

### Phase 9 inner pages and navigation (Tasks 9.1-9.2), briefs in `docs/PAGE_BRIEFS.md`
* Pages: `/solutions/` (comparison table), `/integrations/` (now has its h1), `/security/` (approval flow, controls, CPA, what the website does with data, "no certification yet"), `/request-a-pilot/` and `/book-a-call/` (scope or what to expect, then the form), `/case-studies/` (list), `/about/`, `/privacy/`, `/terms/`. Pages without their own template use `page.php`, which shows the editor's text if there is any, otherwise the defaults in `weam_page_data()`, so a lawyer can replace the privacy wording without a code change. Bootstrap now creates About and Terms; `/case-studies/` is the post type archive, not a page.
* SEO basics: `Weam_SEO` gives every page its own title (ends `| Weam`, up to 70 characters) and description (about 160), an editor override box, and a fallback from the page itself; Phase 10 adds canonical, social cards and the sitemap. The empty case-study list is `noindex,follow`.
* Case studies: `_weam_approved_on` is the gate (valid real date, not in the future). No date means not listed, 404 at its own address.
* Menus: `weam_menu_items()` is memoised per request; footer "Company" column comes from the footer menu location.
* Settings added: `WEAM_CONTACT_EMAIL`, `WEAM_POSTAL_ADDRESS` (empty shows nothing).
* Lessons: the content guard forbids naming any security standard even to deny it; the tap-target helper returns every target (the caller applies the 44 px rule); `contrast_failures(root, skip)` wants a selector string; a page-cache `STALE` response can show last version's title for a few minutes after a code change, so use `?nocache=1` when checking by hand.
* Still inline-styled (Phase 11): `hero-connect.php` (generated positions) and the style-guide template.
* Stress numbers and the 100,000-visitor thinking: `docs/STRESS_TESTS.md` Phase 9 (10,000 visitors, 25,033 requests, 431 req/s, p95 337 ms, 0 errors).

### Phase 10 SEO, AI search, consent and analytics (Tasks 10.1-10.4)
* Discovery: robots.txt (private areas closed; AI crawlers by Settings `ai_crawlers`: allow | search | block), trimmed sitemap, `/llms.txt`, old-address 301 map in nginx (`weam-http.conf`), real 404 page with noindex, favicon + 1200x630 share picture.
* Head tags: one canonical, description, Open Graph, Twitter card; `Weam_SEO` is the only writer. Page descriptions come from `weam_page_data()` (or the editor's override box); derived ones (cards, case studies) go through `weam_snippet()` (whole sentences, at most 160 characters).
* Consent: cookie `weam_consent` (granted | denied, 180 days); Global Privacy Control counts as denied; `tracking.js` and `analytics.js` check `weamConsent.state() === 'granted'` before doing anything (fail closed); the banner is in the footer for every visitor so the page cache is unchanged; "Privacy choices" button reopens it. The browser probe defaults to `consent="granted"` so older journeys keep working; pass `consent=None` for a first-time visitor.
* Dashboards: `python scripts/analytics_report.py --days 7` (needs the lead service on 8001 and `INTERNAL_API_KEY`). Funnel definitions: hero completion = sessions with `hero_complete` among sessions with `hero_view`; CTA split = `cta_click` by `props.cta` and `props.where`; form completion = sessions with `lead_submitted` among sessions with `form_start`; calculator use = sessions with `calc_used` among hero viewers.
* Lessons: nginx's page cache ignores the upstream Cache-Control (60 s for every 200, 10 s for 404), so robots/sitemaps/llms.txt rebuild about once a minute; a hero box whose height is set by a script causes layout shift, so write the height in CSS; the tap-target scan must skip links inside a closed `details`; test harnesses for scripts that now wait for consent must stub the choice; the privacy page may only promise durations that exist in code (the guard reads `consent.js`).
* **Verification status:** offline suite 831 passed, 303 skipped; ruff, mypy (75 files), `php -l`, `node --check` clean; `seo_audit.py` 100/100. After the combined run was stopped for low memory, each live file was re-run alone on a one-worker stack and passed: `test_seo` 64, `test_consent` 21, `test_components` 48 (two style-guide fixes), `test_content` 37 (FAQ count 4 to 5), `test_inner_pages` 31, `test_hero` 31, `test_forms` 39, `test_assistant_widget` 34, `test_product_pages` 55, smoke + integrations wall + governance 53. `test_calculator_ui.py`, the lead/notify/assistant live files and the earlier-phase live files were run earlier in this session and were not touched by the Phase 10 edits except through `tracking.js` (covered by hero and forms). Discovery load test: 15,976 requests, 0 errors, p95 341 ms.
* Stress numbers and the 100,000-visitor thinking: `docs/STRESS_TESTS.md` Phase 10 (discovery journey: 4,000 crawlers, 0 errors, p95 341 ms).

### Phase 11 security, privacy and compliance (Tasks 11.1-11.3), runbook in `docs/SECURITY.md`
* Policy: `Weam_Security::policy()` (enforce by default; `report` and `off` in Settings > Weam or `WEAM_CSP_MODE`). `script-src 'self'` only (Google Analytics host added only with a valid id; the booking host only from a valid https booking link); `style-src 'self'` plus `style-src-attr 'unsafe-inline'` for the hero's generated positions. No policy for signed-in editors, wp-admin or the login page.
* No inline script anywhere: the page config is `<script type="application/json" id="weam-config">` read by `assets/js/config.js` (first script, a dependency of every other one). Never use `wp_add_inline_script`; a static test fails on it, on `<style>` blocks and on `on...=` handlers.
* Gateway: headers in `weam-headers.conf` (every block that adds headers must include it again), `$weam_hsts` and `$weam_fcgi_https` from `X-Forwarded-Proto`, login limit via a map-keyed zone (empty key = unlimited, so only `POST /wp-login.php` counts), `if ($weam_admin_denied)` hook for the allow-list (`geo $weam_admin_ok`), `/csp-report` through `try_files ... =204` because `return` runs before `limit_req`.
* Lessons: a `return` in nginx beats `limit_req` (rewrite phase before preaccess); removing a sitemap provider turns its URL into the home page with a 200 unless it is answered 404 explicitly; a REST user route needs a nonce when called with cookies (a cookie alone is treated as signed out); a test that opens many pages must use distinct loopback addresses (127.0.0.N) so limits do not bleed between tests; mark fake secrets in tests by building them from pieces so the scanner does not flag the test file; the scanner relaxes only the two generic rules in test folders.
* Backups: `python scripts/backup.py backup --dest D --wp-sqlite auto --lead-db sqlite:///C:/.../lead.db --uploads wordpress/wp-content/uploads` then `drill <archive>`; production uses `--wp-mysql` and a PostgreSQL `--lead-db` (dumps tested only as command lines here: real servers are HUMAN).
* Verification (live files one at a time on a one-worker stack): `test_security` 44 (16 static + 28 live/browser), `test_input_bounds` 18, `test_backup` 17, `test_scan_secrets` 29. Re-verified when the session was resumed (2026-12-12, no stack needed): offline suite **913 passed, 338 skipped** (skips = live tests), ruff, mypy (75 files), `php -l` on every PHP file and `node --check` on every JS file clean; one pytest 10 deprecation (generator passed to `parametrize` in `test_input_bounds.py`) fixed.
* Stress numbers and the 100,000-visitor thinking: `docs/STRESS_TESTS.md` Phase 11 (3,000 password guesses: 2,993 refused by nginx; a visitor during the flood p95 24 ms; 5,000 visitors 410 req/s, 0 errors).


### Phase 12 QA, performance, accessibility: Task 12.1 Functional QA (matrix and release checklist in `docs/QA_MATRIX.md`)
* Session resumed on 2026-12-12 after a closed session. State found: stack up (one PHP worker, no Postgres), Phase 11 complete on the board; the Phase 11 verification line pointed at a log line that did not exist, now filled in (913 passed, 338 skipped, ruff, mypy 75 files, php -l, node --check).
* Coverage review of the 12.1 checklist found one real gap: "offline" was only tested with a stubbed `fetch`. Added `Page.offline(on)` to `scripts/browser_probe.py` (CDP `Network.emulateNetworkConditions`) and `test_a_really_dropped_connection_keeps_the_answers_and_the_retry_sends_one_lead` (both forms): offline submit shows "could not reach the server", answers kept, button usable; back online, one retry gives exactly one pair of emails.
* Browser matrix: the probe already honours `WEAM_CHROME`, so Edge 159 (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`) runs the unchanged journeys. Proved it is really Edge by printing the user-agent (`Edg/159`). Results, one file per command: forms 41, calculator 33, wall 28, hero 31, product pages 55, all green. Chrome and Edge share Blink, so this is NOT engine diversity: Firefox, Safari, iOS Safari and Android Chrome stay HUMAN (ten-step script and sign-off table in the matrix).
* "Wall with a service down" is covered only as a simulation (WordPress stored state); killing the real service is Task 12.4. "Calculator extremes" were already covered (service properties over 400 inputs, extreme-scenario overflow, hostile share links).
* Lesson: a test that passes first time needs a reason it can fail. The offline test fails if the cut has no effect (the first submit would succeed and the failure panel never appears), and the mail count of 2 proves the failed attempt did not create a lead.
* Next: Task 12.2 Performance (Lighthouse mobile >= 85 home / >= 90 inner; LCP < 2.0 s, CLS < 0.05, INP < 200 ms). Lighthouse is not installed: needs `npx lighthouse` outside the repo (Node 26 is available), uses the Chrome already here; run on the one-worker stack, one page at a time (8 GB laptop).
