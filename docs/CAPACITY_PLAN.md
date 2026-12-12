# Capacity plan

Sizing for the "100,000 visitors" brief, derived from `docs/STRESS_TESTS.md`. Numbers measured on a laptop are floors; Linux production is faster.
Re-run `scripts/loadtest.py` against staging before launch and replace the "measured" column with real figures.

## 1. Request budget (100,000 first visits inside 10 minutes, worst case inside 60 s)

| Layer | Requests per visit | Peak rate (60 s worst case) | Who serves it |
|---|---|---|---|
| HTML page | 1 | 1,700/s | CDN edge (60 s `s-maxage`), gateway page cache behind it |
| CSS, JS, fonts, logos | 12-45 | 20,000-75,000/s | CDN only (immutable, 30 days) |
| Catalogue | 1 | 1,700/s | CDN, then gateway micro-cache (60 s) |
| Calculator | about 1.2 | 2,000/s | CDN for the GET variant (Task 5), else Python workers |
| Tracking beacons | about 3 | 5,000/s | lead service, batched writes (Task 2.4) |
| Lead forms | 0.02 | 33/s | lead service + Postgres, then the notify queue |

## 2. What reaches the origin

* With a CDN honouring `s-maxage=60`, WordPress renders each distinct page at most once a minute per CDN region: well under 1 render/s. The gateway page cache is the second line (one render per URL per minute, whatever the traffic).
* Uncached WordPress costs about 15-20 ms CPU per page: one PHP worker is about 50 pages/s, so **no design may send visitor traffic to PHP directly**. Dynamic features belong in the Python services or in JavaScript.
* Anonymous 404s are cached 10 s. A scanner hitting random URLs is capped per address by the `pages` zone and, in front, by the CDN/WAF rate rules.

## 3. Sizing (starting point)

| Component | Count | Notes |
|---|---|---|
| CDN | 1 | **mandatory**: about 135 KB per first visit means 13.5 GB per 100,000 visitors, 1.8 Gbit/s if they all arrive in a minute |
| Gateway (nginx) | 2, behind a load balancer | `worker_processes auto`, `worker_connections 10240`, page cache on local SSD (1 GB), API micro-cache (100 MB) |
| WordPress PHP-FPM | 2 hosts x 8 workers | opcache on, `pm = static`; database: managed MySQL, 2 vCPU |
| lead | 2-3 instances, 4 uvicorn workers each | Postgres pool 10+10 per worker, `statement_timeout`, PgBouncer once workers exceed 40 |
| calculator, integrations, reconciliation | 2 instances each | stateless; calculator CPU-light (about 750 req/s per core measured) |
| assistant | 2 instances | cost-bound: `assistant` zone 20 req/min per address, daily token cap (Task 8.3) |
| notify | 1-2, internal network only | queue with retry and a dead-letter table, so a Slack or SMTP outage cannot lose a lead |

## 4. Real client address (LAUNCH BLOCKER)

Every rate limit is per `$binary_remote_addr`. Behind a CDN or load balancer that address is the **CDN's**, so all visitors would share one bucket and the first 30 page views per second would be followed by 429 for everybody. Before go-live, in the gateway `http` block:

```
set_real_ip_from <CDN or load-balancer ranges>;   # only the ranges you trust
real_ip_header   X-Forwarded-For;                  # or CF-Connecting-IP / True-Client-IP, per provider
real_ip_recursive on;
```

and add a test that sends a spoofed `X-Forwarded-For` from an untrusted address and proves it is ignored (Task 13.1).

## 5. Failure behaviour the design relies on

| Failure | What visitors see |
|---|---|
| A Python service is down | static pages unaffected; calculator and wall show their text fallbacks; forms show a retry message and keep the typed data |
| WordPress PHP down | cached pages keep serving for up to the stale window (`stale-while-revalidate`, `fastcgi_cache_use_stale`) |
| Database slow | PHP workers queue; the gateway serves stale pages instead of waiting |
| Slack or SMTP down | the lead is stored first; notification retries (Task 4.3) |
| One address floods | 429 for that address only |
