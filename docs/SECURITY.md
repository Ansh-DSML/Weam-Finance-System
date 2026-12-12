# Security runbook (Phase 11)

What protects the site, how to change it safely, what to do every week, and what only a person can do. Every statement on the public Security page has an owner and evidence in
`docs/CLAIMS_REGISTER.md` (table S1-S13); this file is the operating side of the same promises.

## 1. What is in place (and the test that proves it)

| Layer | What it does | Where | Test |
|---|---|---|---|
| Gateway headers | `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy` (no camera, microphone, location, payment, USB), `Cross-Origin-Opener-Policy: same-origin`, HSTS on HTTPS only, no server or PHP version | `infra/nginx/weam-headers.conf`, `weam-http.conf` | `test_security.py` (every kind of route) |
| Content-Security-Policy | Browsers run only our own scripts and styles; no inline script, no `eval`, no outside host unless a Setting adds it | `weam-core/includes/class-weam-security.php` | `test_security.py` (header in 3 modes; a real Chrome crawl of 18 pages with zero violations; a control that proves the browser would report one) |
| Sign-in protection | 10 password attempts a minute per address (burst 5), one error message for a wrong user or password, no list of user names (REST, `?author=`, sitemap), application passwords off, XML-RPC off | `weam-php.conf`, `mu-plugins/weam-hardening.php` | `test_security.py` |
| Admin allow-list | Optional: `/wp-admin` and `/wp-login.php` only from listed addresses (the two files the public forms use stay open) | `geo $weam_admin_ok` in `weam-http.conf` | static test + manual check (section 4) |
| Internal routes | `/api/v1/leads/admin/*` is a 404 at the gateway; notify is not routed; the lead service itself needs the internal key | `weam-server.conf` | `test_security.py`, `tests/e2e/test_gateway_smoke.py` |
| Input bounds | Every request model has a limit on text, lists, objects and numbers; hostile bodies get a 4xx, never a 5xx | `services/*/schemas.py` | `tests/qa/test_input_bounds.py` |
| Dependencies | `pip-audit` on `requirements.txt` in CI, Dependabot weekly, every requirement has an upper bound | `.github/workflows/ci.yml`, `.github/dependabot.yml` | `test_security.py` (static), CI |
| Secrets | A scanner for credential shapes plus "no value from the real `.env` appears anywhere else"; `.env` is ignored by git | `scripts/scan_secrets.py` | `test_scan_secrets.py` (29), CI |
| Backups | One archive a day: both databases and the uploads folder, checksums, 30-day pruning, restore drill | `scripts/backup.py` | `test_backup.py` (17, including a drill on the real local database) |
| Updates | WordPress security releases (minor) install themselves; major core, plugins and themes do not | `weam-hardening.php` | static test |
| Plugins | Only `weam-core` is active; the unused defaults (`akismet`, `hello`) are deleted by the bootstrap | `infra/wordpress/bootstrap.sh` | `test_security.py` |

## 2. The Content-Security-Policy

The policy is built in PHP because two parts depend on Settings; the rest is fixed.

| Directive | Value | Why |
|---|---|---|
| `default-src` | `'self'` | anything not listed below comes from this site only |
| `script-src` | `'self'` (+ `https://www.googletagmanager.com` only when a valid Google Analytics id is set) | no inline script and no `eval`: an injected `<script>` cannot run |
| `style-src` | `'self'` | no `<style>` blocks |
| `style-src-attr` | `'unsafe-inline'` | the hero places about 100 generated shapes with `style="left:..;top:.."`. A style attribute cannot run code, and scripts stay locked. Moving them into classes is possible later and would let this line go. |
| `img-src` | `'self' data:` (+ Google Analytics hosts when set) | logos and pictures are ours |
| `font-src`, `manifest-src` | `'self'` | fonts are self-hosted |
| `connect-src` | `'self'` (+ Google Analytics hosts when set) | the site talks only to its own gateway |
| `frame-src` | the booking page host (`https://host` only, from Settings > Booking link), otherwise `'none'` | the Book a call page embeds the scheduling page |
| `frame-ancestors` | `'none'` | nobody can frame the site (clickjacking) |
| `base-uri`, `form-action` | `'self'` | an injected `<base>` or form cannot send people elsewhere |
| `object-src`, `worker-src` | `'none'` | no plug-ins, no workers |
| `upgrade-insecure-requests` | only on HTTPS requests | stray `http://` links are upgraded in production, not on local `http://localhost` |
| `report-uri` | `/csp-report` | the gateway answers 204 and logs the request, limited to 10 a second per address |

**Not sent** to a signed-in editor (the admin bar needs inline code), on `/wp-admin/` or on the login page.

**Rolling out a change** (a new outside service, for example an analytics vendor): set Settings > Weam > Content Security Policy to **Report only**, use the site for a day, read the `/csp-report` lines in
the gateway access log (or open the browser console), add the one host the change needs to `class-weam-security.php`, extend `tests/qa/test_security.py` with it, set the mode back to **Enforce**.
`WEAM_CSP_MODE=off|report|enforce` overrides the setting (an emergency switch that needs no admin login: set the variable and restart PHP).

## 3. Sign-in and admin

* **Two-factor sign-in (HUMAN, before launch).** WordPress has no built-in second factor. Pick one maintained plugin that supports authenticator apps (for example the two-factor plugin from the WordPress core team),
  review it as a new dependency, install it, require it for every administrator and editor, and keep the printed recovery codes in the company password manager. Application passwords are off on purpose: they would bypass it.
* **IP allow-list.** In `infra/nginx/weam-http.conf` change `default 1;` to `default 0;` and list the office or VPN addresses (`203.0.113.0/24 1;`), then reload nginx. The block applies to `/wp-login.php` and
  everything under `/wp-admin/` except `admin-ajax.php` and `admin-post.php`. **It sees the address of whoever connects to this gateway: behind a CDN or load balancer that is the proxy until the real-address
  setting below is in place.**
* **LAUNCH BLOCKER (Phase 13): `set_real_ip_from`.** Behind a CDN or load balancer every visitor looks like one address, so the per-address limits (pages, forms, login, assistant) either throttle everyone together
  or protect no one, and the allow-list is meaningless. Add `set_real_ip_from <proxy range>; real_ip_header X-Forwarded-For; real_ip_recursive on;` to `weam-http.conf` for the proxy's published ranges before launch.
* **Strong passwords and accounts.** One named account per person, no shared "admin", the account called `admin` renamed or removed after the first real administrator exists, passwords from the password manager.
* **Production settings.** `WP_ENVIRONMENT_TYPE=production` makes `weam-hardening.php` force HTTPS for sign-in (`FORCE_SSL_ADMIN`) so the cookies are marked secure; the gateway tells PHP that a request was HTTPS when
  the proxy in front says so (`X-Forwarded-Proto`), and sends HSTS (one year, `includeSubDomains`, no `preload`: that is a one-way door for the owner to decide).

## 4. Checks you can run

```
python scripts/scan_secrets.py                      # credentials in the repository (also in CI)
python -m pip_audit -r requirements.txt             # known vulnerable packages (also in CI)
GATEWAY_URL=http://localhost:8080 python -m pytest tests/qa/test_security.py -k "not browser and not no_page and not whole_site and not really and not hero_scene"
```
To prove the admin allow-list by hand once: in the local nginx copy under `~/weam-tools/run/nginx/conf/snippets/weam-http.conf` set `default 0;`, `nginx -s reload`, then `curl -i http://localhost:8080/wp-login.php`
must answer 403 and `/wp-admin/admin-ajax.php` must not. Put the value back and run `python scripts/local_stack.py reload`.

## 5. Backups and the restore drill

* **Daily:** `python scripts/backup.py backup --dest <folder> --wp-mysql --lead-db "$LEAD_DATABASE_URL" --uploads wordpress/wp-content/uploads` (production uses `mysqldump` and `pg_dump`; the
  passwords travel in `MYSQL_PWD` and `PGPASSWORD`, never on a command line). Run it from the host's scheduler (cron or a systemd timer) at a quiet hour. The tool verifies the archive it just wrote and prunes anything
  older than 30 days (the newest is always kept). Local stack: `--wp-sqlite auto --lead-db sqlite:///C:/Users/<you>/weam-tools/data/lead.db`.
* **Store it** off the web server, encrypted at rest, with its own access list: the archive contains leads (names, emails, messages). A backup is personal data too: the 30-day pruning is part of the retention promise.
* **Restore drill (once before launch, then every quarter).** `python scripts/backup.py drill <archive>` restores into a temporary folder, re-checks every checksum, runs SQLite's integrity check and compares
  row counts with the manifest. For production dumps the drill checks the dump files; **the full drill (HUMAN) restores them into a scratch MySQL and PostgreSQL, points a staging copy of the site at them
  and opens the home page, the forms and a lead**. Write the date and the result at the end of this file.
* **Restoring for real:** `python scripts/backup.py restore <archive> --into <empty folder>` then copy the pieces into place (stop the site, load the dump or copy the SQLite file, copy `uploads/`, start the site,
  run `python scripts/local_stack.py status` or the health checks). The tool never writes into a live site by itself.

Restore drill log:

| Date | Archive | Where restored | Result | By |
|---|---|---|---|---|
| 2026-12-12 | local stack archive (WordPress + lead databases) | temporary folder on the development laptop | PASS: checksums, integrity check and row counts all match | automated (`test_backup.py`) |
| _before launch_ | production archive | scratch MySQL, PostgreSQL and staging site | _HUMAN: not done yet_ | |

## 6. Weekly review (15 minutes, a named person)

1. Read the Dependabot pull requests and the CI `security` job result. Merge security fixes the same day; read the change notes for anything major.
2. In WordPress: Dashboard > Updates. Minor core security releases have already installed themselves. Review any plugin or theme update (the site should have one active plugin, `weam-core`) before applying it on staging first.
3. Settings > Weam: contact details, Google Analytics id, booking link, Content Security Policy mode (should read Enforce), AI crawler policy. Check nobody changed them.
4. Users: list who can sign in; remove leavers the same day; check that every administrator has the second factor.
5. Gateway access log: count 429 answers by address, look for a single address probing `/wp-login.php` or `/csp-report` floods; add an address to a block list at the CDN if needed.
6. `python scripts/backup.py verify <newest archive>`; confirm yesterday's archive exists.
7. Rotate on a schedule or on suspicion: `INTERNAL_API_KEY`, `HMAC_SECRET` / `WEAM_HMAC_SECRET` (change both sides together), the WordPress database password, SMTP and CRM tokens. Rotating = generate (`python scripts/gen_env.py`), update the host's secret store, restart, delete the old value everywhere.

## 7. Privacy

The privacy notice (`/privacy/`) lists what the forms collect, what the usage counts are and when they happen, retention (24 months for requests, 90 days for counts), the kinds of processors (hosting, email,
CRM and team chat, analytics, AI provider) and how to ask for deletion. Names of real vendors are added to that page when each is switched on (claims row 30). The AI provider line says only what our code does:
it receives the typed question and made-up demo data, never form details. **A promise about what a provider does with data ("not used to train models", on the Security page) must match the signed contract; until it does it
is row S7 in the claims register, marked unverified.** Retention is enforced by commands (`docs/LEAD_PIPELINE.md`); running them on a schedule on the live host is HUMAN.

## 8. Needs a person (not done by code)

| Item | Why a person |
|---|---|
| Two-factor plugin chosen, installed, enforced | a dependency decision and everyone's phones |
| Admin address list | only the company knows its office and VPN addresses |
| `set_real_ip_from` for the real proxy | only known once hosting is chosen (Phase 13) |
| Full restore drill on production dumps | needs the real database servers |
| Encrypted off-site storage for backups | a hosting choice |
| Provider contract wording for "not used to train models" | legal |
| Named owners for the S1-S13 rows | the team does not exist in the repository |
| HSTS preload | a one-way door; decide after a month of clean HTTPS |
| Penetration test by an outside party | before any claim of a "tested" or "audited" kind, and independent of this document |
