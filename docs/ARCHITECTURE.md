# Architecture

## 1. Shape

```
Browser
  |
  v
nginx gateway  (one origin, TLS in production)
  |-- /                      -> WordPress (PHP-FPM) + MySQL        marketing pages, theme, plugin
  |-- /api/v1/leads/         -> lead service        -> Postgres    Book a call, Request a pilot, CTA events
  |-- /api/v1/calculator/    -> calculator service                 leakage + hours estimate (pure maths)
  |-- /api/v1/integrations/  -> integrations service (JSON file)   connector wall
  |-- /api/v1/reconciliation/-> reconciliation service             three-way match sandbox / future engine
  |-- /api/v1/assistant/     -> assistant service  -> LLM (opt.)   "Ask Weam" demo
  X   notify service (internal only: lead -> notify, never public) email, Slack
```

```
CDN (production, optional)  ->  nginx gateway: page cache (anonymous HTML, 60 s), API micro-cache, per-route rate limits
```
Same origin means no CORS, simple cookies and one TLS certificate. WordPress never holds business logic beyond content; the services never render HTML.

## 2. Why WordPress *and* microservices

| Concern | Lives in | Reason |
|---|---|---|
| Pages, copy, SEO, menus, case studies | WordPress | Marketing owns content without deployments |
| Maths, matching, lead rules, AI | Python services | Testable, typed, reusable by the real product later |
| Look and feel | Theme (`assets/css`) | One design system, no page-builder lock-in |
| Admin switches and secrets | Plugin settings + env | Secrets come from env, not the database |

The reconciliation and assistant services are deliberately the seed of the real product API. The marketing site proves them in public with demo data first.

## 3. Request flows

**Book a call / Request a pilot**
`forms.js` -> `POST /api/v1/leads/{book-call|pilot}` -> validate (consent, honeypot) -> insert -> background `POST notify/internal/lead` (internal key) -> team email + acknowledgement + optional Slack. The form never fails because notification failed.

**Calculator**
`calculator.js` (debounced 150 ms, first request only when the section is near the screen) -> `GET /api/v1/calculator/estimate` (cached by the gateway on the four inputs) -> Decimal maths -> expected figure and low/high range, recommended path and CTA, the assumptions used, the working as readable steps, a disclaimer. The page already contains the default scenario's numbers, shows the range and the working, and keeps the scenario in the address hash so a reload or a shared link restores it.

**Connector wall**
WordPress (`inc/catalogue.php`) fetches `GET /api/v1/integrations/catalogue` through the gateway, caches it 5 minutes (keeps the last good copy if the service is down, backs off 30 s after a failure) and writes the wall into the page: an honest count line, one card per connector, a link only for a live connector that has a verified page. `integrations.js` only filters by category; the browser makes no API request. `/integrations/<slug>/` is `single-weam_integration.php` and is a 404 unless the page has a verified date **and** the catalogue says the connector is live; it carries SoftwareApplication and BreadcrumbList JSON-LD.

**Hero**
Pure front end. A before (seven tool logos floating on the yellow, no picture) and an after (the royalty-match statement). Pressing Connect plays a CSS-only sequence (only when the visitor has not asked for reduced motion); `hero.js` swaps the state classes, announces the result and dispatches `weam:connect-click` (every press) and `weam:hero-complete` (once). No network call. The same page also loads `deck.js` (the services postcards) and the footer band's chart draws in through the existing `[data-reveal]` observer in `motion.js`. Logo files are resolved server-side by `weam_logo_url()`.

**Assistant**
Widget -> `POST /api/v1/assistant/ask` -> guardrails (unsafe / off topic / in scope) -> a rule answers from the demo dataset (`intents.py`, same match rule as the reconciliation service) -> only if no rule fits and a key is set: the model, behind a cache, a daily cap, a concurrency limit and a circuit breaker, and shown only if every figure and unit in its answer is in the dataset (`grounding.py`). Citations are always returned; the question text is never stored or logged.

## 4. Data ownership

| Data | Owner | Store |
|---|---|---|
| Pages, menus, FAQ, case studies, integrations content | WordPress | MySQL |
| Leads, CTA events | lead service | Postgres `lead` |
| Connector catalogue (status, sync mode) | integrations service | `data/integrations.json` (git-reviewed) |
| Demo dataset | assistant / reconciliation | code |

Rule: a service reads another service's data only through its API.

## 5. Security model

* Public endpoints: rate-limited in nginx (`forms` zone), validated with Pydantic, honeypot on forms.
* Service-to-service: `X-Internal-Key` header (shared secret, `INTERNAL_API_KEY`).
* WordPress -> gateway fallback proxy: HMAC-SHA256 (`X-Weam-Timestamp`, `X-Weam-Signature`) using `WEAM_HMAC_SECRET`. **Status: enforced** (Task 4.4). `POST /api/v1/leads/signed/{kind}` rejects unsigned, wrong-secret, tampered, stale and future-dated requests, and WordPress refuses to sign with an empty secret. See `docs/LEAD_PIPELINE.md`.
* WordPress hardening mu-plugin: no XML-RPC, no file editing, security headers.
* No PII in logs; JSON logs with request id.
* AI: demo data only on the public site; guardrails before the model; model never receives visitor PII.

## 6. Connection map (what talks to what, and with which variable)

| From | To | Via | Variable(s) |
|---|---|---|---|
| Browser JS | gateway | same origin `/api/v1` | `window.WEAM.apiBase` (filter `weam_api_base`) |
| Plugin proxy | gateway | HTTP + HMAC | `WEAM_GATEWAY_URL`, `WEAM_HMAC_SECRET` |
| gateway | services | docker network names | (hostnames in `infra/nginx/default.conf`) |
| lead | notify | HTTP + internal key | `LEAD_NOTIFY_URL`, `INTERNAL_API_KEY` |
| lead | Postgres | SQLAlchemy | `LEAD_DATABASE_URL` |
| notify | SMTP / Slack | smtplib / httpx | `NOTIFY_SMTP_*`, `NOTIFY_SLACK_WEBHOOK_URL` |
| assistant | LLM | Anthropic SDK | `ASSISTANT_ANTHROPIC_API_KEY`, `ASSISTANT_MODEL` |
| theme | logos | `weam_logo_url()` | folder `assets/logos` (bind-mounted from `./logos`) |

## 7. Scaling and splitting

Start as is. Split further only when a trigger is hit: calculator and integrations are stateless and can be one deployment; split reconciliation onto its own database and queue
when it processes real customer files; add Redis when you need rate limits shared across gateway nodes or background jobs (Celery/RQ). Add an ADR before each split.

## 8. Not built yet (be clear about it)

Authentication for customer portals; real connectors (all 34 catalogue entries are `planned`); production hosting, TLS and monitoring (Phase 13). Each has a task in the plan.

Built since this section was first written: Alembic migrations, HubSpot CRM sync (tested against a simulated API; the first real lead still needs a person to check it), the booking embed (when `WEAM_BOOKING_URL` is set), the consent banner and a daily backup script with a restore drill.

## 9. Local stack without Docker

`scripts/local_stack.py` runs the same gateway (shared snippets in `infra/nginx/`), PHP workers, WordPress on SQLite, the six services and a mail sink on Windows using portable tools in `%USERPROFILE%\weam-tools`. Docker and the local stack read the **same** nginx snippets; `tests/qa/test_local_stack.py` fails if they drift.

## Discovery, consent and analytics (Phase 10)

* **Discovery:** the weam-core plugin answers `robots.txt` (private areas closed to everyone, AI crawlers by a Settings policy), trims the WordPress sitemap to public pages (connectors only when verified, case studies only when approved) and serves `/llms.txt` built from the same page titles and descriptions. Old and guessed addresses are 301 redirects in the gateway (`$weam_redirect` map in `weam-http.conf`, shared by both gateways).
* **Search tags:** `Weam_SEO` prints one canonical link (no query string), Open Graph and Twitter cards with the 1200x630 picture (`scripts/make_og_image.py`), the icon, and `noindex` for the 404 page, search results and the empty case-study list. `Weam_Schema` prints Organization, WebSite, BreadcrumbList and SoftwareApplication, never a price or rating.
* **Consent:** `consent.js` owns the choice (cookie `weam_consent`, Global Privacy Control honoured). `tracking.js` and `analytics.js` do nothing until it says "granted"; with no consent script they do nothing at all. The banner is plain markup in `footer.php`, hidden until the script finds no choice, so cached pages are identical for everyone.
* **Reports:** `GET /api/v1/leads/admin/report` and `scripts/analytics_report.py` give hero completion, CTA split, form completion and calculator use. `scripts/seo_audit.py` scores what a crawler can read and writes `docs/SEO_BASELINE.md`.

## Security layers (Phase 11)

* **Edge (gateway):** one header file for every response; HSTS only over HTTPS; the lead admin routes are a 404; sign-in attempts and policy reports have their own limits; the admin can be restricted to listed addresses; `server_tokens off`.
* **Page (WordPress):** `Weam_Security` sends the Content-Security-Policy to anonymous visitors (enforce, report or off); the page config is a JSON data block so no inline script exists; `weam-hardening.php` keeps user names private,
  gives one sign-in error message, turns off XML-RPC and application passwords, and installs minor core security releases.
* **Services:** every request model is bounded (`tests/qa/test_input_bounds.py`); the internal key protects admin routes; the notify service is not routed.
* **Operations:** `scripts/backup.py` (daily backup, verify, drill, prune), `scripts/scan_secrets.py` and `pip-audit` in CI, Dependabot weekly; the runbook is `docs/SECURITY.md`.

