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
| PHP / MySQL / Composer | not installed at start. Plan: portable PHP + SQLite WordPress under `C:\Users\ansh\weam-tools\` |
| Docker | present on the machine but **forbidden** |

Baseline at start: `27 passed, 3 skipped`, ruff clean.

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

(filled in as tasks complete, see section 7)

## 7. Task log

(each task: what changed, tests added, stress findings, what remains)
