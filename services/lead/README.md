# lead service

Handles the site's only two conversion actions.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/v1/leads/book-call` | Book a call request |
| POST | `/api/v1/leads/pilot` | Request a pilot |
| POST | `/api/v1/leads/events` | Funnel events from `tracking.js` (cta_click, hero_complete, lead_submitted) |
| GET | `/api/v1/leads/admin/list` | Internal list, needs `X-Internal-Key` |
| GET | `/health` | Liveness |

Rules: honeypot field `website` must be empty (bots get a fake success and nothing is stored); `consent` must be true;
`locations <= 100` is tagged `full_system`, otherwise `overlay`. After saving, `notify` is called in the background (failures never break the form).

Env: `LEAD_DATABASE_URL`, `LEAD_NOTIFY_URL`, plus the common `INTERNAL_API_KEY`.
Run: `scripts/run-service.ps1 lead`. Test: `pytest services/lead`.
