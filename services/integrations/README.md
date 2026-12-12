# integrations service

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/integrations/catalogue?category=&status=` | Items, categories (with counts) and `counts` {live, beta, on_request, total} for the whole catalogue; live first, then beta, then on request |
| GET | `/api/v1/integrations/{slug}` | One connector |

Data lives in `data/integrations.json`; the one-page view of it is `docs/INTEGRATION_STATUS.md` (generated: `python scripts/catalogue_report.py --write`).
**Every connector ships as `planned`.** What visitors may be told is decided in `repository.py`:

* `planned` and `live` without proof show **On request**; `beta` shows **Beta**; nothing but a connector that is `live` **and** `verified` shows its sync mode (Real-time, Daily, Scheduled) and counts as live.
* The API returns `sync_mode: null` for everything that is not live and verified, so the intended mode of an unfinished connector can never reach a page.
* `verified: true` needs `verified_on` (a real date, not in the future) and `evidence` (where the production sync can be seen; never published).
* A file that breaks a rule stops the service from starting; if it is broken while running, the last good copy keeps being served and the problem is logged. The file is parsed once and again only when it changes.

The `logo` field is the logo file name: `logos/tools/<logo>.svg` (both QuickBooks entries share `quickbooks`). WordPress reads this API through the gateway, server side, and caches it for 5 minutes (`inc/catalogue.php`).
