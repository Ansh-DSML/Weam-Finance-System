# Weam Finance Platform

[![CI](https://github.com/Ansh-DSML/Weam-Finance-System/actions/workflows/ci.yml/badge.svg)](https://github.com/Ansh-DSML/Weam-Finance-System/actions/workflows/ci.yml)

The website and demo backend for **weam|FinanceOS**, the finance service from weam.ai: royalty reconciliation, collections and finance operations for multi-location and franchise brands. It is a service site, so the pages say "we" and "services".

A visitor lands on a hero that shows a royalty mismatch being found, tries a leakage calculator, plays with a royalty-reconciliation sandbox, asks a guarded demo assistant a question, and ends on one of **two calls to action only**: *Book a call* or *Request a pilot*. Every lead is stored first, then routed to the right person.

* **Front end:** WordPress with a custom theme (`weam`), a plugin (`weam-core`) and a hardening mu-plugin. WordPress owns pages, copy, SEO and menus, nothing else.
* **Back end:** six small Python (FastAPI) services behind one nginx gateway on **one origin**: `/` is WordPress, `/api/v1/<service>/` is a service. No CORS, one TLS certificate.
* **Design:** white and yellow as the main colours, red and the light blue as the secondary ones, the owner's six colours (page white `#F9FBFC`, yellow `#FFC90C`, light yellow `#FEDE65`, light blue `#B9E0FA`, dark brown `#362C14` for text and dark bands, red `#E86741`) with no purple, black or navy, one grotesque typeface (Schibsted Grotesk, a free stand-in for the paid Founders Grotesk), a flat five-link menu, decorated links, and calm motion that only moves opacity and transform. The tokens, contrast table, hero concept, funnel order and motion rules are in [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md); the pictures still to be added are in [`docs/IMAGE_SLOTS.md`](docs/IMAGE_SLOTS.md).
* **Built to be believed:** nothing on the site claims a certification, a number or a live connector that is not evidenced. A claims register and a launch gate enforce that (see [Honesty rules](#honesty-rules)).

---

## Contents

1. [Architecture](#1-architecture)
2. [The services](#2-the-services)
3. [How the whole thing flows](#3-how-the-whole-thing-flows)
4. [The gateway: limits, caches, headers](#4-the-gateway-limits-caches-headers)
5. [Security, privacy and data](#5-security-privacy-and-data)
6. [Repository layout](#6-repository-layout)
7. [Getting started](#7-getting-started)
8. [Testing](#8-testing)
9. [Continuous integration](#9-continuous-integration)
10. [Status and what still needs a person](#10-status-and-what-still-needs-a-person)
11. [Documentation index](#11-documentation-index)
12. [Contributing and licence](#12-contributing-and-licence)

---

## 1. Architecture

```text
┌────────────────┐
│    Browser     │
└────────┬───────┘
         v
┌────────────────┐
│ CDN (optional) │
└────────┬───────┘
         v
┌────────────────┐                      ┌────────────────────────────────┐
│ nginx gateway  ├─ / ─────────────────>│ WordPress (theme, plugins)     ├──> MySQL (Docker) / SQLite
│ one origin     │                      └────────────────────────────────┘
│                │
│ page cache     │                      ┌────────────────────────────────┐
│ rate limits    ├─ /leads/ ───────────>│ lead :8001 (forms, events)     ├──> PostgreSQL / SQLite
│ headers        │                      └────────────────┬───────────────┘
│ 301 map        │                                       │ internal key
│                │                                       v
│ API routes sit │                      ┌────────────────────────────────┐
│ under /api/v1/ │                      │ notify :8006 (internal only)   ├──> Email, Slack, HubSpot
│                │                      └────────────────────────────────┘
│                │
│                │                      ┌────────────────────────────────┐
│                ├─ /calculator/ ──────>│ calculator :8002 (maths)       │
│                │                      └────────────────────────────────┘
│                │
│                │                      ┌────────────────────────────────┐
│                ├─ /integrations/ ────>│ integrations :8003 (catalogue) ├──> integrations.json
│                │                      └────────────────────────────────┘
│                │
│                │                      ┌────────────────────────────────┐
│                ├─ /reconciliation/ ──>│ reconciliation :8004 (match)   │
│                │                      └────────────────────────────────┘
│                │
│                │                      ┌────────────────────────────────┐
│                ├─ /assistant/ ───────>│ assistant :8005 (Ask Weam)     ├──> Anthropic (optional)
└────────────────┘                      └────────────────────────────────┘
```

`notify` is reached only from the lead service, with an internal key, and the gateway never routes to it. WordPress reads the connector catalogue from the integrations service on the server, never from the visitor's browser. PostgreSQL is the lead store in production; locally it is SQLite.

**Why WordPress *and* microservices** ([ADR 0001](docs/adr/0001-wordpress-plus-microservices.md)):

| Concern | Lives in | Reason |
|---|---|---|
| Pages, copy, SEO, menus, case studies | WordPress | Marketing edits content without a deployment |
| Maths, matching, lead rules, AI | Python services | Typed, testable, and reusable by the real product later |
| Look and feel | Theme | One design system, no page-builder lock-in |
| Admin switches | Plugin settings | Secrets come from the environment, never the database |

Two rules keep it honest: **WordPress holds no business logic**, and **a service reads another service's data only through its API**. The reconciliation and assistant services are deliberately the seed of the real product API: the site proves them in public, with labelled demo data, before customers touch them.

Full detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 2. The services

All services share one small package, `services/common/weam_common` (settings base, app factory, JSON logging, database helper, security helpers). Every request model is length- and type-bounded, and every service answers `GET /health`.

| Service | Port | What it does | Store | Public routes (behind `/api/v1/<name>/`) |
|---|---|---|---|---|
| **lead** | 8001 | Validates and stores form submissions, records CTA and hero events, retries notifications, reports the funnel | PostgreSQL (SQLite locally), Alembic migrations | `POST book-call`, `POST pilot`, `POST signed/{kind}`, `POST events` |
| **calculator** | 8002 | Royalty leakage and hours reclaimed, as an expected figure with a low-high range and the working shown | none (pure maths, `Decimal`) | `GET estimate`, `POST estimate` |
| **integrations** | 8003 | The connector catalogue and its honest status | `data/integrations.json` | `GET catalogue`, `GET {slug}` |
| **reconciliation** | 8004 | Three-way match (franchisee report vs job system vs bank deposits) that powers the sandbox | none | `GET sample`, `POST match`, `POST match-csv` |
| **assistant** | 8005 | "Ask Weam": guarded questions about demo data | none (question text is never stored or logged) | `POST ask` |
| **notify** | 8006 | Team email, acknowledgement email, Slack, HubSpot | outbox state lives in the lead service | none: internal only (`/lead`, `/alert`, `X-Internal-Key`) |

The lead service also has `/admin/*` routes (funnel, report, stats, renotify). The gateway answers **404** for them; they are reachable only on the service's own port with the internal key.

---

## 3. How the whole thing flows

### 3.1 A page view

Almost every visit is answered by nginx alone. WordPress renders each public page about once a minute, whatever the traffic.

```text
┌────────────────────────────────────────────┐
│               GET /platform/               │
└──────────────────────┬─────────────────────┘
                       │
                       v
┌────────────────────────────────────────────┐              ┌────────────────┐
│        Over the per-address limit?         │              │  429 Too Many  │
│          30 per second, burst 60           ├─ yes ───────>│    Requests    │
└──────────────────────┬─────────────────────┘              └────────────────┘
                       │ no
                       v
┌────────────────────────────────────────────┐
│             In the page cache?             │
│            key is the path only            ├─ hit ───────┐
└──────────────────────┬─────────────────────┘             │
                       │ miss, or older than 60 s          │
                       v                                   │
┌────────────────────────────────────────────┐             │
│         WordPress renders the page         │             │
└──────────────────────┬─────────────────────┘             │
                       │                                   │
                       v                                   │
┌────────────────────────────────────────────┐             │
│        Stored for the next visitors        │             │
└──────────────────────┬─────────────────────┘             │
                       │                                   │
                       v                                   │
┌────────────────────────────────────────────┐             │
│    Served by nginx: no PHP, no database    ├<────────────┘
└────────────────────────────────────────────┘
```

Signed-in editors, `wp-admin` and WordPress's own query parameters bypass the cache. Tracking parameters such as `?utm_source=` or `?locations=` do **not** fragment it. Errors are `no-store`; a cached 404 lasts 10 seconds.

### 3.2 The hero (pure front end, no network call)

The hero is a **before and an after** that the visitor starts. Before: no picture, only seven tool logos floating on the yellow field (each drifting on its own slow path, and paused whenever the hero is off screen), and the headline "Every tool tells a different story." (with a mouse the logos can be picked up and thrown) Press **Connect your tools** and the logos shake and fly to the middle of the stage, the royalty **statement** opens from that point like a lens and builds (three systems that should agree, and the one unit where they do not). Everything on the statement is made-up demo data and labelled so. The calls to action are on screen from the first paint in both states. The sequence is pure CSS (about 4.9 seconds from the press, only for visitors who have not asked for reduced motion); `hero.js` only swaps state classes, announces the result to screen readers and fires two events.

```text
first paint            BEFORE: seven logos floating on the yellow, pain headline, both CTAs, Connect button
        |
        |  visitor presses Connect                        (weam:connect-click)
        v
0.0 - 0.5 s            logos shake and ring in brown
        |
        v
0.6 - 1.8 s            logos fly to the middle of the stage together and fade into it
        |
        v
1.0 - 2.4 s            old headline lifts away, new headline rises; the statement opens from the middle like a lens
        |
        v
1.5 - 4.9 s            AFTER: three rows rise in (Unit 12, Unit 41, Unit 77), a scan line passes, Unit 41 turns red:
                       reported 184,200 against recorded and deposited 196,850; flag bar: 12,650 unreported, 759 owed, sent to its owner
        |
        v
weam:hero-complete     fires once (at once under reduced motion); the button now reads "See it before" and plays the way back
```


### 3.3 Consent first, then analytics

Nothing is measured until the visitor agrees. The banner is plain markup in the footer for every visitor, so cached pages are identical for everyone.

```text
    ┌────────────────────────────────────────────────────────────────────────────────────┐
    │                                   The page loads                                   │
    │                  weam_consent cookie, or Global Privacy Control?                   │
    └──────────┬────────────────────────────────────┬───────────────────────────────┬────┘
               │ granted                            │ none yet    denied, or GPC on │
               │                                    │                               │
               v                                    v                               v
┌────────────────────────────┐          ┌──────────────────────┐          ┌──────────────────┐
│ MEASURED                   │  Accept  │ BANNER SHOWN         │ Decline  │ SILENT           │
│ tracking.js posts events   │<─────────┤ nothing is sent yet  ├─────────>│ nothing is sent  │
│ to /api/v1/leads/events;   │          └──────────────────────┘          └──────────────────┘
│ analytics.js loads GA4     │
│ only if an id is set       │
└────────────────────────────┘
```

Events (`hero_view`, `hero_complete`, `cta_click`, `form_start`, `lead_submitted`, `calc_used`) carry an anonymous session id and an allow-listed name. The lead service buffers them in memory and writes them in batches, so no request ever waits on the database. `scripts/analytics_report.py` turns them into the funnel.

### 3.4 Capturing a lead

The lead is **safe in the database before anything else happens**. Notification runs on separate threads, so a slow or dead notify service can never slow or fail the form.

```text
    ┌─────────┐    ┌───────────────┐ ┌──────────────┐    ┌──────────┐   ┌────────────────┐
    │ Browser │    │ nginx gateway │ │ Lead service │    │ Database │   │ Notify service │
    └────┬────┘    └───────┬───────┘ └───────┬──────┘    └─────┬────┘   └────────┬───────┘
         │ [ 1  check fields, show each problem beside its field ]               │
         │ 2  POST /api/v1/leads/pilot (JSON)│                 │                 │
         ├────────────────>┤                 │                 │                 │
         │                 │ [ 3  forms limit: 10 a minute per address ]         │
         │                 │ 4  forward      │                 │                 │
         │                 ├────────────────>┤                 │                 │
         │                 │                 │ [ 5  validate, clean, honeypot, duplicate check ]
         │                 │                 │ 6  store the lead                 │
         │                 │                 ├────────────────>┤                 │
         │ 7  201 with the lead id           │                 │                 │
         │< - - - - - - - -│- - - - - - - - -│                 │                 │
         │ [ 8  thank-you panel replaces the form ]            │                 │
         │                 │                 │                 │                 │
         │                 │                 │ [ 9  a background worker picks the lead up ]
         │                 │                 │ 10  POST /lead with the internal key
         │                 │                 ├─────────────────┼────────────────>┤
         │                 │ [ 11  team email, acknowledgement, Slack, HubSpot ] │
         │                 │                 │ 12  sent, partial or failed       │
         │                 │                 │< - - - - - - - -│- - - - - - - - -│
         │                 │                 │ 13  record notify_status          │
         │                 │                 ├────────────────>┤                 │
         │                 │                 │                 │                 │
```

What the lead service guarantees:

* **Honeypot** field filled: a fake success is returned and nothing is stored.
* **Clean input:** one-line names, control characters removed (no email-header injection), email lower-cased, only the five `utm_*` keys kept, each capped at 100 characters. Validation errors are plain sentences per field and never echo the input.
* **Duplicates:** the same email on the same form within 10 minutes returns the first lead's id and sends nothing again.
* **Routing:** more than 100 locations is the *overlay* tier (enterprise owner); otherwise *full system* (SMB owner).
* **Two ways in, one rule set:** the browser posts directly; server-side callers go through WordPress's `/wp-json/weam/v1/lead/{kind}`, which signs the body (HMAC-SHA256, 5-minute window) and fails closed without a secret.

Each lead's notification moves through these states. A retry sweep runs every 60 seconds and only retries the channels that failed, so a visitor never gets a second acknowledgement. A circuit breaker pauses calls for 30 seconds after 5 failures without using up retry attempts, so a long outage does not make leads give up.

```text
lead stored
      v
┌───────────┐  every channel succeeded                            ┌─────────┐
│  pending  ├────────────────────────────────────────────────────>│  sent   │
└─────┬─────┘                                                     └─────────┘
      │                                                                ^
      │                                                                │
      │                                                                │
      │ some failed       ┌───────────┐ sweep retries the failed channels
      ├──────────────────>│  partial  ├────────────────────────────────┤
      │                   └───────────┘                                │
      │                                                                │
      │                                                                │
      │ none succeeded    ┌───────────┐ sweep retries, up to the limit │
      └──────────────────>│  failed   ├────────────────────────────────┘
                          └───────────┘


                                ┌───────────┐
LEAD_NOTIFY_URL is empty ──────>│ disabled  │
                                └───────────┘
```

`sent` and `disabled` are final. A lead that is `disabled` was stored while no notify service was configured.

Details and the operations runbook: [docs/LEAD_PIPELINE.md](docs/LEAD_PIPELINE.md).

### 3.5 The calculator

The page already contains the default scenario's numbers, rendered by the server (a test fails if they ever differ from the service). The script only asks for new numbers once the section is near the screen.

```text
┌──────────────────────┐                 ┌─────────┐                 ┌────────────────────┐
│ Page (calculator.js) │                 │ Gateway │                 │ Calculator service │
└───────────┬──────────┘                 └────┬────┘                 └──────────┬─────────┘
            │ [ the page already shows the default scenario ]                   │
            │ [ slider moves, wait 150 ms ]   │                                 │
            │ GET /api/v1/calculator/estimate, four inputs                      │
            ├────────────────────────────────>┤                                 │
            │  alt: cached for exactly these inputs - - - - - - - - - - - - - - │
            │ cached answer, kept 10 minutes  │                                 │
            │< - - - - - - - - - - - - - - - -│                                 │
            │  else: not cached - - - - - - - │ - - - - - - - - - - - - - - - - │
            │                                 │ forward                         │
            │                                 ├────────────────────────────────>┤
            │                   [ Decimal maths: expected, low, high, working ] │
            │                                 │ answer with Cache-Control       │
            │                                 │< - - - - - - - - - - - - - - - -│
            │ answer                          │                                 │
            │< - - - - - - - - - - - - - - - -│                                 │
            │  end alt  - - - - - - - - - - - │ - - - - - - - - - - - - - - - - │
            │ [ show figures and working, keep the scenario in the URL hash ]   │
            │                                 │                                 │
```

```
royalties due per year    = locations x average sales per unit x royalty rate
annual leakage            = royalties due x understatement %          (expected, low and high)
hours reclaimed / quarter = locations x 12 min x 3 months / 60 x automation share x (close days / 20)
suggested button          = "Request a pilot" when expected leakage >= $50,000, otherwise "Book a call"
```

The figures are shown as a **range** (0.5-1.5% leakage, 50-85% automation), never a single promise. Every assumption has an owner and an evidence slot in [docs/CALCULATOR_ASSUMPTIONS.md](docs/CALCULATOR_ASSUMPTIONS.md). The scenario lives in the URL *hash*, not the query string, so a shared link restores it without ever fragmenting the page cache.

### 3.6 The connector wall

WordPress fetches the catalogue server-side, caches it for 5 minutes, keeps the last good copy if the service is down and backs off for 30 seconds after a failure. The browser makes no API request: `integrations.js` only filters what is already on the page.

* The catalogue has 34 connectors. **All are `planned` today**: no connector is claimed live without a verified date and evidence, and the code refuses a catalogue that says otherwise.
* A connector page `/integrations/<slug>/` exists only when the connector is live **and** its page has a verified date; anything else is a 404 and is never linked.
* The wall states the truth in one line: *"No connectors are live yet. 34 are on request."*

### 3.7 The royalty sandbox

The product pages (`/platform/<slug>/`: royalty and fee engine, books and payables, network radar, unbilled work, brand fund vault, AI CFO assistant) are WordPress posts with demo tables. The royalty page adds a live sandbox: edit a reported figure and the reconciliation service re-matches every unit.

* *Evidence* is the job-system figure when it agrees with the bank deposits; if they disagree the unit is `needs_review`. A unit is `matched` when the franchisee's report is within tolerance of the evidence, otherwise `variance`.
* Reference example: reported $118,400 vs system $124,950 vs deposits $124,950 = variance **$6,550.00 (5.24%)**; at a 6% royalty the shortfall is **$393.00**.
* Requests are numbered so a late answer never overwrites a newer one; limits are 500 units and 200 KB per request. A CSV drop zone accepts demo data only and says so.

### 3.8 Ask Weam (the assistant)

Rules first, model second. The answer always comes from the same demo dataset the sandbox uses, and the widget is **switched off by default** until a person turns it on in Settings.

```text
┌──────────────────────────────────────────┐
│         Question from the widget         │
│        POST /api/v1/assistant/ask        │
└─────────────────────┬────────────────────┘
                      │
                      v
┌──────────────────────────────────────────┐
│  Clean the text, cap at 500 characters   │
└─────────────────────┬────────────────────┘
                      │
                      v
┌──────────────────────────────────────────┐                        ┌────────────────────────────┐
│     Guardrails classify the question     ├─ unsafe or off topic ─>│     REFUSAL (guarded)      │
└─────────────────────┬────────────────────┘                        │      short fixed text      │
                      │ in scope                                    └────────────────────────────┘
                      v
┌──────────────────────────────────────────┐                        ┌────────────────────────────┐
│  A rule matches? (about thirty intents)  ├─ yes ─────────────────>│    DEMO answer (cited)     │
└─────────────────────┬────────────────────┘                        │   from the demo dataset    │
                      │ no                                          └────────────────────────────┘
                      v
┌──────────────────────────────────────────┐                        ┌────────────────────────────┐
│       API key set, and daily cap,        │                        │  CANNOT ANSWER (guarded)   │
│ concurrency, breaker and cache allow it? ├─ no ──────────────────>│     from the demo data     │
└─────────────────────┬────────────────────┘                        └────────────────────────────┘
                      │ yes                                                        ^
                      v                                                            │
┌──────────────────────────────────────────┐                                       │
│       Ask the model, dataset only        │                                       │
└─────────────────────┬────────────────────┘                                       │
                      │                                                            │
                      v                                                            │
┌──────────────────────────────────────────┐                                       │
│   Every figure and unit in the answer    │                                       │
│          exists in the dataset?          ├─ no ──────────────────────────────────┘
└─────────────────────┬────────────────────┘
                      │ yes
                      v
┌──────────────────────────────────────────┐
│       LIVE answer, with citations        │
└──────────────────────────────────────────┘
```

Prompt-injection attempts are refused, matched on plain text and on underscore-, leetspeak- and letters-only views. The model path has an 8-second timeout, 6 calls in flight, a 2,000-calls-a-day cap, a 1-hour cache and a circuit breaker (3 failures in 60 seconds). The question text is never stored or logged; analytics carry intent and mode only. `scripts/assistant_eval.py` runs a 60-question evaluation (25 in scope, 15 off topic, 10 injection attempts, 10 open questions) through the real gateway.

Details: [services/assistant/README.md](services/assistant/README.md).

---

## 4. The gateway: limits, caches, headers

One set of nginx snippets in `infra/nginx/` is shared by the Docker gateway and the no-Docker local one; `tests/qa/test_local_stack.py` fails if they drift.

| Zone (per client address) | Limit | Protects |
|---|---|---|
| `forms` | 10 / minute | lead forms, both routes |
| `events` | 120 / minute | tracking beacons |
| `api` | 600 / minute | calculator, catalogue, sandbox reads |
| `sandbox` | 60 / minute | the royalty sandbox (a person editing a number) |
| `assistant` | 20 / minute | the only endpoint that can cost money |
| `pages` | 30 / second | page views that reach WordPress |
| `login` | 10 / minute | `POST /wp-login.php` only |

| Cache | Lifetime | Notes |
|---|---|---|
| Anonymous HTML | 60 s (404: 10 s) | key is the path only; a response that sets a cookie is never cached |
| Calculator `GET /estimate` | 10 min | keyed on the four inputs only |
| Catalogue and reconciliation sample | 60 s / 10 min | POSTs are never cached |
| Theme assets | 30 days, `immutable` | versioned by file modification time |

Also at the edge: one header file for every response (CSP, Permissions-Policy, COOP, HSTS over HTTPS only), a 301 map for old and guessed addresses, `/admin/` of the lead service answered 404, `xmlrpc.php` blocked, `server_tokens off`.

---

## 5. Security, privacy and data

| Layer | What protects it |
|---|---|
| **Gateway** | rate limits above, one header file, HSTS, blocked internal routes, optional admin IP allow-list |
| **Page** | `Content-Security-Policy` with `script-src 'self'` (enforced by default, report-only mode available); **no inline script anywhere** (the page config is a JSON data block read by `config.js`) |
| **WordPress** | private user names, one generic sign-in message, no XML-RPC, no application passwords, no file editing, minor core security updates |
| **Services** | every input bounded, `X-Internal-Key` on admin and service-to-service calls, HMAC on the signed route, production refuses default or short secrets |
| **Operations** | `scripts/backup.py` (backup, verify, restore drill, 30-day prune), `scripts/scan_secrets.py` and `pip-audit` in CI, Dependabot weekly |

**Data ownership** (a service touches another's data only via its API):

| Data | Owner | Store | Retention |
|---|---|---|---|
| Pages, menus, FAQ, case studies | WordPress | MySQL / SQLite | n/a |
| Leads | lead service | PostgreSQL / SQLite | 24 months by default (`LEAD_RETENTION_MONTHS`) |
| CTA and hero events | lead service | PostgreSQL / SQLite | 90 days by default (`LEAD_EVENTS_RETENTION_DAYS`) |
| Connector catalogue | integrations service | `integrations.json` | reviewed in git |
| Demo dataset | assistant and reconciliation | code | n/a |

Retention is a command (`python -m lead_service.retention`, with `--dry-run`, and `--erase-email` to erase one person). The privacy page may only promise durations that exist in code; a test reads the code and compares.

Runbook, policy table and the weekly review: [docs/SECURITY.md](docs/SECURITY.md).

### Honesty rules

* The site never claims SOC 2, ISO 27001 or "SOC-aligned"; it says "security practices" until that is true and evidenced.
* Every sentence on `/security/` has a row in the claims register with an owner and evidence. A test fails if the page gains a sentence with no row.
* Demo figures are labelled as demo data. Third-party logos appear only when permission is recorded as `approved` ([docs/LOGO_PERMISSIONS.csv](docs/LOGO_PERMISSIONS.csv)).
* `python scripts/check_claims.py --launch` fails while any claim is unverified. It is the launch gate.

---

## 6. Repository layout

```text
.
├── wordpress/wp-content/
│   ├── themes/weam/            theme: front-page, templates, template-parts, assets (css, js, fonts, img)
│   ├── plugins/weam-core/      plugin: settings, post types, shortcodes, signed proxy, SEO, schema, CSP, discovery
│   └── mu-plugins/             weam-hardening.php (always on)
├── services/
│   ├── common/weam_common/     shared settings, app factory, logging, db, validation, security
│   ├── lead/                   forms, events, outbox, retention, Alembic migrations
│   ├── calculator/  integrations/  reconciliation/  assistant/  notify/
│   └── */tests/                unit and API tests per service
├── infra/
│   ├── nginx/                  shared gateway snippets plus Docker (default.conf) and local (local.conf) entry points
│   ├── docker/                 service.Dockerfile (python:3.12-slim)
│   └── postgres/  wordpress/   database init, WordPress bootstrap (creates pages, menus, content)
├── scripts/                    local stack, env generator and checker, backup, secrets scan, SEO audit,
│                               load test, browser probe, assistant evaluation, analytics report
├── tests/
│   ├── qa/                     QA, guard and live browser tests
│   └── e2e/                    gateway smoke tests
├── docs/                       everything written down (index in section 11)
├── logos/                      tools/ and company/ logo sources and the permission checklist
├── .github/                    CI workflow, Dependabot, CODEOWNERS, PR template
├── docker-compose.yml          the full stack as containers
├── .env.example                every variable with a safe placeholder (the real .env is git-ignored)
└── PROJECT_MEMORY.md           the running project log: decisions, results, lessons
```

Every code file starts with a `FILE / DOES / HOLDS` header, and [docs/FILE_GUIDE.md](docs/FILE_GUIDE.md) lists every file. Guard tests fail if either goes missing, or if a setting is not documented in [docs/ENV_VARIABLES.md](docs/ENV_VARIABLES.md).

---

## 7. Getting started

### Prerequisites

* **Python 3.12 or newer** (CI and the Docker image use 3.12; day-to-day development has been on 3.14).
* **PowerShell** on Windows for the scripted local stack. **Chrome or Edge** for the browser tests. **Node** for the JavaScript tests and syntax checks.
* **Docker is optional**, and is *not* needed for anything below except the last option.

### Run it without Docker (Windows)

The local stack uses portable PHP, nginx for Windows and WordPress on SQLite, installed **outside the repository** into `%USERPROFILE%\weam-tools` (downloads are checksum-verified). It is the setup the test suite is verified against.

```powershell
# 1. Python environment
.\scripts\bootstrap-env.ps1
.\.venv\Scripts\Activate.ps1

# 2. Secrets: writes .env with strong random values, never prints them, then audits it
python .\scripts\gen_env.py
python .\scripts\check_env.py

# 3. One time: download the portable tools and install WordPress, theme, plugin and pages
.\scripts\local-stack.ps1 setup

# 4. Start everything
.\scripts\local-stack.ps1 up        # site http://localhost:8080   mail viewer http://127.0.0.1:8025/messages
.\scripts\local-stack.ps1 status
.\scripts\local-stack.ps1 down
```

Useful flags: `up --php-workers 1` (small machines), `up --postgres` (real PostgreSQL through `pixeltable-pgserver`, no Docker needed), `up --no-limits` (load tests from one address), `up --no-cache` (template development). Use `localhost`, not `127.0.0.1`: WordPress redirects to its configured URL. The WordPress admin password is `WP_ADMIN_PASSWORD` in your `.env`.

Run a single service on its own: `.\scripts\run-service.ps1 -Name calculator` (OpenAPI docs at `http://localhost:8002/docs`).

### Run it with Docker Compose (optional)

```powershell
.\scripts\dev-up.ps1               # gateway, WordPress, MySQL, PostgreSQL, six services, Mailhog on http://localhost:8080
.\scripts\wp-bootstrap.ps1         # one time: installs WordPress, theme, plugin, pages and content
```

This path is meant for Linux hosts and production-like environments. The maintainer develops on the no-Docker stack, so treat Compose as the less-exercised route. Both gateways include the same shared nginx snippets, and a test fails if they drift.

### Configuration

Every variable, who reads it and its default is in [docs/ENV_VARIABLES.md](docs/ENV_VARIABLES.md). In `production`, `staging` or `prod` the services **refuse to start** with a default or under-24-character secret (the error never prints a value). Run `python scripts/check_env.py --production` before a deployment.

Integrations you switch on by setting a variable (all off until then): SMTP (`NOTIFY_SMTP_*`), Slack (`NOTIFY_SLACK_WEBHOOK_URL`), HubSpot (`NOTIFY_HUBSPOT_TOKEN`), booking embed (`WEAM_BOOKING_URL`, https only), Google Analytics (`GA_MEASUREMENT_ID`, and only after consent), the live assistant model (`ASSISTANT_ANTHROPIC_API_KEY`).

---

## 8. Testing

```powershell
.\.venv\Scripts\python.exe -m pytest                  # offline suite, about 75 s, needs no stack
$env:GATEWAY_URL = "http://localhost:8080"            # with the stack up: also runs the live tests
.\.venv\Scripts\python.exe -m pytest tests\qa\test_forms.py
.\.venv\Scripts\ruff.exe check services scripts tests
.\.venv\Scripts\mypy.exe services
```

| Layer | Where | Notes |
|---|---|---|
| Unit and API | `services/*/tests` | per service, including property tests over hundreds of calculator inputs and a 166-test assistant guardrail suite |
| Guards | `tests/qa` (offline) | file headers, FILE_GUIDE and ENV docs in step, forbidden claims, secrets, input bounds, CSP rules, migrations drift |
| Live browser | `tests/qa` (need `GATEWAY_URL`) | a real headless Chrome or Edge through the DevTools protocol: hero behaviour, keyboard use, four viewport widths, contrast, tap targets, offline behaviour, consent in four regions |
| Live API and smoke | `tests/e2e` | the stack end to end, including lead to mail in seconds |
| Audits | `scripts/` | `seo_audit.py`, `assistant_eval.py`, `check_claims.py --launch`, `scan_secrets.py`, `catalogue_report.py --check` |
| Load | `scripts/loadtest.py` | journeys for pages, calculator, catalogue, events, leads, sandbox, assistant |

Right now: **913 offline tests pass**, and about 340 more run against a live stack (they skip themselves when none is running). Ruff and mypy (75 files) are clean. Run Chrome-driven files **one at a time** on a small machine; each starts its own short-lived browser. To run the same journeys in Edge, set `WEAM_CHROME` to `msedge.exe`.

Every task also ends with a "what if 100,000 people open the site?" review, recorded in [docs/STRESS_TESTS.md](docs/STRESS_TESTS.md). Measured on one 8 GB laptop with a single PHP worker (floors, not production figures): 5,000 visitors on inner pages = 12,505 requests at 410 req/s, p95 358 ms, 0 errors; uncached WordPress alone = 51 req/s, which is why the page cache is mandatory; a CDN is required at 100,000 visitors. Sizing is in [docs/CAPACITY_PLAN.md](docs/CAPACITY_PLAN.md).

The browser matrix, the manual device script and the release checklist are in [docs/QA_MATRIX.md](docs/QA_MATRIX.md).

---

## 9. Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request:

```text
                          ┌──> python       ruff, mypy, pytest (with PHP and PostgreSQL)
                          │
┌────────────────┐        ├──> security     pip-audit, secrets scan
│    Push or     │        │
│  pull request  ├────────┼──> migrations   Alembic on PostgreSQL 16, drift test
└────────────────┘        │
                          ├──> php          php -l on every PHP file
                          │
                          └──> javascript   node --check on every script
```

CI runs on Ubuntu. Live browser and gateway tests need a running stack and are run locally, not in CI. All development and verification so far has been on Windows, and this workflow had not run on GitHub before the repository was published, so read its first run as the first Linux check. Branch prefixes are `feat/`, `fix/`, `content/` and `chore/`; see [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).

---

## 10. Status and what still needs a person

The plan is in [docs/EXECUTION_PLAN.md](docs/EXECUTION_PLAN.md); the running log is [PROJECT_MEMORY.md](PROJECT_MEMORY.md).

| Phase | Scope | State |
|---|---|---|
| 0 | Environment, git, CI, secrets, local stack | done |
| 1 | Self-hosted fonts, logo pipeline, component pass | done (logo permissions need a person) |
| 2 | Hero v2: behaviour, accessibility, mobile, events | done |
| 3 | Home content in WordPress, claims gate | done |
| 4 | Lead capture: forms, database and migrations, notifications, CRM, abuse protection | done (provider accounts need a person) |
| 5 | Calculator and its assumptions | done (assumptions need sign-off) |
| 6-7 | Connector wall, product pages, royalty sandbox | done (no connector is live yet) |
| 8 | Ask Weam: widget, guardrails, evaluation, live mode | done (API key and spend cap need a person) |
| 9-10 | Inner pages, navigation, SEO, structured data, AI-search, consent, analytics | done |
| 11 | Hardening, application security, privacy and claims | done (several items need a person) |
| 12 | QA, performance, accessibility, load and failure tests | in progress: 12.1 functional QA done; 12.2 to 12.4 next |
| 13 | Hosting, release pipeline, monitoring, launch | not started |

**Launch blockers and decisions only a person can make:**

* Permission for each third-party logo and Weam's own master logo.
* Decide every open row of the claims register; legal review of the privacy and terms text; the legal entity name, contact email and address.
* Real-client-IP configuration at the edge (`set_real_ip_from`): without it every per-address limit sees only the CDN. See [docs/CAPACITY_PLAN.md](docs/CAPACITY_PLAN.md).
* Production hosting, TLS, two-factor for WordPress admin, off-site encrypted backups and a restore drill on production dumps.
* Email provider with SPF, DKIM and DMARC; Slack webhook; HubSpot token; the booking URL.
* The AI provider key, a spend cap, and contract wording for "not used to train models".
* Which connectors are really live, with production proof.
* Testing on real Firefox, Safari, iOS and Android (script in [docs/QA_MATRIX.md](docs/QA_MATRIX.md)) and a screen-reader listen-through.

**Deliberately not built:** customer login or portals, and real connectors. The assistant answers about demo data only.

---

## 11. Documentation index

| Document | What it answers |
|---|---|
| [FILE_GUIDE.md](docs/FILE_GUIDE.md) | What every file and folder does and holds |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | How the pieces fit and why |
| [adr/0001](docs/adr/0001-wordpress-plus-microservices.md) | The decision to pair WordPress with services |
| [EXECUTION_PLAN.md](docs/EXECUTION_PLAN.md) | Phases, tasks, checklists, variables, connections |
| [API_CONTRACTS.md](docs/API_CONTRACTS.md) | Every endpoint |
| [ENV_VARIABLES.md](docs/ENV_VARIABLES.md) | Every variable and who reads it |
| [LEAD_PIPELINE.md](docs/LEAD_PIPELINE.md) | From the button to the team's inbox, states and operations |
| [CALCULATOR_ASSUMPTIONS.md](docs/CALCULATOR_ASSUMPTIONS.md) | The formula, the range decision, the sign-off table |
| [INTEGRATION_STATUS.md](docs/INTEGRATION_STATUS.md) | Generated truth about every connector |
| [HERO_V2_SPEC.md](docs/HERO_V2_SPEC.md) | The landing hero: before, Connect, after, and the sequence |
| [DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md) | Colours with contrast ratios, type, components |
| [CONVERSION_STRATEGY.md](docs/CONVERSION_STRATEGY.md) | Funnel and page structure |
| [PAGE_BRIEFS.md](docs/PAGE_BRIEFS.md) | One brief per page: job, reader, what it may and must not say |
| [CLAIMS_REGISTER.md](docs/CLAIMS_REGISTER.md) | Every number and claim that must be verified before launch |
| [LOGO_PERMISSIONS.csv](docs/LOGO_PERMISSIONS.csv) | Permission status for each logo |
| [SECURITY.md](docs/SECURITY.md) | The security runbook |
| [SEO_BASELINE.md](docs/SEO_BASELINE.md) | Recorded search and AI-search scores |
| [CAPACITY_PLAN.md](docs/CAPACITY_PLAN.md) | Sizing and failure behaviour for 100,000 visitors |
| [STRESS_TESTS.md](docs/STRESS_TESTS.md) | The per-task load and "what if" reviews |
| [QA_MATRIX.md](docs/QA_MATRIX.md) | Browsers, manual device script, release checklist |
| [CONTRIBUTING.md](docs/CONTRIBUTING.md) | Branching, commits, pull requests |
| [SKILLS_PLAYBOOK.md](docs/SKILLS_PLAYBOOK.md) | Which tooling to use in which phase |

---

## 12. Contributing and licence

Work on a branch (`feat/`, `fix/`, `content/`, `chore/`), run ruff, mypy and the offline suite, and open a pull request; the template asks about the claims register and the two-CTA rule. Ownership rules are in `.github/CODEOWNERS` (the team handles there are placeholders until the organisation exists).

Released under the [MIT License](LICENSE). Copyright (c) 2026 Ansh-DSML.

Found something broken or confusing? Open an issue or a pull request and say what you saw.
