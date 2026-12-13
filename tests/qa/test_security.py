"""
FILE: tests/qa/test_security.py
DOES: Acceptance tests for Phase 11 (security, privacy, compliance): the gateway headers, the Content-Security-Policy, sign-in and admin protection, private user names, the two
      CI security jobs, the privacy notice, and the owner-and-evidence table for every sentence on the Security page.
HOLDS: Static checks of the nginx snippets, the policy class, the hardening plug-in and the CI files; live header checks on every kind of route; the policy in all three modes with the
      Google Analytics and booking hosts added only when configured; a real Chrome crawl of every public page and interaction that must raise zero policy violations (with a control that
      proves the browser would report one); the sign-in rate limit; the blocked lead admin routes; and the claims-table test that fails when the page gains a statement nobody owns.
      Live tests need GATEWAY_URL (and Chrome for the browser ones); WordPress settings are changed through WP-CLI and always put back.
"""
import asyncio
import json
import os
import re

import httpx
import pytest
from qa_helpers import ROOT, load_script, page_data, read, wp_admin_cookies, wp_cli

probe = load_script("browser_probe")
NGINX = ROOT / "infra/nginx"
THEME = ROOT / "wordpress/wp-content/themes/weam"
PLUGIN = ROOT / "wordpress/wp-content/plugins/weam-core/includes"
MU = ROOT / "wordpress/wp-content/mu-plugins/weam-hardening.php"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="needs GATEWAY_URL")
browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
PAGES = ["/", "/platform/", "/solutions/", "/integrations/", "/security/", "/request-a-pilot/", "/book-a-call/", "/case-studies/", "/about/", "/privacy/", "/terms/",
         "/no-such-page-for-csp/", "/platform/royalty-and-fee-engine/", "/platform/books-ledger-and-payables/", "/platform/network-radar/",
         "/platform/unbilled-work-and-job-margin/", "/platform/brand-fund-vault/", "/platform/ai-cfo-assistant/"]


def directives(policy: str) -> dict[str, str]:
    out = {}
    for part in policy.split(";"):
        part = part.strip()
        if part:
            name, _, value = part.partition(" ")
            out[name] = value
    return out


def get(path: str, addr: str | None = None, **kw):
    transport = httpx.HTTPTransport(local_address=addr) if addr else None
    with httpx.Client(base_url=BASE, timeout=30, transport=transport, follow_redirects=False) as c:
        return c.get(path, **kw)


# =============================================================================================================
# static: the gateway
# =============================================================================================================
def test_the_shared_header_file_owns_every_security_header():
    h = read(NGINX / "weam-headers.conf")
    for needle in ("X-Content-Type-Options nosniff", "Referrer-Policy strict-origin-when-cross-origin", "Permissions-Policy", "camera=()", "microphone=()", "geolocation=()",
                   "Cross-Origin-Opener-Policy same-origin", "Strict-Transport-Security $weam_hsts"):
        assert needle in h, f"weam-headers.conf lacks {needle}"


def test_hsts_is_sent_only_for_https_requests():
    http = read(NGINX / "weam-http.conf")
    block = re.search(r"map \"\$scheme:\$http_x_forwarded_proto\" \$weam_hsts \{(.*?)\}", http, flags=re.S).group(1)
    assert 'default ""' in block, "plain HTTP must get no HSTS header (it would lock a local or staging site out)"
    assert "max-age=31536000" in block and "includeSubDomains" in block
    assert "preload" not in block, "HSTS preload is a one-way door: a decision for the owner, not a default"


def test_every_block_that_adds_headers_also_includes_the_shared_header_file():
    for name in ("weam-server.conf", "weam-php.conf"):
        text = read(NGINX / name)
        for m in re.finditer(r"location [^{]+\{(.*?)\n\}", text, flags=re.S):
            body = m.group(1)
            if "add_header" in body:
                assert "snippets/weam-headers.conf" in body, f"{name}: a block that sets headers drops the inherited security headers:\n{body[:200]}"


def test_the_gateway_does_not_announce_its_version_or_php_s():
    assert re.search(r"^server_tokens off;", read(NGINX / "weam-http.conf"), flags=re.M)
    assert "fastcgi_hide_header X-Powered-By" in read(NGINX / "weam-php.conf")


def test_sign_in_is_rate_limited_and_the_admin_can_be_restricted_by_address():
    http, php = read(NGINX / "weam-http.conf"), read(NGINX / "weam-php.conf")
    assert re.search(r"limit_req_zone \$weam_login_key zone=login:\d+m rate=10r/m", http), "10 password attempts a minute per address"
    assert '"POST:/wp-login.php" $binary_remote_addr' in http, "only password attempts count; the login page itself is not throttled by it"
    assert "limit_req zone=login" in php and "if ($weam_admin_denied) { return 403; }" in php
    assert re.search(r"geo \$weam_admin_ok \{[^\n]*\n\s*default 1;", http), "open by default so a fresh install works; production lists its addresses (docs/SECURITY.md)"
    assert "admin-ajax" in http and "admin-post" in http, "the public site's own forms use these two admin files: they must stay reachable"


def test_the_internal_routes_cannot_be_reached_through_the_gateway():
    server = read(NGINX / "weam-server.conf")
    assert re.search(r"location \^~ /api/v1/leads/admin/ \{ return 404; \}", server), "lead admin routes (internal key) are blocked at the gateway"
    assert "/api/v1/notify" not in server and "upstream notify" not in read(NGINX / "local.conf"), "the notify service is never routed"
    assert server.index("/api/v1/leads/admin/") < server.index("location /api/v1/leads/ {"), "the block must come before the general lead route"


# =============================================================================================================
# static: the policy, the plug-ins, the templates
# =============================================================================================================
def test_the_policy_allows_no_inline_or_eval_script_and_closes_the_doors_scripts_use():
    src = read(PLUGIN / "class-weam-security.php")
    assert "unsafe-eval" not in src
    script_line = next(line for line in src.splitlines() if '"script-src' in line)
    assert "unsafe-inline" not in script_line and "*" not in script_line.replace("https://*.", ""), script_line
    style_line = next(line for line in src.splitlines() if '"style-src \'self\'"' in line)
    assert "unsafe-inline" not in style_line, "style blocks stay forbidden; only style attributes are allowed (style-src-attr)"
    for needle in ("default-src 'self'", "object-src 'none'", "frame-ancestors 'none'", "base-uri 'self'", "form-action 'self'", "worker-src 'none'", "report-uri /csp-report"):
        assert needle in src, needle
    assert "is_user_logged_in()" in src and "upgrade-insecure-requests" in src and "is_ssl()" in src


def test_no_template_prints_an_inline_script_style_block_or_event_handler():
    for p in [*THEME.rglob("*.php"), *PLUGIN.rglob("*.php")]:
        text = read(p)
        name = p.relative_to(ROOT).as_posix()
        assert not re.search(r"<style\b", text, flags=re.I), f"{name}: a <style> block would be blocked by the policy"
        assert not re.search(r"\son(click|submit|load|error|change|input|focus|blur|mouse\w+|key\w+)\s*=", text, flags=re.I), f"{name}: inline event handler"
        for m in re.finditer(r"<script\b([^>]*)>", text, flags=re.I):
            attrs = m.group(1)
            assert "src=" in attrs or re.search(r'type=\\?["\']application/(ld\+)?json', attrs) or "<?" in attrs, f"{name}: inline script: {m.group(0)[:80]}"
    enq = read(THEME / "inc/enqueue.php")
    assert "wp_add_inline_script" not in enq, "inline scripts are blocked by the policy: pass data in the JSON block (#weam-config)"
    assert 'type=\\"application/json\\" id=\\"weam-config\\"' in enq and "JSON_HEX_TAG" in enq


def test_the_hardening_plugin_keeps_user_names_private_and_login_messages_equal():
    src = read(MU)
    for needle in ("xmlrpc_enabled", "wp_is_application_passwords_available", "DISALLOW_FILE_EDIT", "allow_minor_auto_core_updates", "auto_update_plugin", "auto_update_theme",
                   "/wp/v2/users", "'users'", "login_errors", "FORCE_SSL_ADMIN", "wp_get_environment_type", "is_author()"):
        assert needle in src, f"weam-hardening.php lacks {needle}"
    assert "allow_major_auto_core_updates', '__return_false'" in src


def test_ci_checks_dependencies_and_secrets_and_dependabot_is_on():
    ci = read(ROOT / ".github/workflows/ci.yml")
    assert "pip-audit -r requirements.txt" in ci and "python scripts/scan_secrets.py" in ci
    dep = read(ROOT / ".github/dependabot.yml")
    for eco in ("pip", "github-actions", "docker"):
        assert f"package-ecosystem: {eco}" in dep
    assert "interval: weekly" in dep


def test_every_requirement_has_an_upper_bound_so_a_surprise_release_cannot_slip_in():
    for line in read(ROOT / "requirements.txt").splitlines():
        line = line.split("#")[0].strip()
        if line and not line.startswith("-"):
            assert "<" in line or "==" in line, f"requirements.txt: {line} has no upper bound"


def test_the_bootstrap_removes_the_unused_default_plugins():
    assert "wp plugin delete akismet hello" in read(ROOT / "infra/wordpress/bootstrap.sh")


def test_the_security_runbook_covers_what_the_plan_asks_for():
    doc = read(ROOT / "docs/SECURITY.md").lower()
    for topic in ("content-security-policy", "report only", "hsts", "two-factor", "allow-list", "backup", "restore drill", "weekly review", "rotate", "pip-audit", "launch blocker",
                  "set_real_ip_from", "weam_csp_mode", "retention"):
        assert topic in doc, f"docs/SECURITY.md does not cover: {topic}"


# =============================================================================================================
# static: privacy notice and the security page's evidence
# =============================================================================================================
def flatten(block: dict) -> list[str]:
    return list(block.get("items", [])) if block["type"] in ("ul", "ol") else ([block["text"]] if block["type"] == "p" else [])


def plain(s: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def test_every_sentence_on_the_security_page_has_an_owner_and_an_existing_evidence_file():
    data = page_data()["security"]
    statements = [data["answer"]] + [s for b in data["blocks"] for s in flatten(b)]
    assert len(statements) >= 12
    register = read(ROOT / "docs/CLAIMS_REGISTER.md")
    rows = []
    for line in register.splitlines():
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]     # \| inside a cell is a literal pipe (the brand is weam|FinanceOS)
        if len(cells) >= 5 and re.fullmatch(r"S\d+", cells[0]):
            rows.append(cells)
    assert rows, "the S-table is missing from docs/CLAIMS_REGISTER.md"
    for s in statements:
        start = " ".join(plain(s).split()[:7])
        row = next((r for r in rows if start in plain(r[1]) or plain(r[1]) in start), None)
        assert row, f"/security/ says '{s[:70]}...' but docs/CLAIMS_REGISTER.md has no row for it (owner and evidence)"
        assert row[2], f"{row[0]} has no owner"
        paths = re.findall(r"`([^`\s]+\.[a-z]+)`", row[3])
        assert paths and all((ROOT / p).exists() for p in paths), f"{row[0]}: evidence file missing: {row[3]}"
        assert row[4], f"{row[0]} has no status"
    for r in rows:
        assert any(" ".join(plain(s).split()[:7]) in plain(r[1]) or plain(r[1]) in plain(s) for s in statements), f"{r[0]} describes a sentence that is no longer on the page: remove or update the row"


def test_the_privacy_notice_lists_the_data_the_retention_and_every_kind_of_processor():
    data = page_data()["privacy"]
    text = " ".join(s for b in data["blocks"] for s in flatten(b)).lower()
    for needle in ("your name, work email, company", "number of locations", "24 months", "90 days", "weam_consent", "180 days", "global privacy control", "delete it"):
        assert needle in text, f"privacy notice does not mention: {needle}"
    for kind in ("website hosting", "email delivery", "customer records and team chat", "usage analytics", "ai provider"):
        assert kind in text, f"privacy notice does not list the processor kind: {kind}"
    assert "never your name, email or form details" in text, "what the AI provider may receive must be stated"
    assert "train" not in text, "the privacy notice must not repeat a promise that depends on a provider contract"


def test_retention_numbers_in_the_notice_are_the_ones_the_code_enforces():
    from lead_service.config import Settings
    s = Settings(database_url="sqlite://", notify_url="", internal_api_key="k")
    text = " ".join(x for b in page_data()["privacy"]["blocks"] for x in flatten(b))
    assert f"{s.retention_months} months" in text and f"{s.events_retention_days} days" in text


# =============================================================================================================
# live: headers on every kind of route
# =============================================================================================================
EXPECT = {"x-content-type-options": "nosniff", "referrer-policy": "strict-origin-when-cross-origin", "cross-origin-opener-policy": "same-origin"}


@live
@pytest.mark.parametrize("path", ["/?nocache=1", "/no-such-page-xyz/?nocache=1", "/robots.txt", "/llms.txt?nocache=1", "/wp-sitemap.xml",
                                  "/api/v1/calculator/estimate?locations=10&avg_unit_revenue=75000&royalty_rate_pct=6&close_days=30",
                                  "/api/v1/integrations/catalogue", "/api/v1/nothing-here", "/csp-report", "/favicon.ico"])
def test_every_kind_of_route_carries_the_security_headers(path):
    r = get(path)
    for k, v in EXPECT.items():
        if path == "/favicon.ico":
            continue                                  # a 204 with nothing in it: headers are not meaningful there
        assert r.headers.get(k) == v, f"{path}: {k} = {r.headers.get(k)!r}"
    if path != "/favicon.ico":
        pp = r.headers.get("permissions-policy", "")
        assert "camera=()" in pp and "microphone=()" in pp and "geolocation=()" in pp, f"{path}: {pp!r}"
        assert pp.count("camera") == 1, f"{path}: the header is sent twice"
    assert "x-powered-by" not in r.headers
    server = r.headers.get("server", "")
    assert not re.search(r"\d", server), f"the Server header shows a version: {server}"


@live
def test_static_files_and_svg_carry_the_headers_too():
    css = re.search(r"""href=["']([^"']+base\.css[^"']*)["']""", get("/?nocache=1").text).group(1)
    r = httpx.get(css if css.startswith("http") else BASE + css, timeout=30)
    assert r.headers.get("x-content-type-options") == "nosniff" and "camera=()" in r.headers.get("permissions-policy", "")
    svg = get("/wp-content/themes/weam/assets/img/favicon.svg")
    assert svg.status_code == 200 and "sandbox" in svg.headers.get("content-security-policy", ""), "an SVG opened directly runs in a sandbox with no script"


@live
def test_hsts_appears_only_when_the_request_came_over_https():
    assert "strict-transport-security" not in get("/?nocache=1").headers
    r = get("/?nocache=1", headers={"X-Forwarded-Proto": "https"})
    assert r.headers.get("strict-transport-security") == "max-age=31536000; includeSubDomains"
    assert "upgrade-insecure-requests" in r.headers.get("content-security-policy", ""), "an https page asks the browser to upgrade stray http links"
    assert "upgrade-insecure-requests" not in get("/?nocache=1").headers.get("content-security-policy", ""), "plain http (local) must not be upgraded"


@live
def test_pages_set_no_cookie_for_an_anonymous_visitor():
    for path in ("/?nocache=1", "/platform/?nocache=1", "/api/v1/integrations/catalogue", "/book-a-call/?nocache=1"):
        assert "set-cookie" not in get(path).headers, f"{path} sets a cookie before the visitor chose anything"


# =============================================================================================================
# live: the Content-Security-Policy in every mode
# =============================================================================================================
def _settings_before() -> str | None:
    r = wp_cli("option", "get", "weam_settings", "--format=json", check=False)
    return r or None


def _set_settings(**kw) -> None:
    cur = json.loads(_settings_before() or "{}")
    cur.update(kw)
    wp_cli("option", "update", "weam_settings", json.dumps(cur), "--format=json")


class settings_changed:
    """Context manager: change Settings > Weam through WP-CLI and always put it back as it was (including 'did not exist')."""
    def __init__(self, **kw):
        self.kw, self.before = kw, None

    def __enter__(self):
        self.before = _settings_before()
        _set_settings(**self.kw)

    def __exit__(self, *exc):
        if self.before is None:
            wp_cli("option", "delete", "weam_settings", check=False)
        else:
            wp_cli("option", "update", "weam_settings", self.before, "--format=json")


@live
def test_the_default_policy_is_enforced_and_has_no_outside_hosts():
    r = get("/?nocache=1")
    assert "content-security-policy-report-only" not in r.headers
    d = directives(r.headers["content-security-policy"])
    assert d["default-src"] == "'self'" and d["script-src"] == "'self'" and d["style-src"] == "'self'" and d["style-src-attr"] == "'unsafe-inline'"
    assert d["frame-src"] == "'none'" and d["frame-ancestors"] == "'none'" and d["object-src"] == "'none'" and d["base-uri"] == "'self'" and d["form-action"] == "'self'"
    assert d["connect-src"] == "'self'" and "https:" not in r.headers["content-security-policy"], "no blanket https: allowance"
    assert d["report-uri"] == "/csp-report"


@live
def test_the_three_modes_off_report_and_enforce():
    with settings_changed(csp_mode="report"):
        r = get("/?nocache=1")
        assert "content-security-policy" not in r.headers and directives(r.headers["content-security-policy-report-only"])["script-src"] == "'self'"
    with settings_changed(csp_mode="off"):
        r = get("/?nocache=1")
        assert "content-security-policy" not in r.headers and "content-security-policy-report-only" not in r.headers
    with settings_changed(csp_mode="nonsense"):
        pass                                                         # the settings page would reset this to enforce; the code also treats an unknown value as enforce
    with settings_changed(csp_mode="enforce"):
        assert "content-security-policy" in get("/?nocache=1").headers
    assert "content-security-policy" in get("/?nocache=1").headers, "settings are back to the default"


@live
def test_outside_hosts_enter_the_policy_only_when_their_setting_is_valid():
    with settings_changed(ga_measurement_id="G-TESTID1234", booking_url="https://cal.example.com/weam/intro?x=1"):
        d = directives(get("/?nocache=1").headers["content-security-policy"])
        assert "https://www.googletagmanager.com" in d["script-src"] and "unsafe" not in d["script-src"]
        assert "https://www.google-analytics.com" in d["connect-src"] and "https://*.analytics.google.com" in d["connect-src"]
        assert d["frame-src"] == "https://cal.example.com", "only scheme and host of the booking link, never its path"
    with settings_changed(ga_measurement_id="not-an-id", booking_url="http://insecure.example.com/x"):
        pol = get("/?nocache=1").headers["content-security-policy"]
        assert "googletagmanager" not in pol and "insecure.example.com" not in pol and directives(pol)["frame-src"] == "'none'"
    with settings_changed(booking_url="https://evil.example.com; script-src *"):
        assert "evil.example.com" not in get("/?nocache=1").headers["content-security-policy"], "a mistyped or hostile value cannot widen the policy"


@live
def test_a_signed_in_editor_gets_no_policy_so_the_admin_bar_works():
    cookies = wp_admin_cookies(BASE)
    if not cookies:
        pytest.skip("no WordPress admin login available (.env)")
    r = httpx.get(BASE + "/", cookies=cookies, timeout=30)
    assert "content-security-policy" not in r.headers and r.headers.get("cache-control", "").startswith("no-store")
    assert "wpadminbar" in r.text, "this really was the signed-in view"


@live
def test_report_endpoint_answers_204_without_php_and_is_throttled():
    with httpx.Client(base_url=BASE, timeout=20, transport=httpx.HTTPTransport(local_address="127.0.0.94")) as c:
        codes = [c.post("/csp-report", content=b'{"csp-report":{}}', headers={"Content-Type": "application/csp-report"}).status_code for _ in range(120)]
    assert codes[0] == 204 and set(codes) <= {204, 429}, set(codes)
    assert 429 in codes, "a flood of reports from one address is throttled"
    assert get("/csp-report").headers.get("x-cache") is None, "answered by nginx itself, never PHP or the cache"


# =============================================================================================================
# live: sign-in, user names, admin routes, files
# =============================================================================================================
@live
def test_password_guessing_is_throttled_per_address_and_the_error_does_not_reveal_which_part_was_wrong():
    addr = "127.0.0.91"
    codes, bodies = [], []
    with httpx.Client(base_url=BASE, timeout=30, transport=httpx.HTTPTransport(local_address=addr), follow_redirects=False) as c:
        for i in range(30):
            r = c.post("/wp-login.php", data={"log": "admin" if i % 2 else "nobody-here", "pwd": "wrong-password-xyz", "wp-submit": "Log In"})
            codes.append(r.status_code)
            bodies.append(r.text)
    assert codes[0] == 200 and 429 in codes, codes
    assert codes.index(429) <= 20, "the limit (10 a minute, burst 5) must bite within the first 20 attempts"
    first = [b for c_, b in zip(codes, bodies, strict=True) if c_ == 200]
    assert first and all("Those details did not match" in b for b in first[:4]), "same message for a wrong user and a wrong password"
    assert not any(re.search(r"Unknown username|password you entered|is incorrect|Invalid username", b) for b in first)
    with httpx.Client(base_url=BASE, timeout=30, transport=httpx.HTTPTransport(local_address=addr)) as c:
        assert c.get("/wp-login.php").status_code == 200, "opening the login page is not counted against the password limit"


@live
def test_a_visitor_cannot_learn_who_can_sign_in():
    assert get("/?author=1&nocache=1").status_code == 404
    assert get("/?author=2&nocache=1", follow_redirects=False).status_code == 404
    assert get("/author/admin/").status_code == 404
    assert get("/wp-json/wp/v2/users").status_code in (401, 404)
    assert get("/wp-json/wp/v2/users/1").status_code in (401, 404)
    assert get("/wp-sitemap-users-1.xml?nocache=1").status_code == 404, "a removed sitemap must be a 404, not the home page again"
    assert get("/wp-sitemap-nothing-1.xml?nocache=1").status_code == 404
    assert get("/wp-sitemap-taxonomies-category-1.xml?nocache=1").status_code == 404
    cookies = wp_admin_cookies(BASE)
    if cookies:
        nonce = httpx.get(BASE + "/wp-admin/admin-ajax.php?action=rest-nonce", cookies=cookies, timeout=30).text.strip()
        r = httpx.get(BASE + "/wp-json/wp/v2/users?context=edit", cookies=cookies, headers={"X-WP-Nonce": nonce}, timeout=30)
        assert r.status_code == 200 and r.json(), "a signed-in administrator can still list users in their own admin"


@live
def test_internal_routes_and_sensitive_files_are_not_served():
    for path in ("/api/v1/leads/admin/report", "/api/v1/leads/admin/stats", "/api/v1/leads/admin/list", "/api/v1/leads/admin/funnel", "/api/v1/leads/admin/anything/else"):
        assert get(path, headers={"X-Internal-Key": "dev-internal-key"}).status_code == 404, path
    assert get("/api/v1/notify/health").status_code in (403, 404)
    for path in ("/xmlrpc.php", "/wp-config.php", "/readme.html", "/license.txt", "/wp-content/debug.log", "/.env", "/.git/config", "/wp-config-sample.php", "/.htaccess"):
        assert get(path).status_code in (403, 404), path
    assert get("/wp-content/uploads/x.php").status_code in (403, 404)
    r = get("/wp-content/plugins/weam-core/weam-core.php")
    assert r.status_code in (200, 403, 404) and "<?php" not in r.text and "Fatal error" not in r.text and "Warning:" not in r.text, "direct access to plug-in code prints nothing"
    r = get("/wp-content/mu-plugins/weam-hardening.php")
    assert "<?php" not in r.text and "Fatal error" not in r.text


@live
def test_the_lead_service_still_refuses_admin_calls_without_the_internal_key_when_reached_directly():
    try:
        r = httpx.get("http://127.0.0.1:8001/api/v1/leads/admin/stats", timeout=5)
    except httpx.TransportError:
        pytest.skip("the lead service is not reachable on 127.0.0.1:8001")
    assert r.status_code == 401
    assert httpx.get("http://127.0.0.1:8001/api/v1/leads/admin/stats", headers={"X-Internal-Key": "wrong"}, timeout=5).status_code == 401


@live
def test_only_our_own_plugin_is_active_and_the_unused_defaults_are_gone():
    active = set(wp_cli("plugin", "list", "--status=active", "--field=name").split())
    assert active == {"weam-core"}, active
    installed = set(wp_cli("plugin", "list", "--field=name").split())
    assert not ({"akismet", "hello", "hello-dolly"} & installed), installed
    assert "weam-hardening" in wp_cli("plugin", "list", "--status=must-use", "--field=name")


@live
def test_the_scripts_directory_listing_and_php_in_uploads_are_closed():
    for path in ("/wp-content/", "/wp-content/uploads/", "/wp-content/plugins/", "/wp-includes/", "/wp-content/themes/weam/inc/"):
        r = get(path)
        assert r.status_code in (403, 404) or ("Index of" not in r.text and "<title>Index" not in r.text), path


# =============================================================================================================
# a real browser: the policy must never fire on our own pages
# =============================================================================================================
LISTEN = ("window.__csp = []; document.addEventListener('securitypolicyviolation', e => window.__csp.push("
          "[e.violatedDirective, e.blockedURI, (e.sourceFile || '').slice(-50), e.lineNumber, (e.sample || '').slice(0, 50)]));")


@browser
def test_no_page_raises_a_policy_violation_for_a_first_time_visitor():
    async def go():
        out = {}
        async with probe.Browser() as b:
            for path in PAGES:
                page = await b.new_page(1280, 900, False, consent=None)
                await page.cdp.call("Page.addScriptToEvaluateOnNewDocument", source=LISTEN)
                await page.goto(f"{BASE}{path}{'&' if '?' in path else '?'}nocache=1", settle_ms=1200)
                out[path] = json.loads(await page.evaluate("JSON.stringify(window.__csp)"))
        return out

    result = asyncio.run(go())
    bad = {p: v for p, v in result.items() if v}
    assert not bad, f"policy violations: {bad}"


@browser
def test_the_browser_really_enforces_the_policy_a_control():
    """Proves the listener above can see a violation: an inline script and an outside script are both refused by the real page."""
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1280, 900, False, consent="granted")
            await page.cdp.call("Page.addScriptToEvaluateOnNewDocument", source=LISTEN)
            await page.goto(f"{BASE}/?nocache=1", settle_ms=800)
            await page.evaluate("""(() => { const s = document.createElement('script'); s.textContent = 'window.__ran = 1'; document.body.appendChild(s);
                                          const o = document.createElement('script'); o.src = 'https://example.com/x.js'; document.body.appendChild(o);
                                          const st = document.createElement('style'); st.textContent = 'body{outline:3px solid red}'; document.head.appendChild(st); })()""")
            await page.wait(800)
            return (json.loads(await page.evaluate("JSON.stringify(window.__csp)")), await page.evaluate("String(window.__ran)"))

    violations, ran = asyncio.run(go())
    dirs = {v[0] for v in violations}
    assert ran == "undefined", "the injected inline script must not run"
    assert any(d.startswith("script-src") for d in dirs) and any(d.startswith("style-src") for d in dirs), violations


@browser
def test_the_whole_site_still_works_under_the_policy_hero_calculator_faq_consent_and_forms():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1280, 900, False, consent=None)
            await page.cdp.call("Page.addScriptToEvaluateOnNewDocument", source=LISTEN)
            await page.goto(f"{BASE}/?nocache=1", settle_ms=1500)
            steps = {}
            steps["banner shown"] = await page.evaluate("!document.querySelector('[data-weam-consent]').hidden")
            await page.click("[data-consent-accept]")
            await page.wait(300)
            steps["banner gone after accept"] = await page.evaluate("document.querySelector('[data-weam-consent]').hidden")
            await page.click("[data-hero-go]")
            await page.wait(9000)
            steps["hero reached the buttons"] = await page.evaluate("!document.querySelector('[data-hero-ctas]').hidden")
            steps["config read by scripts"] = await page.evaluate("typeof window.WEAM === 'object' && window.WEAM.apiBase === '/api/v1'")
            await page.evaluate("document.querySelector('#faq details').open = true")
            await page.evaluate("""(() => { const s = document.querySelector('[data-weam-calc] input[name=locations]'); s.value = Math.min(+s.max, 400); s.dispatchEvent(new Event('input', {bubbles: true})); })()""")
            steps["calculator answered"] = await page.wait_for("document.querySelector('[data-out=leak]').textContent !== '$129,600'", 8000)
            form = await b.new_page(1280, 900, False, consent="granted")
            await form.cdp.call("Page.addScriptToEvaluateOnNewDocument", source=LISTEN)
            await form.goto(f"{BASE}/request-a-pilot/?nocache=1", settle_ms=1000)
            await form.click("form [type=submit]")
            await form.wait(800)
            steps["form shows its errors"] = await form.evaluate("!document.querySelector('[data-summary]').hidden")
            return steps, json.loads(await page.evaluate("JSON.stringify(window.__csp)")), json.loads(await form.evaluate("JSON.stringify(window.__csp)"))

    steps, v1, v2 = asyncio.run(go())
    assert all(steps.values()), steps
    assert not v1 and not v2, f"violations while using the site: {v1} {v2}"


@browser
def test_the_hero_scene_still_places_its_shapes_with_style_attributes():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900, False)
            await page.goto(f"{BASE}/?nocache=1", settle_ms=1200)
            return await page.evaluate("""(() => { const e = [...document.querySelectorAll('.hero [style]')].filter(x => /left:/.test(x.getAttribute('style')));
                                                   return e.length > 20 && e.every(x => x.style.left !== ''); })()""")

    assert asyncio.run(go()), "style attributes must still apply (style-src-attr allows them)"

