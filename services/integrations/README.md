# integrations service

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/integrations/catalogue?category=` | Items plus categories for the wall |
| GET | `/api/v1/integrations/{slug}` | One connector |

Data lives in `data/integrations.json`. **Every connector ships as `planned`.** Change a connector to `live` (and `verified: true`) only
after it syncs for real in production; the site then shows its sync mode (Real-time, Daily, Scheduled). Anything not live shows as "On request".
The `logo` field is the logo file name: `logos/tools/<logo>.svg` (both QuickBooks entries share `quickbooks`).
