# File guide

Every folder and file, what it **does** and what it **holds**. Code files also carry the same description in a header comment (JSON, Markdown and HTML files are described only here).

## (root)

### `(project root)`

| File | What it does | What it holds |
|---|---|---|
| `.editorconfig` | Keeps indentation and line endings consistent across editors. | Rules for py, php, js, css, yml, md. |
| `.env.example` | Template of every environment variable the stack reads. Copy to .env and fill in. | Database credentials, shared secrets, SMTP/Slack, optional AI key, gateway URL. No real secrets. |
| `.gitignore` | Tells git which files never to commit. | Virtualenv, .env, caches, WordPress core and uploads, build output, OS junk. |
| `README.md` | Front door of the repository: what this is, how to start on Windows, where everything lives. | Quick start, URLs, folder map, test commands and an index of the docs. |
| `docker-compose.yml` | Runs the whole stack locally: gateway, WordPress, databases, six services and a mail catcher. | Service definitions, networks, volumes and health checks. WordPress at http://localhost:8080, Mailhog at http://localhost:8025. |
| `pyproject.toml` | Central configuration for pytest, ruff and mypy. | pytest paths (puts every service on the import path), ruff rules and line length, mypy basics. |
| `requirements.txt` | Lists every Python package the project needs, with tested minimum versions. | Runtime libraries for the microservices (FastAPI, SQLAlchemy, pandas...) and the dev tools (pytest, ruff, mypy). One file feeds both the local virtual environment and the Docker images. |
| `PROJECT_MEMORY.md` | Living memory of the project: ground rules, environment, libraries, architecture, task board and per-task log (what was built, tested, stress-tested). | Everything a new session needs to continue the work without re-reading the whole repo. Updated after every task. |
| `.gitattributes` | Normalises line endings so Windows, Docker and CI agree. | text=auto globally, LF forced for .sh/.conf/.sql, binary markers for fonts and images. |

## docs

*All project documentation.*

### `docs`

*All project documentation.*

| File | What it does | What it holds |
|---|---|---|
| `API_CONTRACTS.md` | Lists every HTTP endpoint with example requests and responses so front end and services stay in agreement. | Leads, calculator, integrations, reconciliation, assistant, notify, plus error shape and conventions. |
| `ARCHITECTURE.md` | Explains how WordPress, the gateway and the microservices fit together, and why. | Topology diagram, request flows, data ownership, security model, connection map, scaling rules. |
| `CLAIMS_REGISTER.md` | Every number, claim and logo on the site that needs evidence or a label before launch. | A table with the claim, where it appears, its current status, what evidence is needed, and a suggested wording if it cannot be proven. |
| `CONVERSION_STRATEGY.md` | Explains the funnel psychology and the page-by-page structure, and how the other AI's structure was merged with ours. | Strategy (Leak, Look, Lift), CTA rules, merged section list with numbers, sub-page anatomy, a decision table of what was adopted or changed and why. |
| `DESIGN_SYSTEM.md` | Records the design tokens and component rules used by the theme. | Palette with contrast notes, fonts, spacing/shape, button and pill rules, motion rules, do/don't list. |
| `ENV_VARIABLES.md` | Describes every environment variable: meaning, default, which service reads it, secret or not. | One table of all variables grouped by area, plus rules for handling secrets. |
| `EXECUTION_PLAN.md` | The full build plan: 14 phases broken into tasks, subtasks and checklists, with variables and connections for each task. | Phase goals and exit criteria, 40+ tasks with owners and sizes, a variable inventory, a release checklist and a risk table. |
| `FILE_GUIDE.md` | Documents every folder and every file in the project: what it does and what it holds. | Generated table grouped by folder. Regenerate with the project generator whenever files are added. |
| `HERO_V2_SPEC.md` | Specification of the landing hero so design, front-end and QA agree on behaviour. | Scene anatomy, the five stages with timings, responsive rules, accessibility, performance budget, how to add logos. |
| `SKILLS_PLAYBOOK.md` | Maps your list of Claude Code website skills onto the phases of this project so you know which to run when. | A phase-by-phase table of skills, the order to run them, and the ones to avoid because they would fight this architecture. |
| `CONTRIBUTING.md` | How to branch, commit and open a pull request in this repo. | Branch prefixes (feat, fix, content, chore), local quality commands, the tested documentation rules, ownership. |

### `docs/adr`

*Architecture decision records: why big choices were made.*

| File | What it does | What it holds |
|---|---|---|
| `0001-wordpress-plus-microservices.md` | Records the decision to use WordPress for content and Python microservices for logic. | Context, decision, alternatives considered, consequences. |

## logos

*Source of truth for all logos. Add files here; scripts/sync-logos.ps1 (or the Docker bind mount) delivers them to the theme.*

### `logos`

*Source of truth for all logos. Add files here; scripts/sync-logos.ps1 (or the Docker bind mount) delivers them to the theme.*

| File | What it does | What it holds |
|---|---|---|
| `tools.txt` | Checklist of every tool logo file to drop into logos/tools/, with the exact file name each one must have. | 33 lines: file name | tool | category | whether it appears as a tile in the home hero. Hero tiles are listed first. |

### `logos/company`

*Weam's own logo (weam.svg).*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the company folder in git while it is empty. | Nothing. Put weam.svg (the Weam logo) here. |

### `logos/tools`

*Third-party tool logos (QuickBooks, ServiceTitan...). Empty until you add files; the site shows text labels meanwhile.*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the tools folder in git while it is empty. | Nothing. Put tool logo files here (names in ../tools.txt). |

## wordpress

*Everything WordPress: the wp-content tree that is mounted into the container.*

### `wordpress/wp-content/mu-plugins`

| File | What it does | What it holds |
|---|---|---|
| `weam-hardening.php` | Must-use plugin that applies baseline WordPress hardening that cannot be switched off from wp-admin. | Disables XML-RPC and file editing, hides the WP version, and adds security headers. |

### `wordpress/wp-content/plugins/weam-core`

| File | What it does | What it holds |
|---|---|---|
| `uninstall.php` | Runs when the plugin is deleted: removes its stored options. | delete_option('weam_settings'). |
| `weam-core.php` | Plugin bootstrap: loads the plugin classes and registers them on WordPress hooks. | Plugin header, version constant, autoload of includes/*.php and the init sequence (settings, post types, shortcodes, REST proxy, schema). |

### `wordpress/wp-content/plugins/weam-core/includes`

*Plugin classes, one per file.*

| File | What it does | What it holds |
|---|---|---|
| `class-weam-cpt.php` | Registers custom post types so marketing content is edited in wp-admin instead of in PHP files. | weam_integration (name, slug, category, sync mode, status), weam_module (the six command cards), weam_faq, weam_case_study. |
| `class-weam-rest-proxy.php` | Server-side fallback: WordPress REST routes that sign a request with HMAC and forward it to the gateway. | POST /wp-json/weam/v1/lead/{kind}. Used when JavaScript cannot reach /api/v1 directly (for example during theme previews). |
| `class-weam-schema.php` | Prints Organization and WebSite JSON-LD in the page head for search engines and AI answer engines. | One wp_head callback; extend with Product, FAQPage and BreadcrumbList as pages ship. |
| `class-weam-settings.php` | Adds Settings > Weam in wp-admin and stores gateway URL, shared secret and feature switches. | Options weam_gateway_url, weam_hmac_secret and weam_enable_assistant, read through Weam_Settings::get(). Secrets can also come from environment variables (preferred). |
| `class-weam-shortcodes.php` | Provides [weam_calculator] and [weam_lead_form type="pilot|book-call"] so editors can place them in any page. | Two shortcode callbacks that render the same markup as the theme template parts. |

### `wordpress/wp-content/themes/weam`

| File | What it does | What it holds |
|---|---|---|
| `footer.php` | Closes <main>, prints the footer columns and calls wp_footer(). | Footer navigation, legal links, and the copyright line. |
| `front-page.php` | Template for the home page: the hero followed by the conversion sections in strategy order. | get_template_part calls only. Section order: hero, leak strip, two tiers, command cards, integrations wall, calculator, pilot path, trust, FAQ, final CTA. |
| `functions.php` | Theme entry point: loads the include files that register assets, helpers and data. | require_once lines only. Business logic belongs in the weam-core plugin, not here. |
| `header.php` | Prints the document head and the site header (wordmark, optional nav, the two CTAs). | On the front page the header gets the --hero modifier so only the wordmark and the two CTAs show. |
| `index.php` | Required fallback template; used only when no more specific template matches. | A basic loop. |
| `page.php` | Default template for standard pages (privacy, security, long-form content). | Title plus the_content() inside the standard wrap. |
| `style.css` | The file WordPress reads to recognise the theme (name, version, text domain). | Only the theme header comment. All real styles are in assets/css/. |

### `wordpress/wp-content/themes/weam/assets/css`

*Theme stylesheets, loaded in order: tokens, base, hero, sections.*

| File | What it does | What it holds |
|---|---|---|
| `base.css` | Resets, typography, buttons, header/footer and generic section scaffolding shared by every page. | Body defaults, .btn variants (the only two CTA styles), .wrap container, header/footer layout, focus rings, reduced-motion guard. |
| `hero.css` | Styles and keyframes for the Hero v2 'Connect your tools' scene (tiles, bills, monitor, dashboard, pills). | The stage state classes .a/.b/.c/.d/.e that hero.js toggles, plus responsive scaling via --k and --fall custom properties. |
| `sections.css` | Layout and component styles for the home page sections below the hero and for inner pages. | Section colour bands, stat cards, two-tier switcher, command cards, connector wall, calculator, timeline, FAQ, forms. |
| `tokens.css` | Defines every design token (colours, fonts, radii, spacing) as CSS custom properties. | The Hero v2 coral/butter/white palette, Anton + Montserrat font stacks, radius and shadow tokens. Loaded first; every other stylesheet reads from it. |

### `wordpress/wp-content/themes/weam/assets/fonts`

*Self-hosted font files (Anton, Montserrat) to add before launch; avoids Google Fonts requests (privacy/GDPR).*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the empty fonts folder in git. | Nothing. |

### `wordpress/wp-content/themes/weam/assets/js`

*Theme scripts. Plain JavaScript, no build step required.*

| File | What it does | What it holds |
|---|---|---|
| `calculator.js` | Drives the 'Leakage and hours saved' calculator: reads the sliders and calls the calculator service. | Debounced POST to /api/v1/calculator/estimate and rendering of the response, including the assumptions the service used. |
| `forms.js` | Submits the Book a call and Request a pilot forms to the lead service and shows inline status. | Form serialisation (including UTM params), honeypot field handling, success and error messages, redirect to the thank-you step. |
| `hero.js` | Runs the Hero v2 sequence once per page load: shake, merge, screen light-up with dollar shower, pills, CTAs. | Stage state machine (classes a..e), responsive scale (--k) and rain height (--fall). There is deliberately no replay: a browser refresh resets it. |
| `integrations.js` | Loads the connector catalogue from the integrations service and filters it by category pills. | Fetch of /api/v1/integrations/catalogue, DOM rendering of the logo wall, graceful fallback to text when a logo file is missing. |
| `tracking.js` | Sends lightweight CTA and funnel events to the lead service (/api/v1/leads/events). | A tiny sendBeacon wrapper plus automatic tracking of clicks on [data-cta] and the hero-complete event. |

### `wordpress/wp-content/themes/weam/assets/logos`

*Synced copy of the repo-root logos/ folder (see scripts/sync-logos.ps1). Do not edit here.*

| File | What it does | What it holds |
|---|---|---|
| `.gitkeep` | Keeps the empty synced-logos folder in git. | Nothing. Contents are copied in from ../../../../../../logos by scripts/sync-logos.ps1. |

### `wordpress/wp-content/themes/weam/inc`

*PHP include files loaded by functions.php.*

| File | What it does | What it holds |
|---|---|---|
| `content-data.php` | Holds the copy and numbers for home-page sections until they are moved into the weam-core custom post types. | Leak strip stats, six command cards, trust pillars and FAQ entries. Every number here is listed in docs/CLAIMS_REGISTER.md and must be verified before launch. |
| `enqueue.php` | Registers and loads theme stylesheets, scripts and fonts, and passes runtime config (API base, logo base) to JavaScript. | Google Fonts link (swap for self-hosted files before launch), CSS in order, per-page JS, and the window.WEAM config object. |
| `hero-data.php` | Holds the data that drives the Hero v2 scene so the template stays small and the layout is editable in one place. | 24 tool tiles (position, size, rotation, merge target, delays), 36 falling bills, 7 landed bills and the 10 signal pills, copied from the approved canvas board. |
| `logo-helper.php` | Finds a tool or company logo file by slug so templates can show the real logo and fall back to a text label. | weam_logo_url($group,$slug) which checks assets/logos/{tools|company}/{slug}.{svg,png,webp} and returns a URL or null. |
| `template-tags.php` | Small helpers that print the two site-wide calls to action so labels and URLs live in exactly one place. | weam_cta_url(), weam_cta('book'|'pilot', $where) and weam_ctas($where). |

### `wordpress/wp-content/themes/weam/page-templates`

*Selectable page templates for inner pages.*

| File | What it does | What it holds |
|---|---|---|
| `template-book-call.php` | Page template for /book-a-call/: short pitch plus the book-call lead form. | Template header comment, headline, and get_template_part for template-parts/form-lead.php with kind=book-call. |
| `template-integrations.php` | Page template for /integrations/: the full connector wall with category filters. | Header, the wall container used by integrations.js, and a closing CTA pair. |
| `template-pilot.php` | Page template for /request-a-pilot/: pilot scope plus the pilot lead form. | Template header comment, headline, and get_template_part for template-parts/form-lead.php with kind=pilot. |
| `template-product.php` | Page template for a single command-card deep-dive (royalty engine etc.) using the four-block anatomy. | Placeholders for: live sandbox, before/after, feature matrix (100 or fewer vs over 100), and a sticky CTA bar. Content comes from weam_module posts. |

### `wordpress/wp-content/themes/weam/template-parts`

*Reusable template parts: the hero and each home section.*

| File | What it does | What it holds |
|---|---|---|
| `form-lead.php` | Shared lead form markup used by the Book a call and Request a pilot pages. | Fields name, email, company, locations, optional stack/message, consent, and a hidden honeypot. $args['kind'] selects the endpoint. |
| `hero-connect.php` | Prints the Hero v2 scene: title, tool tiles, desk and monitor with dashboard, dollar bills, signal pills and the two CTAs. | Markup only. Data comes from inc/hero-data.php; behaviour from assets/js/hero.js; look from assets/css/hero.css. Tiles show logos from logos/tools or a text fallback. |
| `section-calculator.php` | Home section 6: the interactive leakage and hours-saved calculator. | Four sliders and the result panel. Maths happens in the calculator service; calculator.js only calls it. |
| `section-command-cards.php` | Home section 4: the six productised command cards (what Weam does, grouped). | Loops weam_command_cards(); each card shows a headline KPI and four capabilities. |
| `section-faq.php` | Home section 9: the FAQ, also emitted as FAQPage JSON-LD for search and AI answer engines. | Accordion built from weam_faq() and a matching JSON-LD script tag. |
| `section-final-cta.php` | Home section 10: the closing banner with the two paths (fastest proof, custom walkthrough). | Headline and the two CTAs. |
| `section-integrations-wall.php` | Home section 5: the connector wall, filled from the integrations service and filterable by category. | Empty containers plus data attributes that assets/js/integrations.js fills. |
| `section-leak-strip.php` | Home section 2: the numeric pain strip (loss-aversion hook) in three stat cards. | Reads weam_leak_stats() and prints the cards with their footnotes. |
| `section-pilot-path.php` | Home section 7: the four-step pilot timeline that makes the second CTA feel low-risk. | Four step cards. Durations are placeholders to confirm (see docs/CLAIMS_REGISTER.md). |
| `section-trust.php` | Home section 8: objection killers, three trust pillars about AI guardrails and audit readiness. | Reads weam_trust_pillars(). |
| `section-two-tiers.php` | Home section 3: the 100-or-fewer versus over-100 switcher that lets visitors self-segment. | Two tabs and two panels (full finance system vs intelligence layer on top). Small inline script toggles them. |

## services

*Python microservices. Each one has its own package, tests and README; shared code is in common/.*

### `services/assistant`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the assistant service, its guardrails and modes. | Endpoint, demo vs live mode, guardrail rules, env vars. |

### `services/assistant/assistant_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | The ask endpoint and the demo answer rules. | Intent rules (below deposits, exceptions, biggest shortfall, region) with citations, live-mode switch, guardrails. |
| `config.py` | Settings for the assistant. | anthropic_api_key (optional), model name, max output tokens. |
| `demo_data.py` | The fictional dataset the public demo answers from. | Six demo units with reported sales, system sales, deposits and a royalty rate. |
| `guardrails.py` | Input checks applied before any answer is produced. | clean() for length and control characters, check() for off-topic or override attempts. |
| `llm.py` | Optional live-model call. Imported lazily so the service runs without the SDK key. | answer_live(question, settings) using the Anthropic SDK with a strict system prompt and the demo dataset as context. |
| `main.py` | Creates the assistant FastAPI app. | build_app() and lazy module-level app. |
| `schemas.py` | Request and response models. | AskIn, Citation, AskOut. |

### `services/assistant/tests`

*Assistant tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_assistant.py` | Tests demo answers and guardrails. | Below-deposit question, region question, off-topic and override refusals, length limits. |

### `services/calculator`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the calculator service and its assumptions. | Endpoint, formula, the assumptions that must be validated before launch. |

### `services/calculator/calculator_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP route for the estimate. | POST /api/v1/calculator/estimate. |
| `config.py` | Calculator settings with the tunable assumptions. | understatement_pct, minutes_per_location_per_month, automation_share, pilot_threshold_usd. |
| `logic.py` | The calculation itself, in Decimal so money never suffers float rounding. | estimate(inputs, settings) returning plain numbers and labels. Pure function: easy to test. |
| `main.py` | Creates the calculator FastAPI app. | build_app() and a lazy module-level app for uvicorn. |
| `schemas.py` | Input bounds and output shape of the estimate endpoint. | EstimateIn (validated ranges), EstimateOut (numbers, path, assumptions, disclaimer). |

### `services/calculator/tests`

*Calculator tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_calculator.py` | Tests the maths and bounds of the calculator. | The $129,600 reference case, path switching, CTA hint, validation errors. |

### `services/common`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Explains the shared package and how services use it. | Purpose, module list, rule: no business logic here. |

### `services/common/tests`

*Tests for the shared package.*

| File | What it does | What it holds |
|---|---|---|
| `test_common_security.py` | Unit tests for the shared HMAC and internal-key helpers. | Valid signature, tampered body, expired timestamp. |

### `services/common/weam_common`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks weam_common as a package. | Version string. |
| `app_factory.py` | Builds a FastAPI app with the behaviour every service shares. | create_app(title, service): /health endpoint, X-Request-ID header on every response, JSON logging. |
| `config.py` | Base settings class every service extends. | Environment-driven fields with safe dev defaults: env, log_level, hmac_secret, internal_api_key. Aliased so they are read without a service prefix. |
| `db.py` | Creates SQLAlchemy engines the same way for every service. | make_engine(url): pool_pre_ping for Postgres, StaticPool + thread-safe flag for SQLite test databases. |
| `logging.py` | Configures JSON-formatted logging once per process. | setup_logging(level, service) and a small JSON formatter. |
| `security.py` | Authentication helpers for service-to-service calls and signed WordPress requests. | require_internal_key(settings) dependency factory, sign()/verify_signature() HMAC-SHA256 helpers with a replay window. |

### `services/integrations`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the integrations service and how to mark a connector live. | Endpoints, data file format, the honesty rule about status. |

### `services/integrations/data`

*Catalogue data file edited by the team (no database needed).*

| File | What it does | What it holds |
|---|---|---|
| `integrations.json` | The connector catalogue: categories and one entry per tool. | 34 tools with slug, logo (= logo file name), category, intended sync mode, status (all 'planned' until verified). |

### `services/integrations/integrations_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | Catalogue routes. | GET catalogue (with optional category filter) and GET one connector. |
| `config.py` | Settings: where the catalogue file is. | data_file path (overridable for tests). |
| `main.py` | Creates the integrations FastAPI app. | build_app() and lazy module-level app. |
| `repository.py` | Loads the JSON catalogue and turns raw entries into display objects. | load() and the status-to-label rule (only live connectors advertise a sync mode). |
| `schemas.py` | Response models. | Connector, Category, CatalogueOut. |

### `services/integrations/tests`

*Integrations tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_integrations.py` | Tests catalogue shape, filtering and the honest-status rule. | Counts, category filter, 404, planned connectors never advertise a sync mode. |

### `services/lead`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the lead service: endpoints, data stored, spam protection, env vars. | Endpoint table, behaviour rules, how to run and test. |

### `services/lead/lead_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP routes of the lead service. | build_router(settings, session_factory) returning the /api/v1/leads routes. |
| `config.py` | Lead service settings. | database_url (Postgres in prod), notify_url (internal URL of notify service, empty disables). |
| `main.py` | Creates the lead FastAPI app and wires database and routes. | build_app(settings=None) used by uvicorn (module-level app) and by tests. |
| `models.py` | SQLAlchemy tables for leads and tracking events. | Lead (contact, company, locations, size_tier, UTM, status) and Event (name, path, props). |
| `notify_client.py` | Tiny HTTP client that tells the notify service about a new lead. | send_lead(): POST with the internal key, 3 second timeout, never raises. |
| `schemas.py` | Request and response models (validation rules live here). | LeadIn with consent/honeypot rules, LeadOut, EventIn. |

### `services/lead/tests`

*Lead service tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_lead.py` | Tests the lead service end to end with an in-memory database. | Valid submissions, size tiers, honeypot, consent rule, events, admin auth. |

### `services/notify`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the notify service. | Internal endpoint, channels, env vars, why it is not public. |

### `services/notify/notify_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | The internal notification endpoint. | POST /internal/lead protected by the internal key; per-channel result report. |
| `config.py` | SMTP and Slack settings. | smtp_host/port/user/password, from address, team email, slack webhook. |
| `mailer.py` | Sends email over SMTP and posts to Slack, with one retry. | send_email() using smtplib, post_slack() using httpx, both wrapped in tenacity retries. |
| `main.py` | Creates the notify FastAPI app. | build_app() and lazy module-level app. |
| `schemas.py` | The payload the lead service sends. | LeadNotice. |
| `templates.py` | Text of the internal and acknowledgement emails, rendered with Jinja2. | Two Jinja templates as strings and render() helpers. |

### `services/notify/tests`

*Notify tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_notify.py` | Tests auth, templates and channel isolation using fakes instead of real SMTP. | Missing key rejected, both emails sent, one failing channel does not stop the other. |

### `services/reconciliation`

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Documents the matching rules and endpoints. | Endpoints, the three-way rule, tolerance, the reference example. |

### `services/reconciliation/reconciliation_service`

| File | What it does | What it holds |
|---|---|---|
| `__init__.py` | Marks the package. | Nothing. |
| `api.py` | HTTP routes of the reconciliation service. | sample, match and match-csv. |
| `config.py` | Settings. | Default tolerance percent. |
| `engine.py` | The three-way match algorithm. | match_unit() and match_all(): evidence selection, variance, royalty shortfall and flags, all in Decimal. |
| `main.py` | Creates the reconciliation FastAPI app. | build_app() and lazy module-level app. |
| `matching.py` | Fuzzy unit-name matching and CSV parsing helpers for messy franchisee exports. | canonical_unit() using rapidfuzz, parse_csv() using pandas. |
| `schemas.py` | Models for rules, unit-periods and results. | Rules, UnitPeriod, UnitResult, MatchRequest, MatchResponse, CsvRequest. |

### `services/reconciliation/tests`

*Reconciliation tests.*

| File | What it does | What it holds |
|---|---|---|
| `test_reconciliation.py` | Tests the match engine against the reference example and CSV input. | $6,550 variance case, clean match, disagreeing sources, CSV happy path and bad CSV. |

## infra

*Infrastructure configuration: Docker, nginx, Postgres, WordPress provisioning.*

### `infra/docker`

*Dockerfiles.*

| File | What it does | What it holds |
|---|---|---|
| `service.Dockerfile` | One Dockerfile that builds any Python service, selected with the SERVICE build argument. | Slim Python image, installs requirements.txt, copies services/common and the chosen service, runs uvicorn as a non-root user. |

### `infra/nginx`

*Gateway configuration.*

| File | What it does | What it holds |
|---|---|---|
| `default.conf` | Gateway: serves WordPress (PHP-FPM) and routes /api/v1/<service>/ to the right microservice. | Rate limits for form endpoints, security headers, one upstream per service. The notify service is deliberately not routed. |
| `weam-proxy.conf` | Shared proxy headers included by every /api/v1 location in the gateway config. | Host, client IP and forwarded-for headers plus timeouts. |

### `infra/postgres`

*Postgres init scripts.*

| File | What it does | What it holds |
|---|---|---|
| `init.sql` | Creates one Postgres database per data-owning service on first start. | CREATE DATABASE lead; (add more as services gain tables). |

### `infra/wordpress`

*WordPress container configuration and provisioning.*

| File | What it does | What it holds |
|---|---|---|
| `bootstrap.sh` | First-run WordPress provisioning script executed by the wpcli container. | wp core install, theme and plugin activation, creation of the site pages with their templates, front page and permalink settings. |
| `uploads.ini` | PHP limits for the WordPress container. | upload_max_filesize, post_max_size, memory_limit. |

## scripts

*PowerShell and Python helper scripts for developers.*

### `scripts`

*PowerShell and Python helper scripts for developers.*

| File | What it does | What it holds |
|---|---|---|
| `bootstrap-env.ps1` | Creates the Python virtual environment and installs requirements.txt. | Checks Python 3.11+, makes .venv, upgrades pip, installs requirements.txt, prints the activation command. |
| `check_logos.py` | Reports which logo files from logos/tools.txt are still missing. | Parses tools.txt, looks for each file (svg, png, webp) in logos/tools, checks logos/company/weam.*, prints a summary, exits 1 when anything is missing. |
| `dev-up.ps1` | Starts the full Docker stack (WordPress, databases, services, mail catcher). | Creates .env from .env.example if missing, runs docker compose up --build, prints the local URLs. |
| `run-service.ps1` | Starts one microservice locally with auto-reload, without Docker. | Sets PYTHONPATH to services/common plus the service, then runs uvicorn from the virtual environment. |
| `sync-logos.ps1` | Copies logos/ into the theme so a non-Docker or production build contains them. | Mirrors logos/tools and logos/company into wordpress/wp-content/themes/weam/assets/logos. |
| `test.ps1` | Runs every automated test (all services plus the shared package). | pytest from the project root using the virtual environment. |
| `wp-bootstrap.ps1` | One-time WordPress setup inside Docker: installs WP, activates the theme and plugin, creates pages. | Runs the wpcli container which executes infra/wordpress/bootstrap.sh. |

## tests

*Cross-service tests.*

### `tests`

*Cross-service tests.*

| File | What it does | What it holds |
|---|---|---|
| `README.md` | Explains the cross-service test layers and how to run them. | Unit tests live next to each service; this folder holds end-to-end smoke tests. |

### `tests/e2e`

*End-to-end smoke tests against the running stack.*

| File | What it does | What it holds |
|---|---|---|
| `test_gateway_smoke.py` | Smoke test of the real stack through the gateway. | Calculator round trip, catalogue availability, lead submission. |

### `tests/qa`

*Cross-cutting QA tests: environment, conventions, static checks of PHP/JS/CSS/nginx, security and capacity guards.*

| File | What it does | What it holds |
|---|---|---|
| `conftest.py` | Pytest fixtures for the cross-cutting QA tests. | `root` and `repo_files` session fixtures built on qa_helpers. |
| `qa_helpers.py` | Shared helpers for the cross-cutting QA tests. | ROOT path, repo file walker that skips caches and the virtualenv, read()/rel() helpers. |
| `test_environment.py` | Proves the Python environment is reproducible (Task 0.1). | Interpreter version, every requirements.txt pin installed and satisfied, every service app builds and answers /health. |
| `test_repo_conventions.py` | Keeps docs and code from drifting apart. | FILE/DOES/HOLDS header on every code file, FILE_GUIDE completeness, ENV_VARIABLES completeness, logo checklist vs catalogue. |
| `test_governance.py` | Verifies the governance files and git hygiene (Task 0.2). | CODEOWNERS coverage, CI gates, branch-naming doc, PR template, secrets never tracked. |

## .github

*GitHub configuration.*

### `.github/workflows`

*CI pipelines.*

| File | What it does | What it holds |
|---|---|---|
| `ci.yml` | GitHub Actions pipeline: lint, type-check and test on every push and pull request. | Python 3.12 job running ruff, mypy and pytest, plus a PHP syntax check of the theme and plugin. |

### `.github`

| File | What it does | What it holds |
|---|---|---|
| `CODEOWNERS` | Routes every pull request to the people who own the touched area. | Theme and plugin -> WordPress owners, services and tests -> Python owners, infra and CI -> ops. Placeholder teams until the remote exists. |
| `pull_request_template.md` | Pre-filled pull request description with the project's gates. | Checklist: tests, docs updated, claims register, two-CTA rule, no secrets or unlicensed logos. |

## Folders without files yet

* `services/assistant//`: Assistant service: the 'Ask Weam' AI Q&A widget. Runs on built-in demo data by default, on an LLM when an API key is set.
* `services/assistant/assistant_service//`: assistant_service Python package.
* `services/calculator//`: Calculator service: the leakage and hours-saved estimate behind the home-page calculator.
* `services/calculator/calculator_service//`: calculator_service Python package.
* `services/common//`: Shared Python package imported by every service (settings base, logging, app factory, security helpers, DB helper).
* `services/common/weam_common//`: The importable weam_common package.
* `services/integrations//`: Integrations service: serves the connector catalogue shown on the logo wall and integrations page.
* `services/integrations/integrations_service//`: integrations_service Python package.
* `services/lead//`: Lead service: receives Book a call and Request a pilot submissions and CTA events, stores them, triggers notifications.
* `services/lead/lead_service//`: lead_service Python package.
* `services/notify//`: Notify service: internal-only service that emails the team and the lead, and posts to Slack. Not exposed through the gateway.
* `services/notify/notify_service//`: notify_service Python package.
* `services/reconciliation//`: Reconciliation service: the three-way royalty match (franchisee report vs job system vs deposits). Demo sandbox now, core product engine later.
* `services/reconciliation/reconciliation_service//`: reconciliation_service Python package.
* `wordpress/wp-content/mu-plugins//`: Must-use plugins (always on).
* `wordpress/wp-content/plugins/weam-core//`: Weam Core plugin: settings, post types, shortcodes, signed proxy, schema.
* `wordpress/wp-content/themes/weam//`: The Weam WordPress theme (Hero v2 design).
