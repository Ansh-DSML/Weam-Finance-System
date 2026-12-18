"""
FILE: tests/qa/test_integrations_wall.py
DOES: QA for Phase 6 (Tasks 6.1-6.2): a connector wall and connector pages that say only what is true.
HOLDS: Static checks (no browser request for the wall, the connectors grouped by kind of tool with two cards each and the full list folded away, safe JSON-LD, the 404 rule), the generated status document being current, live checks that the wall equals the service's
      catalogue (counts, labels, no sync mode, no links while nothing is live), filtering and the announcement in a real browser, and fixture scenarios (made with WP-CLI and a
      temporary catalogue, always cleaned up): a live connector gets a linked card and a page with valid Service + BreadcrumbList data, while every way of being
      "not really live" (no date, future date, bad date, draft, catalogue disagrees, absent from the catalogue) is a 404 with no link; and the service being unreachable.
"""
import asyncio
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from qa_helpers import ROOT, find_php, load_script, read, wp_cli

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
PLUGIN = ROOT / "wordpress/wp-content/plugins/weam-core/includes"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
SYNC_WORDS = re.compile(r"real-time|webhook|daily|scheduled|bank feed", re.I)


# ---------------------------------------------------------------- static

def test_the_wall_is_part_of_the_page_and_the_script_only_filters():
    js = read(THEME / "assets/js/integrations.js")
    assert "fetch(" not in js and "XMLHttpRequest" not in js and "innerHTML" not in js, "no browser request, no HTML built from data"
    php = read(THEME / "template-parts/section-integrations-wall.php")
    assert "weam_catalogue()" in php and "esc_html($item['name'])" in php and "esc_html($item['sync_label'])" in php
    assert "data-wall-pills hidden" in php, "buttons that do nothing without JavaScript must not be shown without it"
    assert "<noscript>" not in php, "nothing is hidden from visitors without JavaScript, so there is nothing to apologise for"


def test_structured_data_cannot_be_broken_out_of_and_has_the_two_types_asked_for():
    schema = read(PLUGIN / "class-weam-schema.php")
    assert "JSON_HEX_TAG" in schema and "JSON_HEX_AMP" in schema
    assert "'@type' => 'Service'" in schema and "'@type' => 'BreadcrumbList'" in schema
    assert "aggregateRating" not in schema and "'offers'" not in schema and "review" not in schema.lower(), "no ratings, prices or reviews we cannot prove"


def test_a_page_that_is_not_live_and_verified_is_a_404():
    cat = read(THEME / "inc/catalogue.php")
    assert "set_404()" in cat and "status_header(404)" in cat and "nocache_headers()" in cat
    assert "Weam_CPT::verified_on" in cat and "=== 'live'" in cat


def test_the_status_document_is_current():
    out = subprocess.run([sys.executable, str(ROOT / "scripts/catalogue_report.py"), "--check"], capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_the_claims_register_count_matches_the_catalogue():
    n = len(json.loads(read(ROOT / "services/integrations/data/integrations.json"))["items"])
    row = next(line for line in read(ROOT / "docs/CLAIMS_REGISTER.md").splitlines() if line.startswith("| 8 |"))
    assert f"{n} connectors listed" in row, f"register row 8 must say {n}"


def test_the_template_for_the_page_uses_the_integrations_template_name():
    assert "Template Name: Integrations" in read(THEME / "page-templates/template-integrations.php")


def php_json(code: str):
    exe = find_php()
    if not exe:
        pytest.skip("PHP not installed")
    stubs = "define('ABSPATH','x'); require '" + (THEME / "inc/integration-cards.php").as_posix() + "'; "
    out = subprocess.run([exe, "-r", stubs + code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr[-500:]
    return json.loads(out.stdout)


def test_each_kind_of_tool_has_one_sentence_and_two_cards_with_three_plain_lines_that_name_real_catalogue_entries():
    data = json.loads(read(ROOT / "services/integrations/data/integrations.json"))
    copy = php_json("echo json_encode(weam_integration_cards());")
    slugs = {i["slug"]: i["category"] for i in data["items"]}
    assert set(copy) == {c["key"] for c in data["categories"]}, "every kind of tool has its words, and none is invented"
    banned = re.compile(r"\b(unlock|seamless(ly)?|leverage|empower|supercharge|robust|holistic|streamline|world-class|best-in-class|powerful)\b", re.I)
    for key, block in copy.items():
        assert block["lead"].endswith(".") and len(block["lead"].split()) <= 22, key
        assert 1 <= len(block["cards"]) <= 2, f"{key}: two cards at most, so the page is not a wall again"
        for slug, (desc, lines) in block["cards"].items():
            assert slugs.get(slug) == key, f"{slug} is not a {key} connector in the catalogue"
            assert len(lines) == 3 and all(len(x.split()) <= 9 for x in lines) and len(desc.split()) <= 12, slug
            blob = " ".join([desc, *lines, block["lead"]])
            assert not re.search(r"[$%\d]|[\u2013\u2014]", blob) and not banned.search(blob) and not SYNC_WORDS.search(blob), f"{slug}: no figure, no dash, no filler, no sync claim"
            assert not re.search(r"\b(is live|are live|works today|already connects|certified|official partner)\b", blob, re.I), slug
    featured = sum(len(b["cards"]) for b in copy.values())
    assert featured == 16 < len(data["items"]) / 2, "fewer than half the connectors get a card: the rest are counted and listed in the folded list"


def test_the_monogram_of_a_card_without_a_logo_file_is_two_letters():
    for name, want in (("Sage Intacct", "SI"), ("Stripe", "St"), ("Bank feeds", "BF"), ("ADP", "AD"), ("Microsoft Dynamics 365", "MD"), ("X", "X")):
        assert php_json(f"echo json_encode(weam_integration_monogram({json.dumps(name)}));") == want, name


def test_the_page_groups_the_connectors_and_the_full_list_is_folded_but_still_in_the_html():
    php = read(THEME / "template-parts/section-integrations-wall.php")
    assert php.count("<section") == 1 and php.count("</section>") == 1, "one section, so the wall is one block from its opening tag to its closing tag"
    assert '<h3 class="cat__h">' in php and '<ul class="cat__cards">' in php and 'class="icard"' in php and '<h4 class="icard__name">' in php
    assert "$item['sync_label']" in php and "Active" not in php, "the badge says what the catalogue says: On request, Beta, or the sync mode once verified"
    assert php.index('<details class="dir" data-wall-dir>') < php.index("data-wall-pills hidden") < php.index("data-wall-grid"), "the category buttons and the full list are inside the fold"
    assert php.index('class="cat"') < php.index("data-wall-dir") and "<small>" in php.split("data-wall-grid")[1] and "<small>" not in php.split("data-wall-grid")[0], "a <small> status label exists only in the full list"
    assert "data-open-cat" in php and "hidden>Show them</button>" in php, "the button that opens the list on one kind of tool is hidden until the script runs"
    js = read(THEME / "assets/js/integrations.js")
    assert "data-open-cat" in js and "dir.open = true" in js and "fetch(" not in js and "innerHTML" not in js
    tpl = read(THEME / "page-templates/template-integrations.php")
    assert 'class="jump"' in tpl and tpl.index('class="jump"') < tpl.index("section-integrations-wall"), "jump links to each kind of tool sit under the intro, outside the wall"
    assert "integration-cards" in read(THEME / "functions.php")


def test_the_card_words_are_in_the_claims_register_as_intended_behaviour_not_as_a_live_feature():
    row = next(line for line in read(ROOT / "docs/CLAIMS_REGISTER.md").splitlines() if line.startswith("| 50 |"))
    assert "integrations" in row.lower() and "unverified" in row and "On request" in row


# ---------------------------------------------------------------- live: the wall equals the catalogue

def catalogue() -> dict:
    return httpx.get(f"{BASE}/api/v1/integrations/catalogue", timeout=10).json()


def wall_html(path="/integrations/") -> str:
    html = httpx.get(f"{BASE}{path}?nocache=1", timeout=20).text
    start = html.index("data-weam-wall")
    return html[start:html.index("</section>", start)]


@live
@pytest.mark.parametrize("path", ["/", "/integrations/"])
def test_the_wall_says_exactly_what_the_service_says(path):
    cat, html = catalogue(), wall_html(path)
    assert html.count('<li class="wall__item') == cat["counts"]["total"] == len(cat["items"])
    counts = cat["counts"]
    if counts["live"] == 0 and counts["beta"] == 0:
        assert f"No connectors are live yet. {counts['on_request']} are on request." in html
    for item in cat["items"]:
        assert item["name"] in html.replace("&amp;", "&")
    assert f"All ({counts['total']})" in html and all(f"{c['label']} ({c['count']})".replace("&", "&amp;") in html or f"{c['label']} ({c['count']})" in html for c in cat["categories"])


@live
def test_while_nothing_is_live_the_wall_shows_no_sync_mode_and_no_links():
    cat = catalogue()
    if cat["counts"]["live"]:
        pytest.skip("a connector is live now: the stricter fixture tests below cover this case")
    html = wall_html()
    labels = re.findall(r"<small>([^<]*)</small>", html)
    assert labels and set(labels) <= {"On request", "Beta"}, set(labels)
    line = re.search(r"data-wall-count>([^<]*)<", html).group(1)
    assert not SYNC_WORDS.search(line + " " + " ".join(labels)), "no sync mode may appear in a label or in the count line for a connector that is not live"      # product names such as 'Bank feeds' are not claims
    assert "<a " not in html, "no connector page exists, so nothing may link to one"


@live
def test_the_api_never_leaks_an_intended_sync_mode():
    cat = catalogue()
    for item in cat["items"]:
        if item["status"] != "live":
            assert item["sync_mode"] is None and item["sync_label"] in ("On request", "Beta"), item["slug"]
    r = httpx.get(f"{BASE}/api/v1/integrations/catalogue")
    assert "public" in r.headers["cache-control"]
    assert httpx.get(f"{BASE}/api/v1/integrations/catalogue").headers["x-cache"] in ("HIT", "UPDATING", "STALE")


@live
def test_the_integrations_address_serves_the_template_and_old_addresses_redirect():
    assert httpx.get(f"{BASE}/integrations/", follow_redirects=False).status_code == 200
    r = httpx.get(f"{BASE}/integrations-page/", follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"].endswith("/integrations/")
    assert httpx.get(f"{BASE}/integrations/does-not-exist/", follow_redirects=False).status_code == 404


# ---------------------------------------------------------------- live browser: filtering

def run(coro):
    return asyncio.run(coro)


@live_browser
def test_category_buttons_filter_the_wall_and_announce_the_result():
    cat = catalogue()
    target = next(c for c in cat["categories"] if c["count"] >= 3)

    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/integrations/?nocache=1", settle_ms=800)
            await p.evaluate("(() => { const d = document.querySelector(\'[data-wall-dir]\'); if (d) d.open = true; })()")
            shown_before = await p.evaluate("[...document.querySelectorAll('[data-wall-grid] > li')].filter(li => !li.hidden).length")
            pills_visible = await p.evaluate("!document.querySelector('[data-wall-pills]').hidden")
            await p.click(f"[data-wall-pills] button[data-k={target['key']}]")
            filtered = await p.evaluate("[...document.querySelectorAll('[data-wall-grid] > li')].filter(li => !li.hidden).map(li => li.dataset.category)")
            pressed = await p.evaluate("[...document.querySelectorAll('[data-wall-pills] button')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.k)")
            said = await p.evaluate("document.querySelector('[data-wall-status]').textContent")
            await p.click("[data-wall-pills] button[data-k=all]")
            after_all = await p.evaluate("[...document.querySelectorAll('[data-wall-grid] > li')].filter(li => !li.hidden).length")
            return shown_before, pills_visible, filtered, pressed, said, after_all
    before, visible, filtered, pressed, said, after_all = run(go())
    assert before == after_all == cat["counts"]["total"] and visible
    assert len(filtered) == target["count"] and set(filtered) == {target["key"]} and pressed == [target["key"]]
    assert said == f"Showing {target['count']} connectors in {target['label']}", said


@live_browser
def test_keyboard_users_can_reach_and_use_the_category_buttons():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/integrations/?nocache=1", settle_ms=800)
            await p.evaluate("(() => { const d = document.querySelector(\'[data-wall-dir]\'); if (d) d.open = true; })()")
            await p.evaluate("document.querySelector('[data-wall-pills] button[data-k=all]').focus()")
            await p.press("Tab")
            focused = await p.evaluate("document.activeElement.dataset.k")
            await p.press("Enter")
            await p.wait(150)
            n = await p.evaluate("[...document.querySelectorAll('[data-wall-grid] > li')].filter(li => !li.hidden).length")
            return focused, n
    focused, n = run(go())
    assert focused and focused != "all" and 0 < n < catalogue()["counts"]["total"]


@live_browser
@pytest.mark.parametrize("width,height,mobile", [(1280, 900, False), (390, 844, True), (320, 640, True)])
def test_the_wall_is_readable_and_usable_at_every_width(width, height, mobile):
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(width, height, mobile=mobile)
            await p.goto(f"{BASE}/integrations/?nocache=1", settle_ms=900)
            await p.evaluate("(() => { const d = document.querySelector(\'[data-wall-dir]\'); if (d) d.open = true; })()")
            fails = [f for f in await p.contrast_failures("[data-weam-wall]") if not f.get("unknown")]
            small = [t for t in await p.tap_targets("[data-weam-wall]") if t["h"] < 44]
            overflow = await p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            return fails, small, overflow
    fails, small, overflow = run(go())
    assert not fails, fails
    assert not small, small
    assert overflow <= 0


# ---------------------------------------------------------------- live: fixtures made with WP-CLI

def php_eval(code: str) -> str:
    return wp_cli("eval", code)


def set_catalogue(raw: dict | None, *, stale: dict | None = None, down: bool = False):
    """Put a catalogue into WordPress's cache (the same places the real fetch fills), so the page is built from it."""
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "c.json"
        f.write_text(json.dumps({"fresh": raw, "stale": stale}), encoding="utf-8")
        path = f.as_posix()
        php_eval(f"""$d = json_decode(file_get_contents('{path}'), true);
            delete_transient('weam_catalogue'); delete_transient('weam_catalogue_down'); delete_option('weam_catalogue_stale');
            if ($d['fresh']) set_transient('weam_catalogue', $d['fresh'], 600);
            if ($d['stale']) update_option('weam_catalogue_stale', $d['stale'], false);
            if ({'true' if down else 'false'}) set_transient('weam_catalogue_down', 1, 600);""")


def reset_catalogue():
    php_eval("delete_transient('weam_catalogue'); delete_transient('weam_catalogue_down'); delete_option('weam_catalogue_stale');")


def fixture_catalogue(live_slug="netsuite", beta_slug="xero", *, live_flag=True) -> dict:
    cat = catalogue()
    items = []
    for i in cat["items"]:
        i = dict(i)
        if live_flag and i["slug"] == live_slug:
            i.update(status="live", sync_mode="scheduled", sync_label="Scheduled", verified_on="2026-11-20")
        if i["slug"] == beta_slug:
            i.update(status="beta", sync_label="Beta")
        items.append(i)
    order = {"live": 0, "beta": 1, "on_request": 2}
    items.sort(key=lambda x: order[x["status"]])
    counts = {k: sum(1 for x in items if x["status"] == k) for k in order}
    counts["total"] = len(items)
    return {**cat, "items": items, "counts": counts}


@contextmanager
def connector_post(slug="netsuite", *, verified_on: str | None = "2026-11-20", status="publish", title="NetSuite"):
    pid = wp_cli("post", "create", "--post_type=weam_integration", f"--post_status={status}", f"--post_title={title}", f"--post_name={slug}",
                 "--post_excerpt=Fixture summary for QA.", "--post_content=<p>Free text from the editor.</p>", "--porcelain").strip()
    try:
        if verified_on is not None:
            wp_cli("post", "meta", "update", pid, "_weam_verified_on", verified_on)
        wp_cli("post", "meta", "update", pid, "_weam_syncs", "Vendor bills\nJournal entries\nRoyalty receivables")
        wp_cli("post", "meta", "update", pid, "_weam_setup_time", "Measured: 2 days in the pilot")
        wp_cli("post", "meta", "update", pid, "_weam_faq", "Is it read-only? | Yes, in the pilot it only read data.\nBroken line without a separator")
        yield pid
    finally:
        wp_cli("post", "delete", pid, "--force", check=False)


def page(path: str) -> httpx.Response:
    return httpx.get(f"{BASE}{path}?nocache=1", timeout=20, follow_redirects=False)


def json_ld(html: str) -> list[dict]:
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


@pytest.fixture()
def clean():
    reset_catalogue()
    yield
    reset_catalogue()


@live
def test_a_live_connector_gets_a_linked_card_and_a_complete_page(clean):
    set_catalogue(fixture_catalogue())
    with connector_post():
        wall = page("/integrations/").text
        assert "1 connector live, 1 in beta, 32 on request." in wall
        card = re.search(r'<li class="wall__item wall__item--live"[^>]*><a class="wall__link" href="([^"]+)">(.*?)</a></li>', wall, re.S)
        assert card and card.group(1).rstrip("/").endswith("/integrations/netsuite") and "NetSuite" in card.group(2) and "Scheduled" in card.group(2)
        assert wall.count('class="wall__item wall__item--beta"') == 1 and re.search(r"wall__item--beta[^>]*>.*?<small>Beta</small>", wall, re.S)
        assert wall.index("wall__item--live") < wall.index("wall__item--beta") < wall.index("wall__item--on-request"), "live first, then beta"
        r = page("/integrations/netsuite/")
        assert r.status_code == 200
        html = r.text
        for text in ("NetSuite integration", "Fixture summary for QA.", "Vendor bills", "Royalty receivables", "Measured: 2 days in the pilot", "Scheduled", "November 20, 2026",
                     "Free text from the editor.", "Is it read-only?", "is a trademark of its owner. weam|FinanceOS is not affiliated with or endorsed by them."):
            assert text in html, text
        assert "Broken line without a separator" not in html, "a malformed question line is dropped, not shown as text"
        assert set(re.findall(r'data-cta="([^"]+)"', html)) == {"book", "pilot"}
        docs = json_ld(html)
        types = {d["@type"]: d for d in docs}
        app = types["Service"]
        assert app["name"] == "weam|FinanceOS connector for NetSuite" and app["serviceType"] == "Integration"
        assert app["description"].endswith("Syncs: Vendor bills, Journal entries, Royalty receivables.") and app["provider"]["name"] == "Weam"
        assert not {"aggregateRating", "offers", "review"} & set(app)
        crumbs = types["BreadcrumbList"]["itemListElement"]
        assert [c["name"] for c in crumbs] == ["Home", "Integrations", "NetSuite"] and [c["position"] for c in crumbs] == [1, 2, 3]
        assert "item" not in crumbs[2] and crumbs[1]["item"].endswith("/integrations/")
        assert 'aria-label="Breadcrumb"' in html and 'aria-current="page"' in html and html.count("<h1") == 1


@live
@pytest.mark.parametrize("name,verified_on,status", [
    ("no date", None, "publish"),
    ("future date", (datetime.now(UTC) + timedelta(days=30)).strftime("%Y-%m-%d"), "publish"),
    ("impossible date", "2026-13-45", "publish"),
    ("not a date", "yesterday", "publish"),
    ("draft", "2026-11-20", "draft"),
])
def test_every_way_of_not_being_verified_is_a_404_even_when_the_catalogue_says_live(clean, name, verified_on, status):
    set_catalogue(fixture_catalogue())
    with connector_post(verified_on=verified_on, status=status):
        assert page("/integrations/netsuite/").status_code == 404, name
        wall = page("/integrations/").text
        assert 'class="wall__link"' not in wall, f"{name}: the wall must not link to a page that is not public"


@live
def test_a_page_the_catalogue_does_not_call_live_is_a_404_and_is_not_linked(clean):
    set_catalogue(fixture_catalogue(live_flag=False))                          # catalogue: netsuite is still on request
    with connector_post():                                                     # but someone published a verified page
        assert page("/integrations/netsuite/").status_code == 404
        assert 'class="wall__link"' not in page("/integrations/").text


@live
def test_a_page_for_a_connector_missing_from_the_catalogue_is_a_404(clean):
    set_catalogue(fixture_catalogue())
    slug = f"ghost-{uuid.uuid4().hex[:6]}"
    with connector_post(slug=slug, title="Ghost"):
        assert page(f"/integrations/{slug}/").status_code == 404


@live
def test_a_live_connector_without_a_page_is_shown_without_a_link(clean):
    set_catalogue(fixture_catalogue())
    wall = page("/integrations/").text
    live_card = re.search(r'<li class="wall__item wall__item--live"[^>]*>(.*?)</li>', wall, re.S).group(1)
    assert "<a " not in live_card and "Scheduled" in live_card


@live
def test_when_the_service_is_unreachable_the_last_good_copy_is_used_and_then_a_plain_message(clean):
    stale = fixture_catalogue()
    set_catalogue(None, stale=stale, down=True)                                # service marked down, an earlier copy exists
    wall = page("/integrations/")
    assert wall.status_code == 200 and "1 connector live, 1 in beta, 32 on request." in wall.text
    set_catalogue(None, stale=None, down=True)                                 # service down and nothing ever fetched
    r = page("/integrations/")
    assert r.status_code == 200 and "The connector list is not available right now." in r.text and "wall__grid" not in r.text
    assert set(re.findall(r'data-cta="([^"]+)"', r.text)) == {"book", "pilot"}, "the page still offers both actions"


@live
def test_the_real_service_fills_the_cache_by_itself(clean):
    reset_catalogue()
    html = page("/integrations/").text
    assert 'class="wall__item' in html
    assert php_eval("echo get_transient('weam_catalogue') ? 'cached' : 'empty';") == "cached"
    assert php_eval("echo get_option('weam_catalogue_stale') ? 'kept' : 'missing';") == "kept"


@live_browser
def test_a_linked_live_card_is_keyboard_reachable_with_a_visible_focus_ring(clean):
    set_catalogue(fixture_catalogue())

    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/integrations/?nocache=1", settle_ms=800)
            await p.evaluate("(() => { const d = document.querySelector(\'[data-wall-dir]\'); if (d) d.open = true; })()")
            await p.evaluate("document.querySelector('[data-wall-pills] button[data-k=all]').focus()")
            for _ in range(15):                                              # real keyboard: Tab through the category buttons to the first card link
                await p.press("Tab")
                if await p.evaluate("document.activeElement.classList.contains('wall__link')"):
                    break
            reached = await p.evaluate("document.activeElement.classList.contains('wall__link')")
            outline = await p.evaluate("(() => { const s = getComputedStyle(document.activeElement); return [s.outlineStyle, parseFloat(s.outlineWidth)]; })()")
            tap = [t for t in await p.tap_targets("[data-weam-wall]") if t["sel"].startswith("a.")]
            await p.press("Enter")
            went = await p.wait_for("location.pathname === '/integrations/netsuite/'", 5000)
            return reached, outline, tap, went
    with connector_post():
        reached, outline, tap, went = run(go())
    assert reached and went, "Tab reaches the card link and Enter opens the connector page"
    assert outline[0] != "none" and outline[1] >= 2 and tap and all(t["h"] >= 44 for t in tap)
