"""
FILE: tests/qa/test_product_pages.py
DOES: QA for Phase 7 (Tasks 7.1-7.3): six product pages built from content, and a royalty sandbox that works on a public site.
HOLDS: Static checks (defaults complete and consistent with the cards and the service, safe script, limits agree), gateway behaviour (sample cached, sandbox rate-limited per
      address, oversized bodies refused), page checks (six pages, four-block anatomy, built from content only, empty blocks vanish, an unfinished card is still a clean page),
      and live Chrome journeys: the reference example ($6,550, 5.24%, $393.00), editing, bad input, late answers, failures, reset, rates, a CSV file, the matrix filter, the
      sticky bar never covering a field on a phone, and contrast / tap targets / overflow at four widths.
"""
import asyncio
import json
import os
import re
import uuid
from decimal import Decimal

import httpx
import pytest
from qa_helpers import ROOT, load_script, read, wp_cli
from reconciliation_service.config import Settings
from reconciliation_service.engine import match_all
from reconciliation_service.schemas import Rules, UnitPeriod

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
RECON = "/api/v1/reconciliation"
SLUGS = ["royalty-and-fee-engine", "books-ledger-and-payables", "network-radar", "unbilled-work-and-job-margin", "brand-fund-vault", "ai-cfo-assistant"]
DATA = read(THEME / "inc/product-data.php")
SANDBOX_JS = read(THEME / "assets/js/sandbox.js")


def slugify(title: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", title.lower())).strip("-")


def default_cards() -> list[dict]:
    src = read(THEME / "inc/content-data.php")
    block = src[src.index("function weam_default_command_cards"):src.index("function weam_trust_pillars")]
    return [{"title": t, "kpi": k} for t, k in re.findall(r"'title' => '([^']+)', 'mods' => '[^']*', 'kpi' => '([^']+)'", block)]


def default_pages() -> dict[str, str]:
    """slug -> the PHP source of that card's entry in weam_default_product_pages()."""
    body = DATA[DATA.index("function weam_default_product_pages"):DATA.index("/** \"left | right\"")]
    parts = re.split(r"\n        '([a-z0-9-]+)' => \[", body)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


# ---------------------------------------------------------------- static

def test_there_is_a_default_page_for_each_of_the_six_cards_and_no_other():
    cards = default_cards()
    assert [slugify(c["title"]) for c in cards] == SLUGS
    assert list(default_pages()) == SLUGS


@pytest.mark.parametrize("slug", SLUGS)
def test_every_default_page_has_the_anatomy_the_plan_asks_for(slug):
    src = default_pages()[slug]
    assert len(re.findall(r"\['[^\n]*', '[^\n]*'\],", src.split("'matrix'")[0].split("'before_after'")[1])) >= 4, "before and with Weam: four pairs"
    matrix = re.findall(r"\['(.+)', '(small|large|both)'\]", src.split("'matrix'")[1].split("'demo_title'")[0])
    assert len(matrix) >= 5, "feature matrix: at least five capabilities"
    assert {t for _, t in matrix} & {"small", "large"}, "at least one capability is specific to a size, otherwise the filter would do nothing"
    assert ("'sandbox' => 'royalty'" in src) != ("'demo' =>" in src), "block 1 is either the live sandbox or a demo table, never both and never neither"
    if "'demo' =>" in src:
        assert "demo data" in src.lower() or "demo conversation" in src.lower() or "hand-written demo" in src.lower(), "a demo visual must say it is a demo"


def test_demo_figures_agree_with_the_card_numbers():
    cards = {slugify(c["title"]): c["kpi"] for c in default_cards()}
    pages = default_pages()
    jobs = re.findall(r"\['Job \d+', '[^']+', '\d+', '\$([\d,]+)'\]", pages["unbilled-work-and-job-margin"])
    kpi = int(re.search(r"\$([\d,]+)", cards["unbilled-work-and-job-margin"]).group(1).replace(",", ""))
    assert sum(int(j.replace(",", "")) for j in jobs) == kpi == 42800 and "$42,800" in pages["unbilled-work-and-job-margin"]
    assert "140" in cards["network-radar"] and "of 140 demo units" in pages["network-radar"] and "'140'" in pages["network-radar"]
    sample = json.loads(json.dumps(__import__("reconciliation_service.api", fromlist=["SAMPLE"]).SAMPLE))
    u = UnitPeriod.model_validate(sample["units"][0])
    res, _ = match_all([u], Rules(royalty_pct=Decimal(sample["rules"]["royalty_pct"]), tolerance_pct=Decimal(sample["rules"]["tolerance_pct"])))
    assert f"${res[0].variance:,.0f}" in cards["royalty-and-fee-engine"] and res[0].variance_pct == Decimal("5.24") and res[0].royalty_shortfall == Decimal("393.00")


def test_sandbox_script_is_safe_and_only_talks_to_the_reconciliation_service():
    assert "innerHTML" not in SANDBOX_JS and "insertAdjacentHTML" not in SANDBOX_JS and "eval(" not in SANDBOX_JS and "document.write" not in SANDBOX_JS
    paths = set(re.findall(r"(?:base \+ |call\()'(/[a-z/-]+)'", SANDBOX_JS))
    assert paths == {"/reconciliation/sample", "/reconciliation/match", "/reconciliation/match-csv"}, paths
    assert "localStorage" not in SANDBOX_JS and "sessionStorage" not in SANDBOX_JS and "indexedDB" not in SANDBOX_JS, "nothing the visitor enters is kept"
    assert "seq++" in SANDBOX_JS and "mine !== seq" in SANDBOX_JS


def test_sandbox_limits_agree_between_script_service_template_and_gateway():
    s = Settings()
    assert f"MAX_BYTES = {s.max_csv_bytes}" in SANDBOX_JS
    assert "SHOW_ROWS = 50" in SANDBOX_JS
    tpl = read(THEME / "single-weam_module.php")
    assert "Do not upload real data" in tpl and "keeps nothing" in tpl and "Up to 500 rows and 200 KB" in tpl and s.max_units == 500
    gw = read(ROOT / "infra/nginx/weam-server.conf")
    block = gw[gw.index("location /api/v1/reconciliation/ {"):]
    assert "zone=sandbox" in block.split("}")[0] and "client_max_body_size 300k" in block.split("}")[0]
    assert "location = /api/v1/reconciliation/sample" in gw


def test_the_template_uses_the_four_blocks_in_the_planned_order_and_the_sticky_bar():
    tpl = read(THEME / "single-weam_module.php")
    order = [tpl.index(x) for x in ('id="sandbox"', 'id="demo"', 'id="compare"', 'id="matrix"', 'class="pbar"')]
    assert order == sorted(order)
    assert "weam_ctas('product-bar', 'btn--sm')" in tpl and "style=" not in tpl, "no inline styles in the new template"
    assert "template-product" not in read(ROOT / "infra/wordpress/bootstrap.sh")


def test_scripts_load_only_on_product_pages():
    enq = read(THEME / "inc/enqueue.php")
    block = enq[enq.index("is_singular('weam_module')"):].split("weam-tracking")[0]
    assert "product.js" in block and "$pp['sandbox'] === 'royalty'" in block and "weam_product_page(get_queried_object())" in block


def test_editor_fields_are_sanitised_and_guarded():
    cpt = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-cpt.php")
    save = cpt[cpt.index("public static function save_product"):cpt.index("public static function render_integration")]
    for needle in ("wp_verify_nonce", "current_user_can('edit_post'", "DOING_AUTOSAVE", "sanitize_textarea_field", "sanitize_text_field", "!== 'royalty'"):
        assert needle in save, needle


# ---------------------------------------------------------------- live: gateway

@live
def test_the_sample_is_cached_and_the_sandbox_calls_are_not():
    a = httpx.get(f"{BASE}{RECON}/sample")
    b = httpx.get(f"{BASE}{RECON}/sample")
    assert a.status_code == 200 and b.headers["x-cache"] == "HIT" and "public" in b.headers["cache-control"]
    assert a.json()["units"][0]["unit"] == "Unit 042"
    post = httpx.post(f"{BASE}{RECON}/match", json={"rules": {"royalty_pct": "6"}, "units": a.json()["units"]})
    assert post.status_code == 200 and "x-cache" not in post.headers and "public" not in post.headers.get("cache-control", "")


@live
def test_gateway_answers_for_the_reference_example_match_the_published_numbers():
    s = httpx.get(f"{BASE}{RECON}/sample").json()
    j = httpx.post(f"{BASE}{RECON}/match", json=s).json()
    first = j["results"][0]
    assert (first["variance"], first["variance_pct"], first["royalty_shortfall"]) == ("6550.00", "5.24", "393.00")


@live
def test_sandbox_calls_are_limited_per_address_and_an_oversized_body_is_refused():
    host = BASE.replace("localhost", "127.0.0.1")
    body = {"rules": {"royalty_pct": "6"}, "units": [{"unit": "U", "reported": "1", "system": "1", "deposits": "1"}]}
    noisy = httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address="127.0.0.71"), timeout=20)
    codes = [noisy.post(f"{RECON}/match", json=body).status_code for _ in range(130)]
    # 60 requests a minute with a burst of 20: the first ~21 in a rush get through, then the address is told to slow down
    assert 15 <= codes.count(200) <= 40 and codes.count(429) >= 90, (codes.count(200), codes.count(429))
    calm = httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address="127.0.0.72"), timeout=20)
    assert calm.post(f"{RECON}/match", json=body).status_code == 200
    big = calm.post(f"{RECON}/match-csv", content=b"x" * 400_000, headers={"Content-Type": "application/json"})
    assert big.status_code == 413


@live
def test_a_csv_through_the_gateway_is_matched_and_a_bad_one_is_a_plain_sentence():
    host = BASE.replace("localhost", "127.0.0.1")
    c = httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address="127.0.0.73"), timeout=20)
    ok = c.post(f"{RECON}/match-csv", json={"rules": {"royalty_pct": "6"}, "csv_text": "unit,reported,system,deposits\nA,100,100,100\nB,90,100,100\n"})
    assert ok.status_code == 200 and ok.json()["summary"]["variance"] == 1
    bad = c.post(f"{RECON}/match-csv", json={"rules": {"royalty_pct": "6"}, "csv_text": "unit,reported\nA,1\n"})
    assert bad.status_code == 422 and "missing columns" in bad.json()["detail"]


# ---------------------------------------------------------------- live: pages

def page(path: str) -> httpx.Response:
    return httpx.get(f"{BASE}{path}?nocache=1", timeout=30, follow_redirects=False)


def title(html: str) -> str:
    return re.search(r"<title>([^<]*)</title>", html).group(1)


@live
def test_the_six_pages_exist_each_with_its_own_content_and_the_anatomy():
    titles = set()
    for slug in SLUGS:
        r = page(f"/platform/{slug}/")
        assert r.status_code == 200, slug
        html = r.text
        titles.add(title(html))
        assert html.count("<h1") == 1 and 'aria-label="Breadcrumb"' in html
        assert set(re.findall(r'data-cta="([^"]+)"', html)) == {"book", "pilot"}, "exactly the two calls to action"
        assert 'class="pbar"' in html and 'id="compare"' in html and 'id="matrix"' in html
        assert html.count('class="ba__col ba__col--before"') == 1 and html.count("<li>") >= 8
        assert ("data-weam-sandbox" in html) == (slug == "royalty-and-fee-engine")
        assert ('id="demo"' in html) == (slug != "royalty-and-fee-engine")
        assert not re.search(r"(Fatal error|<b>Warning</b>|<b>Notice</b>|Stack trace)", html)
        assert "Example from demo data, not a customer result." in html
    assert len(titles) == 6


@live
def test_cached_product_pages_are_never_mixed_up():
    """Phase 5's page-cache bug served one page to every address. Fetch all six through the cache (no nocache), twice, and check each is still itself."""
    import html as htmllib
    seen = {}
    for round_ in (1, 2):
        for slug in SLUGS:
            r = httpx.get(f"{BASE}/platform/{slug}/", timeout=30)
            assert r.status_code == 200, slug
            h1 = htmllib.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", r.text, re.S).group(1))).strip()
            assert slugify(h1) == slug, f"{slug} answered with the page '{h1}'"
            assert f'data-weam-product="{slug}"' in r.text
            if round_ == 2:
                seen[slug] = r.headers.get("x-cache")
    assert list(seen.values()).count("HIT") >= 5, seen
    assert "data-weam-product" not in httpx.get(f"{BASE}/platform/", timeout=30).text, "/platform/ is the overview, not a product page"


@live
def test_the_platform_page_and_the_home_cards_link_to_all_six_pages():
    for path in ("/platform/", "/"):
        html = page(path).text
        links = set(re.findall(r'class="card__link" href="[^"]*?(/platform/[a-z0-9-]+/)"', html))
        assert links == {f"/platform/{s}/" for s in SLUGS}, (path, links)
    plat = page("/platform/").text
    assert title(plat).startswith("Platform") and set(re.findall(r'data-cta="([^"]+)"', plat)) == {"book", "pilot"}
    for slug in SLUGS:
        assert httpx.get(f"{BASE}/platform/{slug}/?nocache=1").status_code == 200


@live
def test_demo_tables_carry_the_numbers_of_their_card_and_are_labelled():
    html = page("/platform/unbilled-work-and-job-margin/").text
    amounts = [int(x.replace(",", "")) for x in re.findall(r"<td>\$([\d,]+)</td>", html)]
    assert sum(amounts) == 42800 and "Demo data, not customer results." in html
    radar = page("/platform/network-radar/").text
    assert radar.count("<meter") == 6 and 'aria-label="Health score: 94 out of 100"' in radar and "140 demo units" in radar
    ai = page("/platform/ai-cfo-assistant/").text
    assert "not live output" in ai


@live
def test_content_edits_change_the_page_and_emptying_a_field_removes_the_block():
    pid = wp_cli("post", "list", "--post_type=weam_module", "--name=network-radar", "--field=ID").strip()
    keys = ("_weam_matrix", "_weam_before_after", "_weam_demo_title")
    old = {k: wp_cli("post", "meta", "get", pid, k, check=False) for k in keys}
    try:
        wp_cli("post", "meta", "update", pid, "_weam_matrix", "QA only capability | small\nQA second capability | large\nQA shared capability")
        wp_cli("post", "meta", "update", pid, "_weam_before_after", "QA before text | QA after text\nline without a separator")
        wp_cli("post", "meta", "update", pid, "_weam_demo_title", "QA demo title")
        html = page("/platform/network-radar/").text
        assert "QA only capability" in html and "QA shared capability" in html and "Early-warning triggers" not in html
        assert 'data-tier="small"' in html and 'data-tier="large"' in html and html.count('data-tier="both"') == 1, "a missing tier means both"
        assert html.count("QA before text") == 1 and html.count("QA after text") == 1 and "line without a separator" not in html
        assert "QA demo title" in html
        wp_cli("post", "meta", "update", pid, "_weam_matrix", "")
        wp_cli("post", "meta", "update", pid, "_weam_before_after", "")
        emptied = page("/platform/network-radar/").text
        assert 'id="matrix"' not in emptied and 'id="compare"' not in emptied and 'id="demo"' in emptied, "an emptied field removes its block, the rest stays"
        wp_cli("post", "meta", "delete", pid, "_weam_matrix")
        back = page("/platform/network-radar/").text
        assert "Chart-of-accounts mapping" in back, "a field that was never filled in falls back to the default"
    finally:
        for k, v in old.items():
            wp_cli("post", "meta", "update", pid, k, v, check=False)


@live
def test_an_unfinished_card_is_still_a_clean_page_and_a_draft_is_a_404():
    slug = f"qa-card-{uuid.uuid4().hex[:6]}"
    pid = wp_cli("post", "create", "--post_type=weam_module", "--post_status=publish", "--post_title=QA unfinished card", f"--post_name={slug}", "--porcelain").strip()
    try:
        r = page(f"/platform/{slug}/")
        html = r.text
        assert r.status_code == 200 and "QA unfinished card" in html and html.count("<h1") == 1
        assert not any(x in html for x in ('id="sandbox"', 'id="demo"', 'id="compare"', 'id="matrix"')), "no empty blocks"
        assert 'class="pbar"' in html and not re.search(r"(Fatal error|<b>Warning</b>|<b>Notice</b>)", html)
        wp_cli("post", "update", pid, "--post_status=draft")
        assert page(f"/platform/{slug}/").status_code == 404
    finally:
        wp_cli("post", "delete", pid, "--force", check=False)


@live
def test_product_pages_carry_a_breadcrumb_trail_for_search_engines():
    html = page("/platform/brand-fund-vault/").text
    docs = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    crumbs = next(d for d in docs if d["@type"] == "BreadcrumbList")["itemListElement"]
    assert [c["name"] for c in crumbs] == ["Home", "Platform", "Brand fund vault"] and "item" not in crumbs[2] and crumbs[1]["item"].endswith("/platform/")


# ---------------------------------------------------------------- live browser

def run(coro):
    return asyncio.run(coro)


SB = "/platform/royalty-and-fee-engine/?nocache=1"


async def open_sandbox(b, width=1280, height=900, mobile=False):
    p = await b.new_page(width, height, mobile=mobile)
    await p.goto(f"{BASE}{SB}", settle_ms=800)
    assert await p.wait_for("document.querySelectorAll('[data-sb-table] tbody tr [data-cell=shortfall]').length === 3 && document.querySelector('[data-sb-table] [data-cell=shortfall]').textContent !== '...'", 8000)
    return p


async def rows(p):
    return json.loads(await p.evaluate("""JSON.stringify([...document.querySelectorAll('[data-sb-table] tbody tr')].map(tr => ({
        unit: tr.querySelector('th').textContent,
        reported: (tr.querySelector('input') || {}).value,
        variance: (tr.querySelector('[data-cell=variance]') || tr.children[2] || {}).textContent,
        status: (tr.querySelector('.chip') || {}).textContent,
        shortfall: (tr.querySelector('[data-cell=shortfall]') || tr.children[4] || {}).textContent})))"""))


async def type_into(p, selector, value):
    await p.evaluate(f"(() => {{ const i = document.querySelector({json.dumps(selector)}); i.focus(); i.value = {json.dumps(str(value))}; i.dispatchEvent(new Event('input', {{bubbles: true}})); }})()")


async def summary(p):
    return await p.evaluate("document.querySelector('[data-sb-summary]').textContent")


@live_browser
def test_the_reference_example_shows_6550_5_24_percent_and_393_dollars():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            return await rows(p), await summary(p)
    r, s = run(go())
    assert r[0] == {"unit": "Unit 042", "reported": "118400", "variance": "$6,550.00 (5.24%)", "status": "Variance", "shortfall": "$393.00"}
    assert r[1]["status"] == "Matched" and r[1]["shortfall"] == "$0.00"
    assert r[2]["status"] == "Needs review" and r[2]["shortfall"] == "$6.00"
    assert s == "3 units: 1 matched, 1 with a variance, 1 needing review. Total royalty shortfall $399.00."


@live_browser
def test_editing_the_reported_figure_and_the_rates_recalculates():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            await type_into(p, "[data-unit-index='0']", 124950)
            await p.wait_for("document.querySelector('[data-sb-summary]').textContent.includes('$6.00.')", 5000)
            matched = await rows(p)
            await type_into(p, "[data-unit-index='0']", 130000)
            await p.wait_for("document.querySelector('[data-sb-table] [data-cell=variance]').textContent.startsWith('-')", 5000)
            over = await rows(p)
            await type_into(p, "[data-unit-index='0']", 118400)
            await type_into(p, "[name=royalty_pct]", 7)
            await p.wait_for("document.querySelector('[data-sb-table] [data-cell=shortfall]').textContent === '$458.50'", 5000)
            await type_into(p, "[name=tolerance_pct]", 10)
            await p.wait_for("document.querySelector('[data-sb-table] [data-cell=status] .chip').textContent === 'Matched'", 5000)
            loose = await rows(p)
            await p.click("[data-sb-reset]")
            await p.wait_for("document.querySelector('[name=royalty_pct]').value === '6' && document.querySelector('[data-sb-table] [data-cell=shortfall]').textContent === '$393.00'", 5000)
            reset = await rows(p)
            return matched, over, loose, reset, await p.evaluate("document.querySelector('[name=tolerance_pct]').value")
    matched, over, loose, reset, tol = run(go())
    assert matched[0]["status"] == "Matched" and matched[0]["shortfall"] == "$0.00"
    assert over[0]["variance"] == "-$5,050.00 (-4.04%)" and over[0]["shortfall"] == "-$303.00"
    assert loose[0]["status"] == "Matched", "a wide tolerance accepts a 5.24% gap"
    assert reset[0]["reported"] == "118400" and reset[0]["shortfall"] == "$393.00" and tol == "1.0"


@live_browser
@pytest.mark.parametrize("value,sentence", [("", "Enter a reported amount"), ("-5", "Enter a reported amount"), ("1e30", "Enter a reported amount"), ("abc", "Enter a reported amount")])
def test_bad_input_is_explained_and_never_sent(value, sentence):
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            before = await p.evaluate("performance.getEntriesByType('resource').filter(e => e.name.includes('/reconciliation/match')).length")
            await type_into(p, "[data-unit-index='0']", value)
            await p.wait(900)
            after = await p.evaluate("performance.getEntriesByType('resource').filter(e => e.name.includes('/reconciliation/match')).length")
            return before, after, await summary(p), await p.evaluate("document.querySelector(\"[data-unit-index='0']\").getAttribute('aria-invalid')"), await p.evaluate("document.querySelector('[data-sb-summary]').classList.contains('is-error')")
    before, after, said, invalid, is_error = run(go())
    assert after == before, "nothing is sent for an invalid figure"
    assert said.startswith(sentence) and "Unit 042" in said and invalid == "true" and is_error


@live_browser
def test_rates_outside_their_range_are_explained_and_not_sent():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            await type_into(p, "[name=royalty_pct]", 150)
            await p.wait(800)
            a = await summary(p)
            await type_into(p, "[name=royalty_pct]", 6)
            await type_into(p, "[name=tolerance_pct]", 50)
            await p.wait(800)
            return a, await summary(p)
    a, b2 = run(go())
    assert a == "Enter a royalty rate from 0 to 100." and b2 == "Enter a tolerance from 0 to 20."


@live_browser
def test_a_slow_old_answer_never_overwrites_what_was_typed_later():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            await p.evaluate("""(() => { const real = window.fetch.bind(window); window.__n = 0;
                window.fetch = (u, o) => { const slow = String(u).includes('/match') && window.__n++ === 0; const r = real(u, o); return slow ? new Promise(res => setTimeout(() => res(r), 1500)) : r; }; })()""")
            await type_into(p, "[data-unit-index='0']", 100000)         # this request is held back
            await p.wait(700)
            await type_into(p, "[data-unit-index='0']", 124950)         # the newer figure is answered at once
            ok = await p.wait_for("document.querySelector('[data-sb-table] [data-cell=status] .chip').textContent === 'Matched'", 5000)
            await p.wait(2200)                                          # the stale answer for 100000 arrives now
            return ok, await rows(p)
    ok, r = run(go())
    assert ok and r[0]["reported"] == "124950" and r[0]["status"] == "Matched" and r[0]["shortfall"] == "$0.00"


@live_browser
@pytest.mark.parametrize("reply,expect", [("Promise.reject(new Error('offline'))", "unavailable"),
                                          ("Promise.resolve(new Response(JSON.stringify({detail: 'x'}), {status: 429}))", "lot of changes"),
                                          ("Promise.resolve(new Response('{}', {status: 503}))", "unavailable")])
def test_failures_are_explained_and_the_next_edit_recovers(reply, expect):
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            await p.evaluate(f"window.__real = window.fetch.bind(window); window.fetch = () => {reply};")
            await type_into(p, "[data-unit-index='0']", 119000)
            await p.wait_for("document.querySelector('[data-sb-summary]').classList.contains('is-error')", 4000)
            msg = await summary(p)
            await p.evaluate("window.fetch = window.__real")
            await type_into(p, "[data-unit-index='0']", 124950)
            ok = await p.wait_for("!document.querySelector('[data-sb-summary]').classList.contains('is-error') && document.querySelector('[data-sb-table] [data-cell=status] .chip').textContent === 'Matched'", 5000)
            return msg, ok
    msg, ok = run(go())
    assert expect in msg and ok


@live_browser
def test_sandbox_run_is_reported_once_per_burst_with_counts_only():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            await p.evaluate("window.__ev = []; window.weamTrack = (n, props) => window.__ev.push({n, props});")
            for v in (100000, 110000, 120000):
                await type_into(p, "[data-unit-index='0']", v)
                await p.wait(500)
            await p.wait(2600)
            return json.loads(await p.evaluate("JSON.stringify(window.__ev)"))
    ev = run(go())
    assert [e["n"] for e in ev] == ["sandbox_run"] and set(ev[0]["props"]) == {"units", "variance", "needs_review", "source"} and ev[0]["props"]["units"] == 3


CSV_JS = """(text, name) => { const dt = new DataTransfer(); dt.items.add(new File([text], name || 'units.csv', {type: 'text/csv'}));
    const i = document.querySelector('[data-sb-file]'); i.files = dt.files; i.dispatchEvent(new Event('change', {bubbles: true})); }"""


@live_browser
def test_a_csv_file_is_matched_with_a_warning_nothing_is_kept_and_limits_are_explained():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b)
            warn = await p.evaluate("document.querySelector('.sandbox__csv .sandbox__warn').textContent")
            csv = 'unit,period,reported,system,deposits\nUnit A,2026-10,1000,1000,1000\nUnit B,2026-10,900,1000,1000\nUnit C,2026-10,"$1,500.00",1500,1500\n'
            await p.evaluate(f"({CSV_JS})({json.dumps(csv)})")
            ok = await p.wait_for("document.querySelector('[data-sb-summary]').textContent.startsWith('Your file.')", 6000)
            file_rows = await rows(p)
            head = await p.evaluate("[...document.querySelectorAll('[data-sb-table] thead th')].map(t => t.textContent)")
            storage = await p.evaluate("localStorage.length + sessionStorage.length")
            big = "unit,reported,system,deposits\n" + "A,1,1,1\n" * 40000
            await p.evaluate(f"({CSV_JS})({json.dumps(big)})")
            await p.wait(600)
            too_big = await summary(p)
            await p.evaluate(f"({CSV_JS})({json.dumps('just some words')})")
            await p.wait_for("!document.querySelector('[data-sb-summary]').textContent.includes('larger than') && document.querySelector('[data-sb-summary]').classList.contains('is-error')", 6000)
            junk = await summary(p)
            return warn, ok, file_rows, head, storage, too_big, junk, await p.evaluate("sessionStorage.getItem('weam_sid') !== null")
    warn, ok, file_rows, head, storage, too_big, junk, has_sid = run(go())
    assert "Do not upload real data" in warn and "keeps nothing" in warn
    assert ok and head == ["Unit", "Evidence used", "Variance", "Status", "Royalty shortfall"]
    assert [r["status"] for r in file_rows] == ["Matched", "Variance", "Matched"] and file_rows[1]["shortfall"] == "$6.00"
    assert storage <= 1, "only the anonymous visit id may be in storage, never anything from the file"
    assert "larger than this demo takes" in too_big
    assert "missing columns" in junk or "could not read" in junk


@live_browser
def test_the_matrix_filter_hides_rows_announces_and_starts_from_the_url():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/platform/royalty-and-fee-engine/?nocache=1", settle_ms=700)
            total = await p.evaluate("document.querySelectorAll('[data-weam-matrix] tbody tr').length")
            visible = lambda: p.evaluate("[...document.querySelectorAll('[data-weam-matrix] tbody tr')].filter(r => !r.hidden).map(r => r.dataset.tier)")  # noqa: E731
            switch_shown = await p.evaluate("!document.querySelector('[data-matrix-switch]').hidden")
            await p.click("[data-matrix-switch] [data-tier=small]")
            small = await visible()
            said = await p.evaluate("document.querySelector('[data-matrix-status]').textContent")
            pressed = await p.evaluate("[...document.querySelectorAll('[data-matrix-switch] button')].filter(x => x.getAttribute('aria-pressed') === 'true').map(x => x.dataset.tier)")
            await p.click("[data-matrix-switch] [data-tier=large]")
            large = await visible()
            await p.click("[data-matrix-switch] [data-tier=all]")
            everything = await visible()
            return total, switch_shown, small, said, pressed, large, everything
    total, shown, small, said, pressed, large, everything = run(go())
    assert shown and total == 7 and len(everything) == 7
    assert "large" not in small and "small" in small and said == f"Showing {len(small)} capabilities for brands with 100 locations or fewer" and pressed == ["small"]
    assert "small" not in large and "large" in large and len(large) < 7

    async def start_from_url():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900)
            await p.goto(f"{BASE}/platform/royalty-and-fee-engine/?nocache=1&size=large", settle_ms=700)
            return await p.evaluate("[...document.querySelectorAll('[data-weam-matrix] tbody tr')].filter(r => !r.hidden).map(r => r.dataset.tier)")
    started = run(start_from_url())
    assert "small" not in started and "large" in started


@live
def test_pages_carry_no_wordpress_emoji_script_so_the_csp_can_stay_strict():
    for path in ("/", "/platform/royalty-and-fee-engine/"):
        html = page(path).text
        assert "wp-emoji" not in html and "_wpemojiSettings" not in html and "wpEmojiSettingsSupports" not in html, path


@live
def test_without_javascript_the_switch_is_hidden_and_every_row_is_shown():
    html = page("/platform/royalty-and-fee-engine/").text
    assert "data-matrix-switch hidden" in html and "hidden" not in re.findall(r"<tr data-tier=[^>]*>", html)[0]


@live_browser
def test_the_sticky_bar_never_covers_a_field_on_a_phone():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b, 390, 844, mobile=True)
            bar = await p.evaluate("(() => { const r = document.querySelector('.pbar').getBoundingClientRect(); return {top: r.top, h: r.height, vh: innerHeight, pos: getComputedStyle(document.querySelector('.pbar')).position}; })()")
            bad = []
            for sel in ["[name=royalty_pct]", "[name=tolerance_pct]", "[data-unit-index='0']", "[data-unit-index='1']", "[data-unit-index='2']", "[data-sb-reset]", ".sandbox__csv summary"]:
                await p.evaluate(f"document.querySelector({json.dumps(sel)}).focus()")
                await p.wait(150)
                r = await p.evaluate(f"""(() => {{ const e = document.querySelector({json.dumps(sel)}).getBoundingClientRect(), bar = document.querySelector('.pbar').getBoundingClientRect();
                    return {{sel: {json.dumps(sel)}, overlap: Math.min(e.bottom, bar.bottom) - Math.max(e.top, bar.top) > 0 && bar.top < innerHeight}}; }})()""")
                if r["overlap"]:
                    bad.append(r["sel"])
            return bar, bad
    bar, bad = run(go())
    assert bar["pos"] == "sticky" and bar["h"] < bar["vh"] * 0.2, bar
    assert not bad, f"the sticky bar covers: {bad}"


@live_browser
@pytest.mark.parametrize("path", ["/platform/royalty-and-fee-engine/", "/platform/network-radar/", "/platform/"])
@pytest.mark.parametrize("width,height,mobile", [(1280, 900, False), (768, 1024, False), (390, 844, True), (320, 640, True)])
def test_pages_are_readable_and_usable_at_every_width(path, width, height, mobile):
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(width, height, mobile=mobile)
            await p.goto(f"{BASE}{path}?nocache=1", settle_ms=1500)
            fails = [f for f in await p.contrast_failures("main", ".pbar") if not f.get("unknown")]
            bar_fails = [f for f in await p.contrast_failures(".pbar") if not f.get("unknown")]
            small = [t for t in await p.tap_targets("main") if t["h"] < 44]
            overflow = await p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            return fails, bar_fails, small, overflow
    fails, bar_fails, small, overflow = run(go())
    assert not fails and not bar_fails, (fails, bar_fails)
    assert not small, small
    assert overflow <= 0


@live_browser
def test_keyboard_only_user_can_edit_reset_and_use_the_filter():
    async def go():
        async with probe.Browser() as b:
            p = await open_sandbox(b, 1280, 900)
            await p.evaluate("document.querySelector('[name=royalty_pct]').focus()")
            stops = []
            for _ in range(8):
                await p.press("Tab")
                stops.append(await p.evaluate("(document.activeElement.getAttribute('name') || document.activeElement.getAttribute('data-sb-reset') !== null && 'reset' || document.activeElement.getAttribute('data-unit-index') && 'unit' + document.activeElement.getAttribute('data-unit-index') || document.activeElement.tagName.toLowerCase())"))
            return stops
    stops = run(go())
    # royalty -> tolerance -> reset -> the table's scroll region (a deliberate stop, so a keyboard user can scroll a wide table) -> the three reported figures
    assert stops[:3] == ["tolerance_pct", "reset", "div"] and stops[3:6] == ["unit0", "unit1", "unit2"], stops


@live_browser
def test_on_a_phone_the_size_switch_stays_hidden_until_the_script_shows_it():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(390, 844, mobile=True)
            await p.goto("about:blank")
            await p.goto(f"{BASE}/platform/royalty-and-fee-engine/?nocache=1", settle_ms=800)
            shown = await p.evaluate("getComputedStyle(document.querySelector('[data-matrix-switch]')).display")
            await p.evaluate("document.querySelector('[data-matrix-switch]').hidden = true")
            hidden = await p.evaluate("getComputedStyle(document.querySelector('[data-matrix-switch]')).display")
            return shown, hidden
    shown, hidden = run(go())
    assert shown == "flex" and hidden == "none", "the narrow-screen layout must not override the hidden attribute"
