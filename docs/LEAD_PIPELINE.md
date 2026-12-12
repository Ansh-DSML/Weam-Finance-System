# Lead pipeline (Phase 4)

What happens to a request from the moment a visitor presses the button, and what to do when something goes wrong.

```
browser  ->  nginx (forms limit 10/min per address, burst 10)  ->  lead service  ->  PostgreSQL           (the lead is safe here first)
                                                                      |
                                                                      +-> notification workers (4 threads, bounded queue of 1000)
                                                                              |
                                                                              +-> notify service -> team email (routed by size) | acknowledgement email | Slack | HubSpot
```

The visitor gets their answer as soon as the lead is stored (about 10 ms of work). Everything after that happens on separate threads, so a slow or dead
notification service can never slow the form.

## States of a lead's notification (`notify_status`)

| State | Meaning | What happens next |
|---|---|---|
| `pending` | stored, notification not finished (yet) | workers send it; if the queue was full or the service restarted, the retry sweep (every 60 s) sends it |
| `sent` | every configured channel succeeded | nothing |
| `partial` | some channels sent, some failed (`notify_result` says which) | the sweep retries **only the failed channels**, so the visitor never gets a second acknowledgement |
| `failed` | no channel succeeded | retried by the sweep, up to `LEAD_RENOTIFY_MAX_ATTEMPTS` real attempts, only for leads younger than 24 hours |
| `disabled` | `LEAD_NOTIFY_URL` is empty | nothing (development) |

A circuit breaker pauses calls for 30 seconds after 5 failures in a row. While it is open, no retry attempts are used up, so a long notify outage does not
make leads give up: they are sent when the service is back. (Verified live: notify killed, 8 leads submitted, visitors answered in ~300 ms, notify restarted,
all 8 delivered within 90 seconds, exactly one team email and one acknowledgement each.)

## Rules the service applies to every request

* Honeypot field `website` filled: fake success, nothing stored.
* Names and company are one line, control characters removed (no email header injection); email lower-cased; only the five `utm_*` keys are kept, 100 characters each.
* The same email on the same form within `LEAD_DEDUPE_MINUTES` (10) returns the first lead's id and sends nothing again.
* 422 answers carry `errors: {field: plain sentence}`; the visitor's input is never echoed back.
* Over 100 locations = `overlay` (enterprise owner), otherwise `full_system` (SMB owner). Routing addresses: `NOTIFY_TEAM_EMAIL_ENTERPRISE` / `_SMB`, falling back to `NOTIFY_TEAM_EMAIL`.

## Two ways in, one set of rules

| Route | Who uses it | Protection |
|---|---|---|
| `POST /api/v1/leads/{book-call,pilot}` | the browser (forms.js) | nginx `forms` limit; honeypot; consent |
| `POST /wp-json/weam/v1/lead/{kind}` -> `POST /api/v1/leads/signed/{kind}` | server-side callers through WordPress | the same nginx `forms` limit on the WordPress route; HMAC-SHA256 over `timestamp.body` (`X-Weam-Timestamp`, `X-Weam-Signature`), 5 minute window, secret shared as `HMAC_SECRET` = `WEAM_HMAC_SECRET`; WordPress refuses to sign with an empty secret |

Decision (Task 4.4): the proxy is **kept and enforced**. The browser posts directly (one origin, no PHP worker used), the proxy exists for server-side form handlers and
previews. An unsigned call to the signed route is rejected (401), as are wrong-secret, tampered-body, stale and future-dated signatures. PHP and Python signatures are
tested to be byte-identical (including non-ASCII bodies).

## Operations

| Task | Command |
|---|---|
| Create / upgrade the database | `cd services/lead && alembic upgrade head` (production refuses to start on an un-migrated database) |
| New migration after changing `models.py` | `cd services/lead && alembic revision --autogenerate -m "what changed"` (a test fails if models and migrations disagree) |
| Delete old data (run daily) | `python -m lead_service.retention` (leads older than `LEAD_RETENTION_MONTHS`, events older than `LEAD_EVENTS_RETENTION_DAYS`); `--dry-run` counts only |
| Erase one person on request | `python -m lead_service.retention --erase-email someone@example.com` |
| Look at the health of notifications | `GET /api/v1/leads/admin/stats` with `X-Internal-Key`, **sent to the lead service itself (port 8001), not the public gateway, which answers 404 for `/admin/`** (counts by state, leads in the last hour, worker queue) |
| Retry now instead of waiting | `POST /api/v1/leads/admin/renotify` with `X-Internal-Key` |
| Run the whole thing locally with real PostgreSQL, no Docker | `python scripts/local_stack.py up --postgres` |

Alerts: more than `LEAD_SPIKE_PER_HOUR` (30) leads in one hour sends one email (and Slack message) to the team address; it fires at most once an hour.

## Needs a human (cannot be done from this repository)

* Email provider account, SPF / DKIM / DMARC records on the real domain, real `NOTIFY_SMTP_*` values.
* Slack incoming webhook URL (`NOTIFY_SLACK_WEBHOOK_URL`) and a HubSpot private-app token (`NOTIFY_HUBSPOT_TOKEN`, scope `crm.objects.contacts.write`). The code is tested
  against a simulated HubSpot (request shape, upsert by email, retries); the first real lead must be checked in HubSpot by a person ("lead appears in CRM with UTM and source").
* The scheduling tool URL (`WEAM_BOOKING_URL`, https). Its host must be allowed in the Content-Security-Policy `frame-src` (Task 11.2).
* A scheduler for the daily retention job (cron, a GitHub Actions schedule or the host's job runner) and a decision on the retention periods (the defaults are 24 months and 90 days).
* Privacy notice wording that states those periods (Task 11.4).
* Real-client-IP configuration at the edge (`set_real_ip_from`), otherwise the per-address form limit sees only the CDN (Task 13.1, also in `docs/CAPACITY_PLAN.md`).
