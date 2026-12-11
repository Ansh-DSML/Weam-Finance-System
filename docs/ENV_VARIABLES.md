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
| `WEAM_BOOKING_URL` | empty | no | theme (planned) | scheduling embed URL |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | weam, change-me | **password** | Postgres | DB account |
| `LEAD_DATABASE_URL` | sqlite:///./lead.db | **yes** | lead | SQLAlchemy URL |
| `LEAD_NOTIFY_URL` | empty | no | lead | notify base URL; empty disables notices |
| `CALC_UNDERSTATEMENT_PCT` | 2.0 | no | calculator | assumed under-reporting % |
| `CALC_MINUTES_PER_LOCATION_PER_MONTH` | 12 | no | calculator | manual reconciliation minutes |
| `CALC_AUTOMATION_SHARE` | 0.70 | no | calculator | share automatable |
| `CALC_PILOT_THRESHOLD_USD` | 50000 | no | calculator | leakage above which Pilot is suggested |
| `INTEGRATIONS_DATA_FILE` | bundled json | no | integrations | alternate catalogue |
| `RECON_DEFAULT_TOLERANCE_PCT` | 1.0 | no | reconciliation | default tolerance |
| `ASSISTANT_ANTHROPIC_API_KEY` | empty | **yes** | assistant | empty = demo mode |
| `ASSISTANT_MODEL` | claude-sonnet-5-5 | no | assistant | model name in live mode |
| `ASSISTANT_MAX_TOKENS` | 400 | no | assistant | output cap per live answer (cost guard) |
| `NOTIFY_SMTP_HOST` | localhost (`mailhog` in compose) | no | notify | SMTP host |
| `NOTIFY_SMTP_PORT` | 1025 | no | notify | SMTP port |
| `NOTIFY_SMTP_USER` | empty | no | notify | SMTP user; empty = no STARTTLS/login (dev mail catcher) |
| `NOTIFY_SMTP_PASSWORD` | empty | **yes** | notify | SMTP password |
| `NOTIFY_FROM_EMAIL`, `NOTIFY_TEAM_EMAIL` | hello@/sales@weam.local | no | notify | addresses |
| `NOTIFY_SLACK_WEBHOOK_URL` | empty | **yes** | notify | Slack incoming webhook |
| `GATEWAY_URL` | unset | no | tests/e2e | smoke-test target |

Naming rule: service-specific variables are prefixed (`LEAD_`, `CALC_`, `INTEGRATIONS_`, `RECON_`, `ASSISTANT_`, `NOTIFY_`); shared ones (`ENV`, `LOG_LEVEL`, `HMAC_SECRET`, `INTERNAL_API_KEY`) are not.
