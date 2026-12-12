# Environment variables

Copy `.env.example` to `.env`. Never commit `.env`. In production use the host's secret store.

| Variable | Default | Secret | Read by | Meaning |
|---|---|---|---|---|
| `ENV` | dev | no | all services | environment label |
| `LOG_LEVEL` | INFO | no | all services | logging level |
| `HMAC_SECRET` | dev-hmac-secret | **yes** | all services | signature secret (equals `WEAM_HMAC_SECRET`) |
| `INTERNAL_API_KEY` | dev-internal-key | **yes** | lead, notify | service-to-service key |
| `WP_DB_NAME`, `WP_DB_USER` | wordpress, wp | no | WordPress, MySQL | WP database |
| `WP_DB_PASSWORD`, `WP_DB_ROOT_PASSWORD` | change-me | **yes** | WordPress, MySQL | WP database passwords |
| `WP_SITE_URL` | http://localhost:8080 | no | wpcli | site URL for install |
| `WP_ADMIN_USER`, `WP_ADMIN_PASSWORD`, `WP_ADMIN_EMAIL` | admin, change-me, admin@weam.local | **password** | wpcli | first admin |
| `WEAM_GATEWAY_URL` | http://gateway | no | plugin | server-side gateway URL |
| `WEAM_HMAC_SECRET` | change-me | **yes** | plugin | signs proxy requests |
| `WEAM_BOOKING_URL` | empty | no | theme, plugin, notify | https scheduling page: embedded on /book-a-call/, offered after a request and in the acknowledgement email; empty = none |
| `WEAM_CONTACT_EMAIL` | empty | no | theme, plugin | the address shown on the About page and as the security contact; empty shows nothing (no address is invented) |
| `WEAM_POSTAL_ADDRESS` | empty | no | theme, plugin | the postal address shown on the About page; empty shows nothing |
| `GA_MEASUREMENT_ID` | empty | no | theme, plugin | optional Google Analytics 4 id (`G-` and letters or digits). Loaded only after a visitor accepts usage counts; empty means only the site's own anonymous counts. Needs `googletagmanager.com` in the Phase 11 script policy when set |
| `WEAM_CSP_MODE` | enforce | no | plugin | Content-Security-Policy mode: `enforce`, `report` (log only) or `off`. Overrides Settings > Weam; the emergency switch if a policy ever blocks something it should not (`docs/SECURITY.md`). |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | weam, change-me | **password** | Postgres | DB account |
| `LEAD_DATABASE_URL` | sqlite:///./lead.db | **yes** | lead | SQLAlchemy URL |
| `LEAD_NOTIFY_URL` | empty | no | lead | notify base URL; empty disables notices |
| `LEAD_EVENTS_FLUSH_SECONDS` | 1.0 | no | lead | how often buffered tracking events are written to the database; 0 writes each event immediately (tests) |
| `LEAD_EVENTS_BATCH_SIZE` | 200 | no | lead | a full batch wakes the writer early |
| `LEAD_DEDUPE_MINUTES` | 10 | no | lead | the same email on the same form inside this window is one request (double clicks, retries); 0 = off |
| `LEAD_RETENTION_MONTHS` | 24 | no | lead | `python -m lead_service.retention` deletes leads older than this (run it daily from a scheduler) |
| `LEAD_EVENTS_RETENTION_DAYS` | 90 | no | lead | the same job deletes tracking events older than this |
| `LEAD_NOTIFY_WORKERS` | 4 | no | lead | threads that send notifications, separate from the threads that answer visitors; 0 = send on the request thread (tests) |
| `LEAD_NOTIFY_QUEUE_MAX` | 1000 | no | lead | notifications waiting beyond this are left for the retry sweep |
| `LEAD_NOTIFY_TIMEOUT_SECONDS` | 15 | no | lead | how long a background notification may wait for the notify service |
| `LEAD_RENOTIFY_SECONDS` | 60 | no | lead | how often unsent notifications are retried (0 = never) |
| `LEAD_RENOTIFY_MAX_ATTEMPTS` | 5 | no | lead | after this many real attempts a lead stays `failed` for a human (see `/api/v1/leads/admin/stats`) |
| `LEAD_SPIKE_PER_HOUR` | 30 | no | lead | e-mail/Slack alert when more leads than this arrive in one hour (0 = off) |
| `LEAD_SPIKE_CHECK_SECONDS` | 20 | no | lead | the hourly count is looked up at most this often |
| `LEAD_EVENTS_BUFFER_MAX` | 20000 | no | lead | hard bound on events waiting in memory; beyond it the oldest are dropped and counted (see `/api/v1/leads/admin/event-stats`) |
| `CALC_UNDERSTATEMENT_PCT` | 2.0 | no | calculator | expected under-reporting % (an assumption until a pilot confirms it) |
| `CALC_UNDERSTATEMENT_LOW_PCT` | 1.0 | no | calculator | low end of the range shown to visitors; must be <= expected |
| `CALC_UNDERSTATEMENT_HIGH_PCT` | 3.0 | no | calculator | high end of the range; must be >= expected |
| `CALC_MINUTES_PER_LOCATION_PER_MONTH` | 12 | no | calculator | manual reconciliation minutes |
| `CALC_AUTOMATION_SHARE` | 0.70 | no | calculator | expected share of reconciliation time that can be automated |
| `CALC_AUTOMATION_SHARE_LOW` | 0.50 | no | calculator | low end of the hours range (greater than 0, at most expected) |
| `CALC_AUTOMATION_SHARE_HIGH` | 0.85 | no | calculator | high end of the hours range (at least expected, at most 1) |
| `CALC_PILOT_THRESHOLD_USD` | 50000 | no | calculator | leakage above which Pilot is suggested |
| `INTEGRATIONS_DATA_FILE` | bundled json | no | integrations | alternate catalogue |
| `RECON_DEFAULT_TOLERANCE_PCT` | 1.0 | no | reconciliation | default tolerance |
| `RECON_MAX_UNITS` | 500 | no | reconciliation | most units one sandbox request (or csv) may carry; more is refused with 413/422 |
| `RECON_MAX_CSV_BYTES` | 200000 | no | reconciliation | largest csv text the demo reads (the gateway also limits the body to 300 KB) |
| `ASSISTANT_ANTHROPIC_API_KEY` | empty | **yes** | assistant | empty = demo mode |
| `ASSISTANT_MODEL` | claude-sonnet-5-5 | no | assistant | model name in live mode |
| `ASSISTANT_MAX_TOKENS` | 400 | no | assistant | output cap per live answer (cost guard) |
| `ASSISTANT_LIVE_TIMEOUT_S` | 8.0 | no | assistant | seconds before a model call is dropped (no retries); the visitor gets the polite fallback |
| `ASSISTANT_LIVE_DAILY_CAP` | 2000 | no | assistant | model calls per UTC day per process; cache hits do not count; when reached live mode falls back until the next day |
| `ASSISTANT_LIVE_MAX_CONCURRENT` | 6 | no | assistant | model calls in flight at once; more are answered at once with the fallback instead of queueing |
| `ASSISTANT_LIVE_CACHE_TTL_S` | 3600 | no | assistant | how long the same validated question keeps its answer without another model call |
| `NOTIFY_SMTP_HOST` | localhost (`mailhog` in compose) | no | notify | SMTP host |
| `NOTIFY_SMTP_PORT` | 1025 | no | notify | SMTP port |
| `NOTIFY_SMTP_USER` | empty | no | notify | SMTP user; empty = no STARTTLS/login (dev mail catcher) |
| `NOTIFY_SMTP_PASSWORD` | empty | **yes** | notify | SMTP password |
| `NOTIFY_FROM_EMAIL`, `NOTIFY_TEAM_EMAIL` | hello@/sales@weam.local | no | notify | addresses; the from address's domain is also what the service announces to the mail server |
| `NOTIFY_TEAM_EMAIL_SMB` | empty | no | notify | owner of leads with 100 or fewer locations (`full_system`); empty = `NOTIFY_TEAM_EMAIL` |
| `NOTIFY_TEAM_EMAIL_ENTERPRISE` | empty | no | notify | owner of leads with over 100 locations (`overlay`); empty = `NOTIFY_TEAM_EMAIL` |
| `NOTIFY_HUBSPOT_TOKEN` | empty | **yes** | notify | HubSpot private-app token (scope `crm.objects.contacts.write`); empty = no CRM push |
| `NOTIFY_HUBSPOT_BASE_URL` | https://api.hubapi.com | no | notify | only changed in tests |
| `NOTIFY_SLACK_WEBHOOK_URL` | empty | **yes** | notify | Slack incoming webhook |
| `GATEWAY_URL` | unset | no | tests/e2e | smoke-test target |
| `WEAM_ENV_FILE` | unset | no | all services | override which env file is read; empty = read none (tests set it empty so a developer .env cannot change results) |

Naming rule: service-specific variables are prefixed (`LEAD_`, `CALC_`, `INTEGRATIONS_`, `RECON_`, `ASSISTANT_`, `NOTIFY_`); shared ones (`ENV`, `LOG_LEVEL`, `HMAC_SECRET`, `INTERNAL_API_KEY`) are not.

## Generating and checking `.env`

```powershell
python scripts\gen_env.py                 # copies .env.example to .env with strong random secrets (never overwrites)
python scripts\check_env.py               # audit: placeholders, short secrets, linked values, missing variables
python scripts\check_env.py --production  # also rejects mailhog SMTP, http:// site URL, SQLite database
```

Linked values the generator keeps equal: `HMAC_SECRET` = `WEAM_HMAC_SECRET`; the password in `LEAD_DATABASE_URL` = `POSTGRES_PASSWORD`.
Where `.env` is read from: the current directory and the repository root, so `scripts\run-service.ps1` works from any folder.

## Production rule (enforced in code)

When `ENV` is `prod`, `production` or `staging`, every service **refuses to start** if `HMAC_SECRET` or `INTERNAL_API_KEY` is empty, a default (`dev-*`, `change-me`) or shorter than 24 characters.
The error names the variable, never the value.
