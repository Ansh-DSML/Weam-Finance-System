"""
FILE: tests/e2e/test_gateway_smoke.py
DOES: Smoke and QA tests of the real stack through the gateway (Docker stack or scripts/local_stack.py).
HOLDS: Calculator round trip, catalogue, lead -> notify -> mail, home page content, the two-CTA rule, hardening headers,
      notify not routed, no PHP errors. Skipped unless GATEWAY_URL is set (e.g. http://localhost:8080).
"""
import os
import re
import time

import httpx
import pytest

BASE = os.getenv("GATEWAY_URL")
MAIL = os.getenv("MAIL_URL", "http://127.0.0.1:8025")
pytestmark = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set (stack not running)")


def _mail():
    try:
        return httpx.get(f"{MAIL}/messages", timeout=3).json()
    except Exception:
        pytest.skip("mail sink not reachable")


def test_calculator_via_gateway():
    r = httpx.post(f"{BASE}/api/v1/calculator/estimate",
                   json={"locations": 120, "avg_unit_revenue": 900000, "royalty_rate_pct": 6, "close_days": 20})
    assert r.status_code == 200 and r.json()["annual_leakage_usd"] == 64800


def test_catalogue_via_gateway():
    assert len(httpx.get(f"{BASE}/api/v1/integrations/catalogue").json()["items"]) > 10


def test_lead_via_gateway_sends_team_and_ack_emails():
    marker = f"Smoke{int(time.time())}"
    email = f"smoke-{marker.lower()}@example.com"        # unique per run: the service ignores a repeat of the same email within 10 minutes
    before = len(_mail())
    r = httpx.post(f"{BASE}/api/v1/leads/book-call",
                   json={"name": "Smoke Test", "email": email, "company": marker, "locations": 5, "consent": True})
    assert r.status_code == 201
    deadline = time.time() + 10
    while time.time() < deadline:
        new = _mail()[before:]
        if any(marker in m["subject"] for m in new) and any(m["envelope_to"] == [email] for m in new):
            return
        time.sleep(0.5)
    pytest.fail("team email and acknowledgement did not arrive within 10 seconds")


def test_home_page_renders_hero_without_php_errors():
    r = httpx.get(f"{BASE}/", follow_redirects=False)
    assert r.status_code == 200
    html = r.text
    assert html.count('class="tile"') == 24
    assert "Every royalty dollar" in html
    assert not re.search(r"(Fatal error|<b>Warning</b>|<b>Notice</b>|Stack trace)", html)


def test_home_page_has_only_the_two_ctas():
    html = httpx.get(f"{BASE}/").text
    assert set(re.findall(r'data-cta="([^"]+)"', html)) == {"book", "pilot"}


def test_inner_pages_render():
    for slug in ("book-a-call", "request-a-pilot", "integrations", "platform", "solutions", "security", "privacy"):
        assert httpx.get(f"{BASE}/{slug}/").status_code == 200, slug
    for old, new in (("integrations-page", "integrations"), ("platform-page", "platform")):      # addresses used by earlier versions redirect, never 404
        r = httpx.get(f"{BASE}/{old}/")
        assert r.status_code == 301 and r.headers["location"].rstrip("/").endswith(f"/{new}"), old


def test_notify_service_is_not_public():
    assert httpx.post(f"{BASE}/internal/lead", json={}).status_code == 404
    assert httpx.get(f"{BASE}/api/v1/notify/health").status_code in (404, 403)


def test_security_headers_and_hardening():
    r = httpx.get(f"{BASE}/")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert "x-frame-options" in r.headers
    assert 'name="generator"' not in r.text
    assert httpx.post(f"{BASE}/xmlrpc.php", content="<x/>").status_code in (403, 404, 405)
    assert httpx.get(f"{BASE}/.env").status_code in (403, 404)


def test_lead_admin_routes_are_not_reachable_through_the_public_gateway():
    assert httpx.get(f"{BASE}/api/v1/leads/admin/list").status_code == 404
    assert httpx.get(f"{BASE}/api/v1/leads/admin/list", headers={"X-Internal-Key": "x"}).status_code == 404


def test_anonymous_pages_are_cached_but_logged_in_and_admin_are_not():
    httpx.get(f"{BASE}/")                                          # warm
    time.sleep(0.5)
    r = httpx.get(f"{BASE}/")
    assert r.headers["x-cache"] in {"HIT", "STALE", "UPDATING"}, "served from the cache (STALE = expired copy served while PHP refreshes in the background)"
    cc = r.headers["cache-control"]
    assert "s-maxage=60" in cc and "stale-while-revalidate" in cc, "a CDN must be allowed to hold the page"
    assert httpx.get(f"{BASE}/", headers={"Cookie": "wordpress_logged_in_abc=1"}).headers["x-cache"] == "BYPASS"
    assert httpx.get(f"{BASE}/?nocache=1").headers["x-cache"] == "BYPASS"
    login = httpx.get(f"{BASE}/wp-login.php")
    assert login.headers["x-cache"] == "BYPASS" and "no-store" in login.headers["cache-control"]


def test_each_security_header_is_sent_exactly_once():
    r = httpx.get(f"{BASE}/")
    for name in ("x-content-type-options", "referrer-policy", "cache-control"):
        assert len(r.headers.get_list(name)) == 1, f"{name} duplicated: {r.headers.get_list(name)}"
    assert "x-powered-by" not in r.headers


def test_static_assets_are_long_cached_and_keep_security_headers():
    r = httpx.get(f"{BASE}/wp-content/themes/weam/assets/css/tokens.css?ver=0.1.0")
    assert r.status_code == 200 and "immutable" in r.headers["cache-control"] and "max-age=2592000" in r.headers["cache-control"]
    assert r.headers["x-content-type-options"] == "nosniff"
    missing = httpx.get(f"{BASE}/wp-content/themes/weam/assets/css/missing.css")
    assert missing.status_code == 404
    assert "immutable" not in missing.headers["cache-control"] and "no-store" in missing.headers["cache-control"], "a browser must never keep a 404 for a month"
    logo_404 = httpx.get(f"{BASE}/wp-content/themes/weam/assets/logos/tools/not-there.png")
    assert logo_404.status_code == 404 and "immutable" not in logo_404.headers["cache-control"]


def test_integrations_catalogue_is_micro_cached_and_cdn_friendly():
    httpx.get(f"{BASE}/api/v1/integrations/catalogue")
    r = httpx.get(f"{BASE}/api/v1/integrations/catalogue")
    assert r.headers["x-cache"] == "HIT" and "max-age=60" in r.headers["cache-control"]


def test_404_pages_are_cached_briefly_and_errors_are_never_marked_public():
    import uuid
    url = f"{BASE}/missing-{uuid.uuid4().hex}/"
    first, second = httpx.get(url), httpx.get(url)
    assert first.status_code == second.status_code == 404
    assert second.headers["x-cache"] == "HIT", "scanner hits on one URL must not each cost a PHP render"
    assert "s-maxage=10" in second.headers["cache-control"] and "s-maxage=60" not in second.headers["cache-control"]
    assert "no-store" in httpx.get(f"{BASE}/?nocache=1").headers["cache-control"]


def test_one_address_flooding_random_urls_is_throttled_and_the_site_recovers():
    """Ends the file on purpose: the limiter is per address, so it also briefly throttles the test client itself."""
    import asyncio
    import collections
    import uuid

    async def flood():
        seen = collections.Counter()
        async with httpx.AsyncClient(timeout=60, limits=httpx.Limits(max_connections=50)) as c:
            async def one():
                seen[(await c.get(f"{BASE}/flood-{uuid.uuid4().hex}/")).status_code] += 1
            await asyncio.gather(*(one() for _ in range(300)))
        return seen

    seen = asyncio.run(flood())
    assert seen[429] >= 100, f"flood not throttled: {dict(seen)}"
    assert seen[404] <= 190, f"too many requests reached WordPress: {dict(seen)}"
    time.sleep(4)
    assert httpx.get(f"{BASE}/").status_code == 200, "site must recover once the flood stops"


PAGES = ["/", "/privacy/", "/security/", "/integrations/", "/platform/", "/solutions/", "/book-a-call/", "/request-a-pilot/"]


def _title(html: str) -> str:
    return re.search(r"<title>([^<]*)</title>", html).group(1)


def test_cached_pages_are_never_mixed_up():
    """Regression: the page cache key once collapsed every address to /index.php, so the whole site served one page. Each address must keep its own content, cached or not."""
    fresh = {p: _title(httpx.get(f"{BASE}{p}?nocache=1").text) for p in PAGES}
    assert len(set(fresh.values())) == len(PAGES), fresh                                  # the pages really are different
    for _ in range(2):                                                                    # first pass fills the cache, second is served from it
        for p in PAGES:
            r = httpx.get(f"{BASE}{p}")
            assert r.status_code == 200 and _title(r.text) == fresh[p], (p, _title(r.text))
    assert httpx.get(f"{BASE}/privacy/").headers["x-cache"] == "HIT"


def test_unknown_addresses_are_404_cached_or_not():
    for _ in range(2):
        for p in ("/integrations/no-such-connector/", "/no-such-page/", "/platform/nothing-here/"):
            assert httpx.get(f"{BASE}{p}").status_code == 404, p


def test_query_strings_share_a_page_but_keep_it_the_right_page():
    base = _title(httpx.get(f"{BASE}/security/?nocache=1").text)
    for q in ("?utm_source=a", "?x=1", "?x=2&y=3"):
        r = httpx.get(f"{BASE}/security/{q}")
        assert _title(r.text) == base and r.headers["x-cache"] in ("HIT", "MISS", "UPDATING", "STALE"), q
    assert httpx.get(f"{BASE}/security/?x=999").headers["x-cache"] == "HIT"
    assert _title(httpx.get(f"{BASE}/privacy/?x=999").text) != base, "the same query string on another page must not return the first page"
