# lead service

Handles the site's only two conversion actions, and the funnel events around them. Full flow, states and runbook: `docs/LEAD_PIPELINE.md`.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/leads/book-call` | Book a call request |
| POST | `/api/v1/leads/pilot` | Request a pilot |
| POST | `/api/v1/leads/signed/{kind}` | Same, but needs `X-Weam-Timestamp` + `X-Weam-Signature` (HMAC); used by the WordPress proxy |
| POST | `/api/v1/leads/events` | Funnel events from `tracking.js` (buffered, written in batches) |
| GET | `/api/v1/leads/admin/list` | Internal list with notification state, UTM and source, needs `X-Internal-Key` |
| GET | `/api/v1/leads/admin/stats` | Notification states, leads in the last hour, worker queue |
| POST | `/api/v1/leads/admin/renotify` | Run the notification retry pass now |
| GET | `/api/v1/leads/admin/funnel`, `/admin/event-stats` | Funnel numbers and event writer counters |
| GET | `/health` | Liveness |

Rules: honeypot field `website` must be empty (bots get a fake success and nothing is stored); `consent` must be true; `locations <= 100` is `full_system`, otherwise `overlay`;
the same email on the same form within `LEAD_DEDUPE_MINUTES` is one request. Validation answers (422) include `errors` with one plain sentence per field.
After saving, notification runs on its own worker threads; failures never break the form and are retried (`notify_status`, `notify_result`).

Database: `LEAD_DATABASE_URL`. Development creates the tables itself; `ENV=prod|production|staging` requires `alembic upgrade head` first (the service refuses to start otherwise).
Migrations live in `migrations/`; `python -m lead_service.retention` deletes data past its retention period.

Env: see `docs/ENV_VARIABLES.md` (`LEAD_*`, plus the common `HMAC_SECRET`, `INTERNAL_API_KEY`).
Run: `scripts/run-service.ps1 lead`. Test: `pytest services/lead` (the Postgres tests use the embedded server from `pixeltable-pgserver`, no Docker).
