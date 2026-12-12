"""
FILE: tests/qa/test_forms.py
DOES: QA for the two lead forms (Tasks 4.1-4.5): markup and accessibility, field-level errors, success state, prefill, campaign tags, the signed WordPress
      route, the browser -> lead service -> team email -> acknowledgement path (under 10 seconds), duplicate and abuse protection.
HOLDS: Static checks of the template, script and nginx rules; a PHP-vs-Python HMAC compatibility test; live Chrome tests (keyboard order, empty submit,
      server-side errors, double click, network failures, prefill, calculator hand-over, UTM + source travel); live API tests that each use their own loopback
      source address (127.0.0.x) so the per-IP form limit of one test never starves another; a 50-post burst that must be throttled.
"""
import asyncio
import itertools
import json
import os
import re
import subprocess
import time
import uuid
from pathlib import Path

import httpx
import pytest
from qa_helpers import LEAD_DIRECT, ROOT, load_script, read
from weam_common.security import sign, verify_signature

probe = load_script("browser_probe")
stack = load_script("local_stack")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
ENV = stack.read_env(ROOT / ".env")
MAIL = "http://127.0.0.1:8025"
KINDS = [("book-call", "/book-a-call/"), ("pilot", "/request-a-pilot/")]
_addr = itertools.count(20)


def api_client() -> httpx.Client:
    """A client with its own loopback source address: nginx limits per client IP, so tests do not share one bucket."""
    n = next(_addr)
    host = BASE.replace("localhost", "127.0.0.1")
    return httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address=f"127.0.0.{n}"), timeout=20)


def good(**kw):
    tag = uuid.uuid4().hex[:10]
    return {"name": "Dana Cole", "email": f"qa-{tag}@example.com", "company": f"QA Co {tag}", "locations": 120, "consent": True, **kw}


def internal_headers():
    key = ENV.get("INTERNAL_API_KEY")
    if not key:
        pytest.skip("no INTERNAL_API_KEY in .env")
    return {"X-Internal-Key": key}


def mail_for(needle: str, want: int, timeout: float = 12.0):
    """Wait until `want` messages mention `needle` (in To or body) and return them."""
    end = time.time() + timeout
    found = []
    while time.time() < end:
        try:
            found = [m for m in httpx.get(f"{MAIL}/messages", timeout=3).json() if needle in m["to"] or needle in m["body"]]
        except httpx.HTTPError:
            pytest.skip("mail sink not running")
        if len(found) >= want:
            return found
        time.sleep(0.25)
    return found


def lead_row(c: httpx.Client, lead_id: str, timeout: float = 12.0, until=lambda r: r["notify_status"] == "sent"):
    end = time.time() + timeout
    row = None
    while time.time() < end:
        row = next((r for r in httpx.get(f"{LEAD_DIRECT}/api/v1/leads/admin/list", headers=internal_headers(), timeout=20).json() if r["id"] == lead_id), None)
        if row and until(row):
            return row
        time.sleep(0.4)
    return row


# =============================================================================================== static
def test_every_form_control_has_a_label_a_hint_target_and_an_error_line():
    php = read(THEME / "template-parts/form-lead.php")
    assert "<label for=" in php and "aria-describedby" in php and "aria-required" in php
    for needle in ('name="consent"', 'name="website"', 'tabindex="-1"', 'aria-hidden="true"', 'data-legal="privacy"', "home_url('/privacy/')", "data-summary", "data-done", 'role="alert"'):
        assert needle in php, needle
    assert " style=" not in php, "no inline styles: they block a strict Content-Security-Policy (Task 11.2)"
    for name in ("name", "email", "company", "locations", "message"):
        assert f"$field('{name}'" in php
    assert "autocomplete' => 'name'" in php and "autocomplete' => 'email'" in php and "autocomplete' => 'organization'" in php


def test_forms_js_never_puts_user_text_into_html():
    js = read(THEME / "assets/js/forms.js")
    assigned = re.findall(r"\.innerHTML\s*=\s*([^;]+);", js)
    assert all(a.strip() == "''" for a in assigned), f"innerHTML may only be cleared, found {assigned}"
    assert "document.write" not in js and "eval(" not in js and "insertAdjacentHTML" not in js


def test_browser_rules_match_the_lead_service_rules():
    """The JavaScript checks must not be stricter or looser than LeadIn, or a visitor gets blocked (or bounced) for nothing."""
    from lead_service.schemas import LeadIn
    js = read(THEME / "assets/js/forms.js")
    fields = LeadIn.model_fields
    loc = {type(m).__name__: getattr(m, "ge", None) or getattr(m, "le", None) for m in fields["locations"].metadata}
    assert loc == {"Ge": 1, "Le": 5000}
    assert "+v >= 1 && +v <= 5000" in js
    assert fields["name"].metadata[0].min_length == 2 and "name: function (v) { return v.length >= 2" in js
    assert fields["company"].metadata[0].min_length == 2 and "company: function (v) { return v.length >= 2" in js
    php = read(THEME / "template-parts/form-lead.php")
    for field in ("name", "company", "message"):
        limit = next(m.max_length for m in fields[field].metadata if hasattr(m, "max_length"))
        assert f"'maxlength' => {limit}" in php, f"{field}: the input must stop at the length the service accepts ({limit})"


def test_nginx_gives_the_wordpress_form_route_the_form_rate_limit():
    conf = read(ROOT / "infra/nginx/weam-server.conf")
    block = conf[conf.index("location ^~ /wp-json/weam/v1/lead/"):]
    assert "limit_req zone=forms" in block.split("}")[0]


# ---- cross-language signature --------------------------------------------------------------------------------------
PHP = Path.home() / "weam-tools/php/php.exe"
PROXY_PHP = ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-rest-proxy.php"
PHP_HARNESS = r"""<?php
define('ABSPATH', '/');
function add_action(...$a) {}
class WP_Error { public $code; public $status; function __construct($c, $m, $d = []) { $this->code = $c; $this->status = $d['status'] ?? 0; } }
class WP_REST_Request implements ArrayAccess {
    function __construct(private string $body, private array $p = []) {}
    function get_body() { return $this->body; }
    function offsetGet($k): mixed { return $this->p[$k] ?? null; }
    function offsetExists($k): bool { return isset($this->p[$k]); }
    function offsetSet($k, $v): void {} function offsetUnset($k): void {}
}
class WP_REST_Response {}
class Weam_Settings { static function get($k, $d = '') { return $k === 'hmac_secret' ? getenv('T_SECRET') : $d; } }
require getenv('T_PROXY');
$mode = getenv('T_MODE');
if ($mode === 'sign') {
    echo json_encode(Weam_REST_Proxy::sign(file_get_contents(getenv('T_BODY')), getenv('T_SECRET'), (int) getenv('T_NOW')));
} else {
    $r = Weam_REST_Proxy::lead(new WP_REST_Request(file_get_contents(getenv('T_BODY')), ['kind' => 'pilot']));
    echo json_encode(['class' => get_class($r), 'code' => $r->code ?? null, 'status' => $r->status ?? null]);
}
"""


def php_run(tmp_path, mode, body: bytes, secret="s3cret-s3cret-s3cret-s3cret", now=1_800_000_000):
    if not PHP.exists():
        pytest.skip("portable PHP not installed")
    (tmp_path / "h.php").write_text(PHP_HARNESS, encoding="utf-8")
    (tmp_path / "body.bin").write_bytes(body)
    env = {**os.environ, "T_MODE": mode, "T_BODY": str(tmp_path / "body.bin"), "T_SECRET": secret, "T_NOW": str(now), "T_PROXY": str(PROXY_PHP)}
    r = subprocess.run([str(PHP), str(tmp_path / "h.php")], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    return json.loads(r.stdout)


UNICODE_BODY = json.dumps({"name": "Hélène 日本 ✓", "message": 'quote " slash / \\ nl \n'}, ensure_ascii=False).encode()


@pytest.mark.parametrize("body", [b'{"name":"Dana"}', UNICODE_BODY, b'{"a":"' + b"x" * 5000 + b'"}'])
def test_php_signature_is_accepted_by_the_python_verifier(tmp_path, body):
    secret, now = "s3cret-s3cret-s3cret-s3cret", 1_800_000_000
    h = php_run(tmp_path, "sign", body, secret, now)
    assert h["X-Weam-Timestamp"] == str(now)
    assert h["X-Weam-Signature"] == sign(secret, body, now)[1], "PHP and Python must produce identical signatures"
    assert verify_signature(secret, body, h["X-Weam-Timestamp"], h["X-Weam-Signature"], tolerance=10**9)
    assert not verify_signature(secret, body + b" ", h["X-Weam-Timestamp"], h["X-Weam-Signature"], tolerance=10**9)
    assert not verify_signature("another-secret-another-secret", body, h["X-Weam-Timestamp"], h["X-Weam-Signature"], tolerance=10**9)


def test_php_proxy_refuses_to_run_without_a_secret_and_rejects_bad_bodies(tmp_path):
    assert php_run(tmp_path, "lead", b'{"a":1}', secret="") == {"class": "WP_Error", "code": "weam_not_configured", "status": 503}
    for bad in (b"", b"not json", b"123", b'"text"', b'{"a":"' + b"x" * 21000 + b'"}'):
        r = php_run(tmp_path, "lead", bad)
        assert (r["class"], r["code"], r["status"]) == ("WP_Error", "weam_bad_request", 400), bad[:20]


# =============================================================================================== live API
@live
def test_gateway_returns_field_errors_in_plain_words():
    with api_client() as c:
        r = c.post("/api/v1/leads/pilot", json={"name": "D", "email": "nope", "company": "", "locations": 0, "consent": False})
    assert r.status_code == 422
    errors = r.json()["errors"]
    assert set(errors) == {"name", "email", "company", "locations", "consent"} and "name@company.com" in errors["email"]
    assert "nope" not in r.text


@live
@pytest.mark.parametrize("kind,page", KINDS)
def test_lead_reaches_the_team_and_the_visitor_within_ten_seconds(kind, page):
    """The Phase 4 exit criterion, measured: POST -> stored -> team email with routing, campaign and source -> acknowledgement."""
    body = good(utm={"utm_source": "qa-run", "utm_campaign": "phase4"}, source_path=f"{page}#hero", message="Please call after 3pm")
    with api_client() as c:
        t0 = time.time()
        r = c.post(f"/api/v1/leads/{kind}", json=body)
        assert r.status_code == 201, r.text
        lead_id = r.json()["id"]
        mails = mail_for(body["email"], 2)
        elapsed = time.time() - t0
        assert len(mails) == 2, f"expected team + acknowledgement, got {[m['subject'] for m in mails]}"
        assert elapsed < 10, f"lead to both emails took {elapsed:.1f}s"
        ack = next(m for m in mails if m["to"] == body["email"])
        team = next(m for m in mails if m["to"] != body["email"])
        assert "Thanks from Weam" in ack["subject"] and "Dana Cole" in ack["body"]
        assert body["company"] in team["subject"] and "over 100" in team["subject"] and team["reply_to"] == body["email"]
        for needle in (f"Came from: {page}#hero", "utm_source=qa-run", "utm_campaign=phase4", "Locations: 120", "Please call after 3pm", lead_id):
            assert needle in team["body"], needle
        assert "bcc" not in team["headers"]
        row = lead_row(c, lead_id)
        assert row["notify_status"] == "sent" and row["utm"]["utm_source"] == "qa-run" and row["source_path"] == f"{page}#hero" and row["size_tier"] == "overlay"
        assert row["notify_result"]["team_email"] == "sent" and row["notify_result"]["ack_email"] == "sent"


@live
def test_a_double_submit_through_the_gateway_is_one_lead_and_one_pair_of_emails():
    body = good()
    with api_client() as c:
        a, b = c.post("/api/v1/leads/book-call", json=body).json(), c.post("/api/v1/leads/book-call", json={**body, "email": body["email"].upper()}).json()
        assert a["id"] == b["id"]
        time.sleep(3)
        assert len(mail_for(body["email"], 2)) == 2


@live
def test_header_injection_through_the_form_does_not_reach_the_mail():
    body = good(name="Eve\r\nBcc: victim@example.com", company="Acme\r\nX-Evil: 1")
    with api_client() as c:
        assert c.post("/api/v1/leads/pilot", json=body).status_code == 201
    team = [m for m in mail_for(body["email"], 2) if m["to"] != body["email"]][0]
    assert "bcc" not in team["headers"] and "x-evil" not in team["headers"] and "\n" not in team["subject"]


@live
def test_the_signed_route_is_public_but_useless_without_a_valid_signature():
    raw = json.dumps(good(website="bot")).encode()
    with api_client() as c:
        assert c.post("/api/v1/leads/signed/book-call", content=raw, headers={"Content-Type": "application/json"}).status_code == 401
        ts, sig = sign("wrong-secret-wrong-secret-wrong-secret", raw)
        assert c.post("/api/v1/leads/signed/book-call", content=raw, headers={"X-Weam-Timestamp": ts, "X-Weam-Signature": sig}).status_code == 401
        secret = ENV.get("HMAC_SECRET")
        if not secret:
            pytest.skip("no HMAC_SECRET in .env")
        ts, sig = sign(secret, raw)
        ok = c.post("/api/v1/leads/signed/book-call", content=raw, headers={"X-Weam-Timestamp": ts, "X-Weam-Signature": sig, "Content-Type": "application/json"})
        assert ok.status_code == 201 and ok.json()["id"] == "ignored"
        ts, sig = sign(secret, raw, int(time.time()) - 3600)
        assert c.post("/api/v1/leads/signed/book-call", content=raw, headers={"X-Weam-Timestamp": ts, "X-Weam-Signature": sig}).status_code == 401, "old signatures are replays"


@live
def test_wordpress_proxy_signs_and_the_lead_service_accepts_it():
    """WordPress (PHP) signs, the lead service (Python) verifies: proves both sides hold the same secret and the same algorithm."""
    with api_client() as c:
        ok = c.post("/wp-json/weam/v1/lead/pilot", json=good(website="bot"))
        assert ok.status_code == 201 and ok.json()["id"] == "ignored", ok.text
        bad = c.post("/wp-json/weam/v1/lead/pilot", json=good(email="nope"))
        assert bad.status_code == 422 and "email" in bad.json()["errors"], "the lead service's field errors pass straight through"
        assert c.post("/wp-json/weam/v1/lead/pilot", content=b"not json", headers={"Content-Type": "application/json"}).status_code in (400, 422)
        assert c.post("/wp-json/weam/v1/lead/newsletter", json=good()).status_code == 404


@live
def test_a_burst_of_fifty_posts_is_throttled_and_the_site_stays_up():
    """Task 4.5: one address posting 50 forms in a few seconds gets cut off; everyone else is unaffected."""
    codes = []
    with api_client() as attacker, api_client() as visitor:
        for _ in range(50):
            codes.append(attacker.post("/api/v1/leads/book-call", json=good(website="bot")).status_code)
        assert codes.count(429) >= 30, f"only {codes.count(429)} of 50 were throttled: {codes}"
        assert codes.count(201) <= 15, "the burst allowance is 10 on top of the rate"
        assert visitor.post("/api/v1/leads/book-call", json=good(website="bot")).status_code == 201, "another address must not be affected"
        assert visitor.get("/").status_code in (200, 301)
        retry = attacker.post("/api/v1/leads/book-call", json=good(website="bot"))
        assert retry.status_code == 429


@live
def test_a_burst_on_the_wordpress_route_is_throttled_before_it_ties_up_php():
    codes = []
    with api_client() as c:
        for _ in range(30):
            codes.append(c.post("/wp-json/weam/v1/lead/book-call", json=good(website="bot")).status_code)
    assert codes.count(429) >= 12, codes


# =============================================================================================== live browser
async def open_form(b, kind_page: str, width=1280, height=900, query=""):
    page = await b.new_page(width, height)
    await page.goto(f"{BASE}{kind_page}?nocache=1{query}", settle_ms=900)
    await page.evaluate("""window.__posts = []; const orig = window.fetch.bind(window);
        window.fetch = (u, o) => { if (/\\/leads\\/(book-call|pilot)/.test(String(u))) window.__posts.push(String(u)); return orig(u, o); };""")
    return page


async def fill_valid(page, email=None):
    email = email or f"qa-{uuid.uuid4().hex[:10]}@example.com"
    for sel, val in [("[name=name]", "Dana Cole"), ("[name=email]", email), ("[name=company]", "QA Co"), ("[name=locations]", "45"), ("[name=consent]", "on")]:
        await page.fill(f"form[data-weam-form] {sel}", val)
    return email


@live_browser
@pytest.mark.parametrize("kind,page", KINDS)
def test_form_has_accessible_names_and_a_sensible_keyboard_order(kind, page):
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, page)
            audit = json.loads(await p.evaluate("""JSON.stringify([...document.querySelectorAll('form[data-weam-form] input, form[data-weam-form] textarea')].filter(e => !e.closest('.hp')).map(e => ({
                name: e.name, label: (e.labels[0] ? e.labels[0].textContent.replace('*', '').trim() : ''), required: e.required, ariaRequired: e.getAttribute('aria-required'),
                describedby: (e.getAttribute('aria-describedby') || '').split(' ').filter(Boolean).every(id => document.getElementById(id)), auto: e.autocomplete, tab: e.tabIndex })))"""))
            await p.evaluate("document.querySelector('[name=name]').focus()")
            order = [await p.evaluate("document.activeElement.name || document.activeElement.tagName")]
            for _ in range(8):
                await p.press("Tab")
                order.append(await p.evaluate("document.activeElement.name || document.activeElement.type || document.activeElement.tagName"))
            return audit, order, await p.evaluate("document.querySelector('form[data-weam-form]').getAttribute('aria-label')")
    audit, order, label = asyncio.run(go())
    assert all(a["label"] and a["describedby"] and a["tab"] == 0 for a in audit), audit
    assert all(a["ariaRequired"] == "true" for a in audit if a["required"]) and {a["name"] for a in audit if a["required"]} == {"name", "email", "company", "locations", "consent"}
    assert {a["name"]: a["auto"] for a in audit if a["name"] in ("name", "email", "company")} == {"name": "name", "email": "email", "company": "organization"}
    expected = ["name", "email", "company", "locations"] + (["stack"] if kind == "pilot" else []) + ["message", "consent", "A", "submit"]
    assert order[:len(expected)] == expected, f"tab order {order}: the honeypot must be skipped, then consent, the privacy link, and the submit button last"
    assert label


@live_browser
def test_empty_submit_lists_every_problem_next_to_its_field_and_sends_nothing():
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, "/book-a-call/")
            await p.click("form[data-weam-form] button[type=submit]")
            await p.wait(300)
            state = json.loads(await p.evaluate("""JSON.stringify({
                summaryShown: !document.querySelector('[data-summary]').hidden, focusIsSummary: document.activeElement === document.querySelector('[data-summary]'),
                items: [...document.querySelectorAll('[data-summary-list] a')].map(a => a.textContent),
                invalid: [...document.querySelectorAll('[aria-invalid=true]')].map(e => e.name),
                errors: [...document.querySelectorAll('.field__err:not([hidden])')].map(e => e.textContent), posts: window.__posts.length,
                linked: [...document.querySelectorAll('[aria-invalid=true]')].every(e => document.getElementById(e.getAttribute('aria-describedby').split(' ').pop()).textContent.length > 0)})"""))
            await p.click("[data-summary-list] li:nth-child(2) a")
            state["focus_after_link"] = await p.evaluate("document.activeElement.name")
            await p.fill("[name=email]", "someone@company.com")
            state["email_cleared"] = await p.evaluate("!document.querySelector('[name=email]').hasAttribute('aria-invalid') && document.getElementById('f-email-err').hidden")
            state["others_remain"] = await p.evaluate("document.querySelectorAll('[aria-invalid=true]').length")
            return state
    s = asyncio.run(go())
    assert s["summaryShown"] and s["focusIsSummary"] and s["posts"] == 0
    assert set(s["invalid"]) == {"name", "email", "company", "locations", "consent"} and len(s["items"]) == 5 and s["linked"]
    assert all(e for e in s["errors"]) and any("name@company.com" in e for e in s["errors"])
    assert s["focus_after_link"] == "email" and s["email_cleared"] and s["others_remain"] == 4


@live_browser
def test_a_problem_only_the_server_knows_about_is_shown_on_its_field_and_nothing_is_lost():
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, "/book-a-call/")
            await fill_valid(p, email="someone@example.test")        # looks fine to the browser; the service rejects reserved test domains
            await p.click("form[data-weam-form] button[type=submit]")
            await p.wait_for("document.querySelector('[name=email]').getAttribute('aria-invalid') === 'true'", 8000)
            return json.loads(await p.evaluate("""JSON.stringify({err: document.getElementById('f-email-err').textContent, formVisible: !document.querySelector('form[data-weam-form]').hidden,
                company: document.querySelector('[name=company]').value, btn: document.querySelector('button[type=submit]').disabled, label: document.querySelector('button[type=submit]').textContent,
                posts: window.__posts.length, focus: document.activeElement.hasAttribute('data-summary'), doneHidden: document.querySelector('[data-done]').hidden})"""))
    s = asyncio.run(go())
    assert "name@company.com" in s["err"] and s["formVisible"] and s["company"] == "QA Co" and s["btn"] is False and s["label"] == "Book a call"
    assert s["posts"] == 1 and s["focus"] and s["doneHidden"]


FAILURES = [
    ("Promise.reject(new TypeError('Failed to fetch'))", "could not reach the server"),
    ("Promise.resolve(new Response('<html>Too many requests</html>', {status: 429}))", "Too many requests"),
    ("Promise.resolve(new Response('<html>Bad gateway</html>', {status: 502}))", "Nothing is lost"),
    ("Promise.resolve(new Response('{\"detail\":\"x\"}', {status: 500, headers: {'Content-Type': 'application/json'}}))", "Nothing is lost"),
]


@live_browser
@pytest.mark.parametrize("stub,needle", FAILURES)
def test_when_sending_fails_the_visitor_gets_a_clear_message_and_keeps_their_answers(stub, needle):
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, "/request-a-pilot/")
            await p.evaluate(f"window.fetch = (u, o) => /leads\\/(pilot|book-call)/.test(String(u)) ? ({stub}) : Promise.resolve(new Response(null, {{status: 204}}))")
            email = await fill_valid(p)
            await p.fill("form[data-weam-form] [name=stack]", "QuickBooks, Xero")
            await p.click("form[data-weam-form] button[type=submit]")
            await p.wait_for("!document.querySelector('[data-summary]').hidden", 5000)
            s = json.loads(await p.evaluate("""JSON.stringify({title: document.querySelector('[data-summary-title]').textContent, focus: document.activeElement.hasAttribute('data-summary'),
                email: document.querySelector('[name=email]').value, stack: document.querySelector('[name=stack]').value, btn: document.querySelector('button[type=submit]').disabled,
                formVisible: !document.querySelector('form[data-weam-form]').hidden, doneHidden: document.querySelector('[data-done]').hidden, busy: document.querySelector('form').hasAttribute('aria-busy')})"""))
            return s, email
    s, email = asyncio.run(go())
    assert needle in s["title"] and s["focus"] and s["email"] == email and s["stack"] == "QuickBooks, Xero"
    assert s["btn"] is False and s["formVisible"] and s["doneHidden"] and not s["busy"]


@live_browser
@pytest.mark.parametrize("kind,page", KINDS)
def test_a_really_dropped_connection_keeps_the_answers_and_the_retry_sends_one_lead(kind, page):
    """Task 12.1 'offline': the browser itself loses the network (not a stubbed fetch); coming back online and pressing the button again must work."""
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, page)
            email = await fill_valid(p)
            await p.fill("form[data-weam-form] [name=company]", "Offline Co")
            await p.offline(True)
            await p.click("form[data-weam-form] button[type=submit]")
            await p.wait_for("!document.querySelector('[data-summary]').hidden", 8000)
            failed = json.loads(await p.evaluate("""JSON.stringify({title: document.querySelector('[data-summary-title]').textContent,
                email: document.querySelector('[name=email]').value, company: document.querySelector('[name=company]').value,
                btn: document.querySelector('button[type=submit]').disabled, formVisible: !document.querySelector('form[data-weam-form]').hidden,
                doneHidden: document.querySelector('[data-done]').hidden, busy: document.querySelector('form').hasAttribute('aria-busy')})"""))
            await p.offline(False)
            await p.click("form[data-weam-form] button[type=submit]")
            ok = await p.wait_for("!document.querySelector('[data-done]').hidden", 12000)
            return failed, ok, email, await p.evaluate("window.__posts.length")
    failed, ok, email, posts = asyncio.run(go())
    assert "could not reach the server" in failed["title"]
    assert failed["email"] == email and failed["company"] == "Offline Co"
    assert failed["btn"] is False and failed["formVisible"] and failed["doneHidden"] and not failed["busy"]
    assert ok and posts == 2, f"one failed attempt and one retry expected, saw {posts}"
    assert len(mail_for(email, 2)) == 2, "the retry must produce exactly one pair of emails (team + visitor)"


@live_browser
@pytest.mark.parametrize("kind,page", KINDS)
def test_success_replaces_the_form_in_place_and_a_double_click_sends_once(kind, page):
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, page)
            email = await fill_valid(p)
            before = await p.evaluate("location.href")
            await p.evaluate("(() => { const b = document.querySelector('form[data-weam-form] button[type=submit]'); b.click(); b.click(); })()")
            ok = await p.wait_for("!document.querySelector('[data-done]').hidden", 12000)
            s = json.loads(await p.evaluate("""JSON.stringify({posts: window.__posts.length, same: location.href, formHidden: document.querySelector('form[data-weam-form]').hidden,
                focus: document.activeElement.getAttribute('data-done-title') !== null, text: document.querySelector('[data-done]').textContent.replace(/\\s+/g, ' '),
                next: document.querySelector('.next') !== null})"""))
            s.update(ok=ok, before=before, email=email)
            return s
    s = asyncio.run(go())
    assert s["ok"] and s["posts"] == 1, f"expected exactly one request, saw {s['posts']}"
    assert s["same"] == s["before"] and s["formHidden"] and s["focus"] and s["next"]
    assert "Thanks, we have your request" in s["text"] and f"We will write to {s['email']}" in s["text"] and "email you shortly" in s["text"]
    assert len(mail_for(s["email"], 2)) == 2


@live_browser
def test_a_keyboard_only_visitor_can_complete_and_send_the_form():
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, "/book-a-call/")
            await p.evaluate("document.querySelector('[name=name]').focus()")
            email = f"qa-{uuid.uuid4().hex[:10]}@example.com"
            for text in ("Kay Board", email, "Keys Only Co", "33"):          # type into each field, move with Tab
                for ch in text:
                    await p.cdp.call("Input.dispatchKeyEvent", type="char", text=ch)
                await p.press("Tab")
            await p.press("Tab")                                            # message
            await p.press(" ")                                              # consent checkbox
            await p.press("Tab")                                            # the privacy notice link
            await p.press("Tab")
            await p.press("Enter")                                          # submit button
            ok = await p.wait_for("!document.querySelector('[data-done]').hidden", 12000)
            return ok, email, await p.evaluate("document.activeElement.hasAttribute('data-done-title')")
    ok, email, focus = asyncio.run(go())
    assert ok and focus
    assert len(mail_for(email, 2)) == 2


PREFILL = [
    ("&locations=250&stack=QuickBooks,Xero", "250", "QuickBooks,Xero"),
    ("&locations=abc", "", ""), ("&locations=99999", "", ""), ("&locations=0", "", ""), ("&locations=12.5", "", ""),
    ("&locations=7&stack=" + "x" * 900, "7", "x" * 400),
]


@live_browser
@pytest.mark.parametrize("query,expect_loc,expect_stack", PREFILL)
def test_the_pilot_form_prefills_only_valid_values_from_the_address(query, expect_loc, expect_stack):
    async def go():
        async with probe.Browser() as b:
            p = await open_form(b, "/request-a-pilot/", query=query)
            return await p.evaluate("document.querySelector('[name=locations]').value"), await p.evaluate("document.querySelector('[name=stack]').value")
    assert asyncio.run(go()) == (expect_loc, expect_stack)


SLIDE = "(n) => { const i = document.querySelector('[name=locations]'); i.value = n; i.dispatchEvent(new Event('input', {bubbles: true})); }"


@live_browser
def test_the_calculator_hands_the_number_of_locations_to_the_form():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/?nocache=1", settle_ms=1200)
            await p.evaluate(f"({SLIDE})(300)")
            assert await p.wait_for("document.querySelector('[data-weam-calc] a[data-cta=pilot]').href.includes('locations=300')", 6000)
            href = await p.evaluate("document.querySelector('[data-weam-calc] a[data-cta=pilot]').getAttribute('href')")
            await p.click("[data-weam-calc] a[data-cta=pilot]")
            assert await p.wait_for("location.pathname.includes('request-a-pilot')", 8000)
            await p.wait_for("document.querySelector('[name=locations]') && document.querySelector('[name=locations]').value === '300'", 8000)     # the form script runs a moment after the URL changes
            return href, await p.evaluate("document.querySelector('[name=locations]').value")
    href, value = asyncio.run(go())
    assert href.startswith("/request-a-pilot/") and value == "300"


@live_browser
def test_campaign_tags_and_the_button_that_was_clicked_travel_with_the_lead():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/?nocache=1&utm_source=newsletter&utm_medium=email&utm_campaign=qa-spring", settle_ms=1200)
            await p.evaluate(f"({SLIDE})(150)")
            await p.wait_for("document.querySelector('[data-weam-calc] a[data-cta=pilot]').href.includes('locations=150')", 6000)
            await p.click("[data-weam-calc] a[data-cta=pilot]")
            assert await p.wait_for("location.pathname.includes('request-a-pilot')", 8000)
            await p.wait(500)
            email = await fill_valid(p)
            await p.click("form[data-weam-form] button[type=submit]")
            assert await p.wait_for("!document.querySelector('[data-done]').hidden", 12000)
            return email
    email = asyncio.run(go())
    team = [m for m in mail_for(email, 2) if m["to"] != email][0]
    for needle in ("Came from: /#calculator", "utm_source=newsletter", "utm_medium=email", "utm_campaign=qa-spring", "Locations: 45"):
        assert needle in team["body"], needle


@live_browser
@pytest.mark.parametrize("path", ["/book-a-call/", "/request-a-pilot/"])
def test_form_pages_pass_contrast_overflow_and_tap_targets_with_and_without_errors(path):
    async def go():
        out = {}
        async with probe.Browser() as b:
            for width, height, mobile in ((390, 844, True), (768, 1024, False), (1280, 900, False)):
                p = await b.new_page(width, height, mobile=mobile)
                await p.goto(f"{BASE}{path}?nocache=1", settle_ms=900)
                out[f"{width}-clean"] = (await p.contrast_failures(), await p.tap_targets(), (await p.snapshot()).horizontal_overflow)
                await p.click("form[data-weam-form] button[type=submit]")
                await p.wait(300)
                out[f"{width}-errors"] = (await p.contrast_failures(), await p.tap_targets(), (await p.snapshot()).horizontal_overflow)
        return out
    for key, (contrast, taps, overflow) in asyncio.run(go()).items():
        assert not [c for c in contrast if c.get("ratio") is not None], f"{key} contrast: {contrast}"
        assert not [t for t in taps if min(t["w"], t["h"]) < 44], f"{key} tap targets: {taps}"
        assert not overflow, f"{key} sideways scroll"


@live
def test_book_page_shows_the_scheduling_embed_only_when_a_https_link_is_configured():
    html = httpx.get(f"{BASE}/book-a-call/?nocache=1").text
    configured = ENV.get("WEAM_BOOKING_URL", "").startswith("https://")
    assert ('class="booking"' in html) == configured and ("Choose a time now" in html) == configured
    assert "['https']" in read(THEME / "inc/template-tags.php"), "only https links may be used"
