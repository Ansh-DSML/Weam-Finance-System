"""
FILE: tests/qa/test_calculator_ui.py
DOES: QA for Phase 5 (Tasks 5.1-5.2): the calculator the CFO's team will try, from the numbers it shows to the way it behaves under a bad network.
HOLDS: Static checks of the template and script (safe DOM writes, labelled sliders, no personal data in the event), gateway caching of GET answers (and not of POST or
      errors), the load shape for 100,000 visitors, and live Chrome journeys: default numbers present before any request, slider and keyboard use, formatted values,
      stale answers never overwrite newer ones, failures recover, the scenario survives a reload and a shared link (and hostile links are ignored), the working shown
      equals the numbers shown, the suggested button follows the result, both buttons carry ?locations=, calc_used fires once with inputs only, nothing is requested until
      the section is near the screen, and contrast / overflow / tap targets at three widths.
"""
import asyncio
import json
import os
import re
import shutil
import subprocess
import time

import httpx
import pytest
from calculator_service.config import Settings
from calculator_service.logic import estimate
from calculator_service.schemas import EstimateIn
from qa_helpers import LEAD_DIRECT, ROOT, load_script, read

probe = load_script("browser_probe")
stack = load_script("local_stack")
ENV = stack.read_env(ROOT / ".env")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
URL = "/api/v1/calculator/estimate"
DEFAULT = {"locations": 120, "avg_unit_revenue": 900000, "royalty_rate_pct": 6, "close_days": 20}
SET = """(vals) => { for (const [k, v] of Object.entries(vals)) { const i = document.querySelector('[data-weam-calc] [name=' + k + ']'); i.value = v; i.dispatchEvent(new Event('input', {bubbles: true})); } }"""
TEXT = "(sel) => document.querySelector('[data-weam-calc] [data-out=' + sel + ']').textContent"


def money(n: int) -> str:
    return f"${n:,}"


def expect(**kw):
    return estimate(EstimateIn(**{**DEFAULT, **kw}), Settings())


# ---------------------------------------------------------------- static

def test_script_writes_with_textcontent_only_and_calls_the_cacheable_get():
    js = read(THEME / "assets/js/calculator.js")
    assert "innerHTML" not in js and "insertAdjacentHTML" not in js and "document.write" not in js, "service text must never be parsed as HTML"
    assert "/calculator/estimate?" in js and "method: 'POST'" not in js
    assert "AbortController" in js and "mine !== seq" in js, "a late answer must not overwrite a newer one"
    assert "aria-valuetext" in js and "IntersectionObserver" in js and "replaceState" in js


LOCAL_HARNESS = """
const w = {}; globalThis.window = w; globalThis.document = {querySelector: () => null};
require(process.argv[1]);
const grid = JSON.parse(require('fs').readFileSync(0, 'utf8'));
console.log(JSON.stringify(grid.map(g => w.weamCalcLocal(g[0], g[1], g[2], g[3]))));
"""


def local_estimates(grid):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node not installed")
    r = subprocess.run([node, "-e", LOCAL_HARNESS, str(THEME / "assets/js/calculator.js")], input=json.dumps(grid), capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-500:]
    return json.loads(r.stdout)


def test_the_in_page_estimate_equals_the_service_for_every_slider_position_that_matters():
    """When the service does not answer, the page works the figure out itself. It must give the service's numbers and words exactly, rounding included
    (the service rounds half up in Decimal; the page uses whole-number arithmetic), so the two can never disagree."""
    locs = [1, 5, 10, 25, 73, 99, 100, 101, 120, 265, 333, 499, 500, 2000]
    sales = [100000, 500000, 900000, 1250000, 1750000, 3000000, 10000000]
    rates = [0.5, 3, 3.5, 4.5, 6, 6.5, 12, 15]
    days = [1, 5, 11, 20, 21, 30, 60]
    grid = [[loc, s, r, d] for loc in locs for s in sales[:: 2 if loc > 500 else 1] for r in rates[::2] for d in days[::3]]
    grid += [[25, 900000, 6, 20], [5, 900000, 6, 10], [15, 900000, 6, 25]] + [[loc, 900000, 6, d] for loc in range(1, 61) for d in (5, 10, 15, 20, 25, 30)]
    got = local_estimates(grid)
    assert len(got) == len(grid) and len(grid) > 500
    for (loc, s, r, d), mine in zip(grid, got, strict=True):
        want = expect(locations=loc, avg_unit_revenue=s, royalty_rate_pct=r, close_days=d)
        for key in ("annual_leakage_usd", "annual_leakage_low_usd", "annual_leakage_high_usd", "hours_reclaimed_per_quarter", "hours_reclaimed_low", "hours_reclaimed_high",
                    "recommended_path", "recommended_path_label", "recommended_cta", "disclaimer"):
            assert mine[key] == want[key], (loc, s, r, d, key, mine[key], want[key])
        assert mine["formula"] == want["formula"], (loc, s, r, d)


def test_the_page_falls_back_to_its_own_estimate_when_the_service_does_not_answer():
    js = read(THEME / "assets/js/calculator.js")
    assert "function localEstimate" in js and "window.weamCalcLocal" in js
    assert re.search(r"\.then\(function \(j\) \{ return \{ j: j, local: false \}; \}, function \(\) \{ return \{ j: localEstimate\(", js), "a network error or a bad status gives the local estimate"
    assert "Worked out on this page because the live service did not answer." in js and "data-source" in js
    assert "unavailable right now" not in js, "the sliders always move the figure now: there is no dead end message"
    assert "mine !== seq" in js, "a local answer is just as subject to 'a newer move wins'"
    assert "innerHTML" not in js


def test_calc_used_event_carries_inputs_only():
    js = read(THEME / "assets/js/calculator.js")
    body = re.search(r"weamTrack\('calc_used', \{(.*?)\}\);", js, re.S).group(1)
    keys = set(re.findall(r"(\w+):", body))
    assert keys == {"locations", "avg_unit_revenue", "royalty_rate_pct", "close_days", "path", "cta"}, "nothing personal, nothing free-text"
    assert "30000" in js, "at most one event per 30 seconds of slider use"


def test_template_sliders_are_labelled_and_described():
    html = read(THEME / "template-parts/section-calculator.php")
    assert 'for="<?php echo esc_attr($id); ?>"' in html and 'id="<?php echo esc_attr($id); ?>"' in html
    assert "aria-describedby" in html and "<details" in html and "How this is calculated" in html
    assert html.count("weam_cta(") == 2, "exactly the two calls to action"
    assert 'data-out="announce"' in html and 'role="status"' in html


def test_calculator_script_is_only_loaded_on_the_home_page():
    enq = read(THEME / "inc/enqueue.php")
    block = enq[enq.index("weam-calculator") - 200: enq.index("weam-calculator") + 200]
    assert "is_front_page" in block or "weam_is_home" in block or "is_home" in block, "calculator.js must not load on inner pages"


# ---------------------------------------------------------------- gateway and service

@live
def test_gateway_caches_get_estimates_but_never_post_or_errors():
    q = {**DEFAULT, "close_days": 17, "locations": 333}                      # a combination nobody else uses in this run
    first = httpx.get(f"{BASE}{URL}", params=q)
    second = httpx.get(f"{BASE}{URL}", params=q)
    assert first.status_code == second.status_code == 200 and first.json() == second.json() == {**expect(**q)}
    assert second.headers.get("x-cache") == "HIT" and "public" in second.headers["cache-control"]
    padded = httpx.get(f"{BASE}{URL}", params={**q, "junk": "1"})
    assert padded.headers.get("x-cache") == "HIT", "unknown query parameters must not create new cache entries"
    post = httpx.post(f"{BASE}{URL}", json=q)
    assert post.status_code == 200 and "x-cache" not in post.headers and "public" not in post.headers.get("cache-control", "")
    bad = httpx.get(f"{BASE}{URL}", params={**q, "locations": 0})
    assert bad.status_code == 422 and "locations" in bad.json()["errors"] and bad.headers.get("x-cache") != "HIT"
    assert httpx.get(f"{BASE}{URL}", params={**q, "locations": 0}).headers.get("x-cache") != "HIT", "an error must never be served from the cache"


@live
def test_the_query_string_cannot_be_used_to_flood_the_page_cache():
    """Every ?x=<random> used to be its own cache entry, so a scanner could force a PHP render per request."""
    httpx.get(f"{BASE}/?warm=1")
    results = {httpx.get(f"{BASE}/?x={n}&utm_source=t{n}").headers.get("x-cache") for n in range(6)}
    assert results == {"HIT"}, results
    assert httpx.get(f"{BASE}/?s=search").headers.get("x-cache") == "BYPASS", "WordPress search pages differ per query and must not be cached"


@live
def test_gateway_answer_equals_the_service_logic_for_a_spread_of_inputs():
    for loc, sales, rate, days in [(10, 500000, 3, 5), (500, 3000000, 12, 30), (101, 900000, 6, 20), (100, 900000, 6, 20), (73, 1250000, 4.5, 11)]:
        q = {"locations": loc, "avg_unit_revenue": sales, "royalty_rate_pct": rate, "close_days": days}
        got = httpx.get(f"{BASE}{URL}", params=q).json()
        assert got == expect(**q), q


@live
def test_a_burst_of_distinct_estimates_is_throttled_per_address_not_for_everyone():
    """The api zone allows 600/min with a burst of 100 per address: a scanner is cut off, a second address is unaffected."""
    host = BASE.replace("localhost", "127.0.0.1")
    flood = httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address="127.0.0.60"), timeout=20)
    codes = [flood.get(URL, params={**DEFAULT, "locations": 10 + (n % 480), "close_days": 5 + n % 25, "royalty_rate_pct": 3 + (n % 19) * 0.5}).status_code for n in range(260)]
    assert 429 in codes and codes.count(200) >= 100, (codes.count(200), codes.count(429))
    calm = httpx.Client(base_url=host, transport=httpx.HTTPTransport(local_address="127.0.0.61"), timeout=20)
    assert calm.get(URL, params=DEFAULT).status_code == 200


@live
def test_the_home_page_html_already_shows_the_default_numbers():
    html = httpx.get(f"{BASE}/").text
    want = expect()
    assert money(want["annual_leakage_usd"]) in html
    assert f"Likely range {money(want['annual_leakage_low_usd'])} to {money(want['annual_leakage_high_usd'])}" in html
    assert f"~{want['hours_reclaimed_per_quarter']} hrs / quarter" in html, "no flash of empty numbers before JavaScript runs"


# ---------------------------------------------------------------- live browser

def run(coro):
    return asyncio.run(coro)


async def open_home(b, width=1280, height=900, url=None, settle=900):
    p = await b.new_page(width, height)
    await p.goto(url or f"{BASE}/?nocache=1", settle_ms=settle)
    return p


async def slide(p, **vals):
    await p.evaluate(f"({SET})({json.dumps(vals)})")


async def settled(p, leak: str, timeout=6000):
    return await p.wait_for(f"document.querySelector('[data-weam-calc] [data-out=leak]').textContent === {json.dumps(leak)}", timeout)


@live_browser
def test_moving_sliders_shows_formatted_values_and_the_services_numbers():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await slide(p, locations=300, avg_unit_revenue=1250000, royalty_rate_pct=4.5, close_days=12)
            w = expect(locations=300, avg_unit_revenue=1250000, royalty_rate_pct=4.5, close_days=12)
            assert await settled(p, money(w["annual_leakage_usd"]))
            labels = {k: await p.evaluate(f"document.querySelector('[data-out-for={k}]').textContent") for k in DEFAULT}
            rng = await p.evaluate(f"({TEXT})('range')")
            hours = await p.evaluate(f"({TEXT})('hours')")
            path = await p.evaluate(f"({TEXT})('path')")
            vt = await p.evaluate("document.querySelector('[data-weam-calc] [name=avg_unit_revenue]').getAttribute('aria-valuetext')")
            return w, labels, rng, hours, path, vt
    w, labels, rng, hours, path, vt = run(go())
    assert labels == {"locations": "300", "avg_unit_revenue": "$1,250,000", "royalty_rate_pct": "4.5%", "close_days": "12"}
    assert rng == f"Likely range {money(w['annual_leakage_low_usd'])} to {money(w['annual_leakage_high_usd'])}"
    assert hours == f"~{w['hours_reclaimed_per_quarter']} hrs / quarter" and path == w["recommended_path_label"]
    assert vt == "$1,250,000 per location per year"


@live_browser
def test_keyboard_only_use_of_the_sliders():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await p.evaluate("document.querySelector('[data-weam-calc] [name=locations]').focus()")
            for _ in range(5):
                await p.press("ArrowRight")
            after_arrows = await p.evaluate("document.querySelector('[data-weam-calc] [name=locations]').value")
            await p.press("End")
            end = await p.evaluate("document.querySelector('[data-weam-calc] [name=locations]').value")
            ok = await settled(p, money(expect(locations=500)["annual_leakage_usd"]))
            await p.press("Home")
            home = await p.evaluate("document.querySelector('[data-weam-calc] [name=locations]').value")
            ok2 = await settled(p, money(expect(locations=10)["annual_leakage_usd"]))
            return after_arrows, end, ok, home, ok2
    after, end, ok, home, ok2 = run(go())
    assert (after, end, home) == ("145", "500", "10") and ok and ok2, "ArrowRight steps by 5, End/Home reach the limits, and the result follows"


@live_browser
def test_a_slow_old_answer_never_overwrites_a_newer_one():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await p.evaluate("""(() => {
                const real = window.fetch.bind(window); window.__n = 0;
                window.fetch = (url, opts) => { const first = window.__n++ === 0; const r = real(url, opts); return first ? new Promise(res => setTimeout(() => res(r), 1500)) : r; };
            })()""")
            await slide(p, locations=40)           # first request: held back for 1.5 s
            await p.wait(400)
            await slide(p, locations=400)          # second request: answered immediately
            fast = money(expect(locations=400)["annual_leakage_usd"])
            assert await settled(p, fast)
            await p.wait(2000)                     # the stale answer for 40 locations arrives now
            return await p.evaluate(f"({TEXT})('leak')"), fast
    final, fast = run(go())
    assert final == fast


@live_browser
def test_a_failing_service_still_moves_the_figure_and_the_next_answer_takes_over():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await p.evaluate("window.__real = window.fetch.bind(window); window.fetch = () => Promise.reject(new Error('offline'));")
            await slide(p, locations=222)
            local_ok = await settled(p, money(expect(locations=222)["annual_leakage_usd"]))
            note_local = await p.evaluate(f"({TEXT})('note')")
            source = await p.evaluate("document.querySelector('[data-weam-calc]').getAttribute('data-source')")
            busy = await p.evaluate("document.querySelector('[data-weam-calc]').hasAttribute('aria-busy')")
            await p.evaluate("window.fetch = window.__real")
            await slide(p, locations=250)
            ok = await settled(p, money(expect(locations=250)["annual_leakage_usd"]))
            note = await p.evaluate(f"({TEXT})('note')")
            return local_ok, note_local, source, busy, ok, note
    local_ok, note_local, source, busy, ok, note = run(go())
    assert local_ok and source == "page" and "Worked out on this page" in note_local, "offline: the figure still follows the slider, and says where it came from"
    assert busy is False and ok and "Worked out on this page" not in note and "Illustrative" in note, "the service's answer replaces the local one"


@live_browser
def test_a_server_error_status_is_handled_like_a_network_failure():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await p.evaluate("window.fetch = () => Promise.resolve(new Response('{}', {status: 503}));")
            await slide(p, locations=77)
            return await settled(p, money(expect(locations=77)["annual_leakage_usd"])), await p.evaluate(f"({TEXT})('note')")
    ok, note = run(go())
    assert ok and "Worked out on this page" in note


@live_browser
def test_the_scenario_survives_a_reload_and_can_be_shared():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await slide(p, locations=275, avg_unit_revenue=1500000, royalty_rate_pct=8, close_days=25)
            w = expect(locations=275, avg_unit_revenue=1500000, royalty_rate_pct=8, close_days=25)
            assert await settled(p, money(w["annual_leakage_usd"]))
            hash_ = await p.evaluate("location.hash")
            await p.goto("about:blank", settle_ms=100)                       # same address + same hash would be a fragment jump, not a load
            await p.goto(f"{BASE}/?nocache=1{hash_}", settle_ms=1200)          # a reload, or a link sent to a colleague
            restored = await p.evaluate("[...document.querySelectorAll('[data-weam-calc] input[type=range]')].map(i => i.value).join(',')")
            ok = await settled(p, money(w["annual_leakage_usd"]))
            return hash_, restored, ok
    hash_, restored, ok = run(go())
    assert hash_ == "#calc=275,1500000,8,25" and restored == "275,1500000,8,25" and ok


@live_browser
@pytest.mark.parametrize("hash_,expected_values", [
    ("#calc=9999,99999999,99,999", "500,3000000,12,30"),          # clamped to the slider limits
    ("#calc=1,2,3,4", "10,500000,3,5"),                            # clamped from below
    ("#calc=12,3,4", "120,900000,6,20"),                           # wrong number of values: ignored
    ("#calc=abc,1,2,3", "120,900000,6,20"),                        # not numbers: ignored
    ("#calc=1,2,3,<script>alert(1)</script>", "120,900000,6,20"),  # hostile: ignored
    ("#calc=1e9,2,3,4", "120,900000,6,20"),                        # exponent notation is not accepted
    ("#calc=120.5,900000,6.3,20", "120,900000,6.5,20"),           # snapped to the slider step
])
def test_hostile_or_odd_links_never_break_the_page(hash_, expected_values):
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b, url=f"{BASE}/?nocache=1{hash_}", settle=1000)
            vals = await p.evaluate("[...document.querySelectorAll('[data-weam-calc] input[type=range]')].map(i => i.value).join(',')")
            leak = await p.evaluate(f"({TEXT})('leak')")
            alerts = await p.evaluate("document.querySelector('[data-weam-calc]').querySelectorAll('script').length")
            return vals, leak, alerts
    vals, leak, scripts = run(go())
    assert vals == expected_values and re.fullmatch(r"\$[\d,]+", leak) and scripts == 0


@live_browser
def test_the_working_shown_equals_the_numbers_shown():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            closed = await p.evaluate("!document.querySelector('[data-weam-calc] details').open")
            await slide(p, locations=80, close_days=30)
            w = expect(locations=80, close_days=30)
            assert await settled(p, money(w["annual_leakage_usd"]))
            await p.click("[data-weam-calc] details summary")
            steps = json.loads(await p.evaluate("JSON.stringify([...document.querySelectorAll('[data-weam-calc] .calc__steps li')].map(li => li.textContent))"))
            opened = await p.evaluate("document.querySelector('[data-weam-calc] details').open")
            return closed, opened, steps, w
    closed, opened, steps, w = run(go())
    assert closed and opened and len(steps) == 6
    joined = " | ".join(steps)
    assert money(w["annual_leakage_usd"]) in joined and money(w["annual_leakage_high_usd"]) in joined and "80 locations" in joined and "30-day close" in joined
    assert f"Hours reclaimed per quarter: {w['hours_reclaimed_per_quarter']} (range {w['hours_reclaimed_low']} to {w['hours_reclaimed_high']})" in joined


@live_browser
def test_the_suggested_button_follows_the_result_and_both_carry_the_locations():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            out = {}
            for name, vals in (("small", dict(locations=10, avg_unit_revenue=500000, royalty_rate_pct=3, close_days=5)), ("large", dict(locations=400, avg_unit_revenue=2000000, royalty_rate_pct=7, close_days=25))):
                await slide(p, **vals)
                await settled(p, money(expect(**vals)["annual_leakage_usd"]))
                out[name] = await p.evaluate("""({rec: [...document.querySelectorAll('[data-weam-calc] a[data-cta].is-recommended')].map(a => a.dataset.cta),
                    hrefs: [...document.querySelectorAll('[data-weam-calc] a[data-cta]')].map(a => a.getAttribute('href')),
                    text: document.querySelector('[data-weam-calc] [data-out=rec]').textContent})""")
            return out
    out = run(go())
    assert out["small"]["rec"] == ["book"] and "Book a call" in out["small"]["text"] and all(h.endswith("?locations=10") for h in out["small"]["hrefs"])
    assert out["large"]["rec"] == ["pilot"] and "Request a pilot" in out["large"]["text"] and all(h.endswith("?locations=400") for h in out["large"]["hrefs"])


@live_browser
def test_calc_used_fires_once_per_burst_with_inputs_only():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await p.evaluate("window.__ev = []; window.weamTrack = (name, props) => window.__ev.push({name, props});")
            for n in (30, 60, 90, 120, 150):
                await slide(p, locations=n)
                await p.wait(120)
            await p.wait(2200)
            first = json.loads(await p.evaluate("JSON.stringify(window.__ev)"))
            await slide(p, locations=200)
            await p.wait(2200)
            second = json.loads(await p.evaluate("JSON.stringify(window.__ev)"))
            return first, second
    first, second = run(go())
    assert [e["name"] for e in first] == ["calc_used"] and first[0]["props"]["locations"] == 150
    assert set(first[0]["props"]) == {"locations", "avg_unit_revenue", "royalty_rate_pct", "close_days", "path", "cta"}
    assert len(second) == 1, "a second burst inside 30 seconds must not send another event"


@live_browser
def test_nothing_is_requested_until_the_section_is_near_the_screen_and_the_default_is_not_refetched_on_load():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b, settle=1500)
            count = "performance.getEntriesByType('resource').filter(e => e.name.includes('/calculator/estimate')).length"
            before = await p.evaluate(count)
            await p.evaluate("document.getElementById('calculator').scrollIntoView()")
            ok = await p.wait_for(f"{count} >= 1", 4000)
            return before, ok, await p.evaluate("document.querySelector('[data-weam-calc]').dataset.ready")
    before, ok, ready = run(go())
    assert before == 0, "100,000 visitors who never scroll that far must cost the calculator nothing"
    assert ok and ready == "true"


@live_browser
def test_the_announcement_for_screen_readers_follows_the_result():
    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            await slide(p, locations=260)
            w = expect(locations=260)
            ok = await p.wait_for("document.querySelector('[data-weam-calc] [data-out=announce]').textContent.length > 20", 5000)
            return ok, await p.evaluate(f"({TEXT})('announce')"), w
    ok, said, w = run(go())
    assert ok and money(w["annual_leakage_usd"]) in said and f"{w['hours_reclaimed_per_quarter']} finance hours" in said and "Suggested next step" in said


@live_browser
@pytest.mark.parametrize("width,height,mobile", [(1280, 900, False), (768, 1024, False), (390, 844, True), (320, 640, True)])
def test_calculator_is_readable_and_usable_at_every_width(width, height, mobile):
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(width, height, mobile=mobile)
            await p.goto(f"{BASE}/?nocache=1#calc=500,3000000,12,30", settle_ms=1500)
            await p.evaluate("document.querySelector('[data-weam-calc] details').open = true")
            await p.wait(300)
            contrast = await p.contrast_failures("[data-weam-calc]")
            targets = await p.tap_targets("[data-weam-calc]")
            overflow = await p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            clipped = await p.evaluate("[...document.querySelectorAll('[data-weam-calc] *:not(.sr-only)')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible').length")
            return contrast, targets, overflow, clipped
    contrast, targets, overflow, clipped = run(go())
    assert contrast == [], contrast
    small = [x for x in targets if x["h"] < (24 if x["sel"].startswith("input") else 44)]       # buttons and the disclosure: 44 px; sliders are 32 px tall, full width (WCAG 2.5.8 asks for 24)
    assert not small and len(targets) >= 7, (small, len(targets))
    assert overflow <= 0 and clipped == 0


@live_browser
def test_the_large_number_does_not_overflow_its_panel_at_the_extreme_scenario():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(320, 640, mobile=True)
            await p.goto(f"{BASE}/?nocache=1#calc=500,3000000,12,30", settle_ms=1500)
            await settled(p, money(expect(locations=500, avg_unit_revenue=3000000, royalty_rate_pct=12, close_days=30)["annual_leakage_usd"]))
            return await p.evaluate("(() => { const o = document.querySelector('[data-weam-calc] .calc__out').getBoundingClientRect(), b = document.querySelector('[data-weam-calc] .calc__big').getBoundingClientRect(); return b.right <= o.right + 1 && b.left >= o.left - 1; })()")
    assert run(go())


def calc_used_total() -> int:
    r = httpx.get(f"{LEAD_DIRECT}/api/v1/leads/admin/event-counts", headers={"X-Internal-Key": ENV["INTERNAL_API_KEY"]}, params={"days": 1})
    assert r.status_code == 200
    return r.json()["events"].get("calc_used", {}).get("count", 0)


@live_browser
def test_using_the_calculator_for_real_lands_one_calc_used_event_in_the_database():
    if not ENV.get("INTERNAL_API_KEY"):
        pytest.skip("no INTERNAL_API_KEY in .env")
    before = calc_used_total()

    async def go():
        async with probe.Browser() as b:
            p = await open_home(b)
            for n in (200, 220, 240):
                await slide(p, locations=n)
                await p.wait(250)
            await p.wait(2200)                                 # the event waits 1.5 s for the visitor to stop moving
            return await p.evaluate("sessionStorage.getItem('weam_sid')")
    run(go())
    end = time.time() + 12
    while time.time() < end and calc_used_total() < before + 1:
        time.sleep(0.5)
    assert calc_used_total() == before + 1, "one visit that moved the sliders three times is one event, not three"
