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

`GET /api/v1/leads/admin/list` header `X-Internal-Key`: last 200 leads (id, kind, company, locations, size_tier, status).

## calculator

`POST /api/v1/calculator/estimate`
```json
{"locations":120,"avg_unit_revenue":900000,"royalty_rate_pct":6,"close_days":20}
```
Response: `{"annual_leakage_usd":129600,"hours_reclaimed_per_quarter":50,"recommended_path":"overlay","recommended_path_label":"Intelligence layer on top of your systems","recommended_cta":"pilot","assumptions":{...},"disclaimer":"..."}`.
Bounds: locations 1-2000, revenue 100k-10M, rate 0.5-15, close_days 1-60.

## integrations

`GET /api/v1/integrations/catalogue?category=field_service` -> `{"categories":[{"key","label"}],"items":[{"slug","logo","name","category","sync_mode","status","sync_label"}]}`
`GET /api/v1/integrations/{slug}` -> one item or 404.
`sync_label` is "On request" unless `status == "live"` and `verified == true`.

## reconciliation

`GET /api/v1/reconciliation/sample` -> demo request body.
`POST /api/v1/reconciliation/match`
```json
{"rules":{"royalty_pct":"6","tolerance_pct":"1.0"},
 "units":[{"unit":"Unit 042","period":"2026-10","reported":"118400","system":"124950","deposits":"124950"}]}
```
Response item: `status` (`matched`|`variance`|`needs_review`), `evidence`, `variance`, `variance_pct`, `royalty_reported`, `royalty_expected`, `royalty_shortfall`, `flags[]`; plus `summary`.
`POST /api/v1/reconciliation/match-csv` `{"rules":{...},"csv_text":"unit,period,reported,system,deposits\n..."}`.
Money is sent and returned as strings/decimals, never floats.

## assistant

`POST /api/v1/assistant/ask` `{"question":"Which units reported below their deposits?"}` -> `{"answer","citations":[{"label","ref"}],"mode":"demo|live|guarded"}`. Question 3-500 chars.

## notify (internal, not routed by the gateway)

`POST /internal/lead` header `X-Internal-Key` with the lead summary -> `{"team_email":"sent","ack_email":"sent","slack":"sent"}` (each value `sent` or `failed: <ErrorName>`).

## WordPress fallback

`POST /wp-json/weam/v1/lead/{book-call|pilot}`: forwards to the gateway with HMAC headers `X-Weam-Timestamp`, `X-Weam-Signature`. Enforcement is plan task 4.4.
