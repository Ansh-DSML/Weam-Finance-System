# API contracts

Base path: `/api/v1/<service>/...`. JSON in, JSON out. Errors: `{"detail": "..."}` or FastAPI validation list with HTTP 422. All services expose `GET /health`.

## lead

`POST /api/v1/leads/book-call` and `/pilot` (201)
```json
{"name":"Dana Cole","email":"dana@brand.com","company":"Brand Co","locations":120,"message":null,
 "stack":["QuickBooks","ServiceTitan"],"consent":true,"website":"","utm":{"utm_source":"ads"},"source_path":"/"}
```
Response: `{"id":"9f...","status":"received","size_tier":"overlay","next_step":"Thanks. We will email you shortly..."}`.
Rules: `consent` must be true; `website` (honeypot) must be empty, otherwise `id` is `"ignored"` and nothing is stored; `locations` 1-5000; `size_tier` = `full_system` if locations <= 100.

`POST /api/v1/leads/events` (204): `{"name":"cta_click","path":"/","props":{"cta":"book"}}`; name matches `^[a-z_]{2,40}$`; props under 1000 chars.

`GET /api/v1/leads/admin/event-counts?days=7` header `X-Internal-Key`: `{"events":{"calc_used":{"count":12,"sessions":9}}}`.

`GET /api/v1/leads/admin/report?days=7` (1 to 90) header `X-Internal-Key`: the four dashboards in one answer, from visitors who accepted usage counts only:
`{"days":7,"truncated":false,"hero":{"viewed":10,"completed":4,"completion_rate_pct":40.0},"cta_split":{"total_clicks":4,"by_cta":{"book":{"clicks":3,"share_pct":75.0,"top_places":{"hero":2}}}},
"forms":{"started":4,"submitted":2,"completion_rate_pct":50.0,"error_events":1,"sessions_with_cta_click":4,"cta_to_form_start_pct":100.0},"calculator":{"uses":3,"sessions":2,"of_hero_viewers_pct":20.0,"sandbox_runs":1,"assistant_questions":0}}`.
A rate is `null` (never 0) when nobody could have done the step; `truncated` means the 200,000-row cap was hit and the numbers are a lower bound. `python scripts/analytics_report.py` prints it. Internal only.

`GET /api/v1/leads/admin/list` header `X-Internal-Key`: last 200 leads (id, kind, company, locations, size_tier, status).

## calculator

`GET /api/v1/calculator/estimate?locations=120&avg_unit_revenue=900000&royalty_rate_pct=6&close_days=20` (what the page uses) or `POST /api/v1/calculator/estimate` with the same four fields as JSON.
`close_days` is optional (default 20). GET answers carry `Cache-Control: public, max-age=600`; the gateway caches them keyed on the four inputs only (`X-Cache: HIT`). POST and errors are never cached.
```json
{"locations":120,"avg_unit_revenue":900000,"royalty_rate_pct":6,"close_days":20}
```
Response:
```json
{"annual_leakage_usd":129600,"annual_leakage_low_usd":64800,"annual_leakage_high_usd":194400,
 "hours_reclaimed_per_quarter":50,"hours_reclaimed_low":36,"hours_reclaimed_high":61,
 "recommended_path":"overlay","recommended_path_label":"Intelligence layer on top of your systems","recommended_cta":"pilot",
 "assumptions":{"understatement_pct":2.0,"understatement_low_pct":1.0,"understatement_high_pct":3.0,"minutes_per_location_per_month":12.0,"automation_share":0.7,"automation_share_low":0.5,"automation_share_high":0.85},
 "formula":[{"label":"Annual leakage","value":"$6,480,000 x 2% = $129,600 (range $64,800 to $194,400)"}],
 "disclaimer":"Illustrative estimate assuming 2% of royalty-bearing sales go unreported. Your real figure comes from the pilot."}
```
`formula` has six readable steps built from the same numbers as the result. Bounds: locations 1-2000, revenue 100k-10M, rate 0.5-15, close_days 1-60; a 422 names each bad field in `errors`.

## integrations

`GET /api/v1/integrations/catalogue?category=field_service&status=live` -> `{"categories":[{"key","label","count"}],"items":[{"slug","logo","name","category","status","sync_mode","sync_label","verified_on"}],"counts":{"live","beta","on_request","total"}}`
`GET /api/v1/integrations/{slug}` -> one item or 404.
`status` is what the public may be told: `live` (only when the file says live **and** verified), `beta`, or `on_request`. `sync_mode` and `verified_on` are `null` unless `live`; `sync_label` is "On request", "Beta", or the mode when live.
`counts` always describe the whole catalogue, even when the items are filtered. Answers carry `Cache-Control: public, max-age=60` and are cached by the gateway.

## reconciliation

`GET /api/v1/reconciliation/sample` -> demo request body (the three-unit example behind the royalty sandbox; cached by the gateway for 10 minutes).
`POST /api/v1/reconciliation/match`
```json
{"rules":{"royalty_pct":"6","tolerance_pct":"1.0"},
 "units":[{"unit":"Unit 042","period":"2026-10","reported":"118400","system":"124950","deposits":"124950"}]}
```
Response item: `status` (`matched`|`variance`|`needs_review`), `evidence`, `variance`, `variance_pct`, `royalty_reported`, `royalty_expected`, `royalty_shortfall`, `flags[]`; plus `summary`.
`POST /api/v1/reconciliation/match-csv` `{"rules":{...},"csv_text":"unit,period,reported,system,deposits\n..."}`.
Money is sent and returned as strings/decimals, never floats.

Public demo limits (the sandbox is open to anyone, so it is bounded): at most `RECON_MAX_UNITS` (500) units per request and `RECON_MAX_CSV_BYTES` (200,000) bytes of csv; amounts up to 10^12; the gateway
also limits the body to 300 KB and each address to 60 calls a minute (burst 20, zone `sandbox`). Too many units or too large a file -> **413**; an unreadable row, a missing column or an empty file -> **422**
with a plain sentence in `detail` (`"detail": "The csv is missing columns: reported."`), never a stack trace. csv amounts may carry `$` and thousands commas. Nothing sent is stored or logged.

## assistant

`POST /api/v1/assistant/ask` `{"question":"Which units reported below their deposits?"}` (3 to 500 characters) ->
```json
{"answer":"3 of 6 demo units reported more than 1% below ...","citations":[{"label":"Unit 042","ref":"Unit 042, South: reported $118,400, system $124,950, deposits $124,950"}],"mode":"demo","intent":"below_evidence"}
```
`mode` is `demo` (a rule answered), `live` (the model answered and the answer passed the data check) or `guarded` (nothing was answered: `intent` is `off_topic`, `unsafe` or `no_data`; `citations` is empty).
`ref` is for humans: the row or rule the answer comes from. The question text is never stored or logged. 422 for a question under 3 or over 500 characters; 429 from the gateway after
20 questions a minute from one address (burst 5); 413 for a body over 8 KB. Only demo data is ever used: the widget says "Demo data. Not your numbers."

## notify (internal, not routed by the gateway)

`POST /internal/lead` header `X-Internal-Key` with the lead summary -> `{"team_email":"sent","ack_email":"sent","slack":"sent"}` (each value `sent` or `failed: <ErrorName>`).

## WordPress fallback

`POST /wp-json/weam/v1/lead/{book-call|pilot}`: forwards to the gateway with HMAC headers `X-Weam-Timestamp`, `X-Weam-Signature`. Enforcement is plan task 4.4.

## Gateway-only routes (Phase 11)
* `POST /csp-report`: browsers report a blocked script or style here. Always `204 No Content`, answered by nginx (no PHP, no service), 10 a second per address (burst 20). Nothing reads the body; the access log is the record.
* `GET|POST /api/v1/leads/admin/*`: **404 at the gateway**, whatever the headers. The admin routes above (`stats`, `renotify`, `funnel`, `event-counts`, `report`, `list`) are for the host's own tools: call the lead service directly
  (`LEAD_URL`, default `http://127.0.0.1:8001`) with `X-Internal-Key`. `scripts/analytics_report.py` does that.
* Every response (page, API, static file, error) carries `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy` and `Cross-Origin-Opener-Policy`; HTML pages for anonymous visitors also carry `Content-Security-Policy`;
  HTTPS requests carry `Strict-Transport-Security` (`docs/SECURITY.md`).

