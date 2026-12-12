"""
FILE: tests/qa/test_hero.py
DOES: Tests the Hero v2 section (Tasks 2.1-2.4): scene data, the five-stage sequence and its timings, no replay, reduced motion, screen-reader and
      keyboard behaviour, phone and tablet layout, and the funnel events that reach the database.
HOLDS: Static checks on hero data, markup and scripts; Node checks of tracking.js; live Chrome runs of the whole sequence at 1440 / 390 / 320 px
      (overflow, call-to-action position, announcements, focus hand-over); an end-to-end funnel run hero -> connect -> CTA -> form -> lead
      checked through the lead service's funnel report. Live tests need GATEWAY_URL and Chrome.
"""
import asyncio
import json
import os
import re
import shutil
import subprocess
import time
import uuid

import httpx
import pytest
from qa_helpers import LEAD_DIRECT, ROOT, load_script, read

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
NODE = shutil.which("node")
live = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
HERO_URL = "/?nocache=1"


def hero_tiles():
    php = read(THEME / "inc/hero-data.php")
    body = php[php.index("function weam_hero_tools"):php.index("function weam_hero_bills")]
    rows = re.findall(r"\['slug'=>'([a-z0-9-]+)','name'=>'([^']+)','x'=>(-?[\d.]+),'y'=>(-?[\d.]+),'s'=>(\d+),'r'=>(-?\d+),'mx'=>(-?\d+),'my'=>(-?\d+),'d'=>([\d.]+)", body)
    return [dict(slug=r[0], name=r[1], x=float(r[2]), y=float(r[3]), s=int(r[4]), r=int(r[5]), mx=int(r[6]), my=int(r[7]), d=float(r[8])) for r in rows]


# ---- 2.1 scene data ------------------------------------------------------------------------------------------
def test_scene_has_24_distinct_tiles_with_unique_names():
    tiles = hero_tiles()
    assert len(tiles) == 24 and len({t["slug"] for t in tiles}) == 24 and len({t["name"] for t in tiles}) == 24


def test_tiles_stay_inside_the_1440_scene_and_clear_of_the_monitor_at_rest():
    monitor = (400, 10, 1040, 400)                                  # left, top, right, bottom of .monitor in scene pixels
    for t in hero_tiles():
        x, y, s = t["x"], t["y"], t["s"]
        assert -10 <= x and x + s <= 1450 and -10 <= y and y + s <= 570, f"{t['slug']} outside the scene"
        overlaps = x < monitor[2] and x + s > monitor[0] and y < monitor[3] and y + s > monitor[1]
        assert not overlaps, f"{t['slug']} covers the monitor before the merge"


def test_tiles_scatter_without_hiding_each_other():      # the board is deliberately chaotic: slight overlaps are design, burying a tile is not
    tiles = hero_tiles()
    for i, a in enumerate(tiles):
        for b in tiles[i + 1:]:
            w = min(a["x"] + a["s"], b["x"] + b["s"]) - max(a["x"], b["x"])
            h = min(a["y"] + a["s"], b["y"] + b["s"]) - max(a["y"], b["y"])
            if w > 0 and h > 0:
                assert w * h < 0.30 * min(a["s"], b["s"]) ** 2, f"{a['slug']} and {b['slug']} overlap by {w:.0f}x{h:.0f}px"


def test_every_tile_merges_into_the_monitor_area():
    for t in hero_tiles():
        cx, cy = t["x"] + t["s"] / 2 + t["mx"], t["y"] + t["s"] / 2 + t["my"]
        assert 380 <= cx <= 1060 and -200 <= cy <= 420, f"{t['slug']} merges to ({cx:.0f},{cy:.0f}), nowhere near the screen"


def test_delays_are_staggered_inside_the_entrance_window():
    ds = [t["d"] for t in hero_tiles()]
    assert min(ds) == 0 and max(ds) <= 1.0 and ds == sorted(ds), "tiles enter in sequence over less than a second"


# ---- 2.2 markup and scripts (static) -------------------------------------------------------------------------
def test_markup_hides_the_illustration_and_announces_politely():
    php = read(THEME / "template-parts/hero-connect.php")
    assert re.search(r'class="hero__stage"[^>]*aria-hidden="true"', php)
    assert re.search(r'class="sr-only" role="status" aria-live="polite" data-hero-announce', php)
    assert re.search(r'class="hero__count" aria-hidden="true"', php), "the ticking counter must not be a live region"
    assert php.count("aria-live") == 1
    assert '<button type="button" class="btn btn--book" data-hero-go>' in php, "the connect control must be a real button"


def test_script_has_no_replay_path():
    js = read(THEME / "assets/js/hero.js")
    assert "if (started) return;" in js and "goBtn.disabled = true" in js
    assert js.count("addEventListener('click'") == 1, "one click handler, nothing else can start the sequence"
    assert len(re.findall(r"started\s*=\s*false", js)) == 1, "`started` is set to false once, at declaration, and never reset"
    assert len(re.findall(r"started\s*=\s*true", js)) == 1


def test_stage_timings_match_the_spec():
    js = read(THEME / "assets/js/hero.js")
    assert [int(x) for x in re.findall(r"at\((\d+),", js)] == [900, 1800, 2700]
    spec = read(ROOT / "docs/HERO_V2_SPEC.md")
    assert all(s in spec for s in ("900 ms", "1800 ms", "2700 ms"))


def test_reduced_motion_rules_exist_and_global_guard_covers_everything():
    hero_css, base_css = read(THEME / "assets/css/hero.css"), read(THEME / "assets/css/base.css")
    assert re.search(r"prefers-reduced-motion:reduce\)\{[^}]*\.b \.tile\{animation:none\}[^}]*\.fall\{display:none\}", hero_css)
    assert "animation-duration:.01ms!important" in base_css


def test_subtitle_never_drops_below_large_text_size():
    css = read(THEME / "assets/css/hero.css")
    m = re.search(r"\.hero__sub\{[^}]*font-size:clamp\((\d+)px", css)
    assert m and int(m.group(1)) >= 19 and "font-weight:700" in re.search(r"\.hero__sub\{[^}]*\}", css).group(0)


# ---- 2.4 tracking.js under Node ------------------------------------------------------------------------------
def node_harness(storage_blocked: bool = False, beacon: bool = True, consent: str = "granted") -> str:
    """A bare-bones browser stand-in for running tracking.js under Node (no jsdom needed). `consent` is what the visitor chose (consent.js is stubbed)."""
    storage = ("{getItem: () => { throw new Error('blocked'); }, setItem: () => { throw new Error('blocked'); }}" if storage_blocked else
               "{getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = v; }}")
    nav = ("{sendBeacon: (url, blob) => { sent.push(blob.text().then(t => ({url, body: JSON.parse(t)}))); return true; }}" if beacon else "{}")
    return f"""
const sent = [], listeners = {{}}, store = {{}};
const def = (k, v) => Object.defineProperty(globalThis, k, {{value: v, writable: true, configurable: true}});
def('window', globalThis); def('location', {{pathname: '/demo'}}); def('sessionStorage', {storage}); def('navigator', {nav});
def('fetch', (u, o) => {{ sent.push(Promise.resolve({{url: u, body: JSON.parse(o.body)}})); return Promise.resolve(); }});
def('document', {{addEventListener: (n, f) => {{ listeners[n] = f; }}, querySelector: () => null}});
def('WEAM', {{apiBase: '/api/v1'}}); def('weamConsent', {{state: () => '{consent}', onChange: () => {{}}}});
require(process.argv[1]);
(async () => {{
  listeners['weam:connect-click']();
  listeners['weam:hero-complete']();
  listeners['click']({{target: {{closest: s => ({{getAttribute: a => ({{'data-cta': 'book', 'data-where': 'hero'}}[a])}})}}}});
  window.weamTrack('lead_submitted', {{kind: 'pilot'}});
  const out = await Promise.all(sent);
  console.log(JSON.stringify({{sid: (out[0] || {{body: {{}}}}).body.sid || null, stored: store.weam_sid || null, out}}));
}})();
"""


def run_node(harness: str) -> dict:
    r = subprocess.run([NODE, "-e", harness, str(THEME / "assets/js/tracking.js")], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_tracking_script_sends_the_funnel_events_with_one_valid_session_id():
    d = run_node(node_harness())
    assert re.fullmatch(r"[0-9a-f]{24}", d["sid"]) and d["stored"] == d["sid"]
    assert [o["body"]["name"] for o in d["out"]] == ["connect_click", "hero_complete", "cta_click", "lead_submitted"]
    assert {o["body"]["sid"] for o in d["out"]} == {d["sid"]}
    assert all(o["url"] == "/api/v1/leads/events" and o["body"]["path"] == "/demo" for o in d["out"])
    assert d["out"][2]["body"]["props"] == {"cta": "book", "where": "hero"}


@pytest.mark.skipif(not NODE, reason="node not installed")
@pytest.mark.parametrize("blocked,beacon", [(True, True), (False, False), (True, False)])
def test_tracking_script_survives_blocked_storage_and_a_missing_beacon_api(blocked, beacon):
    d = run_node(node_harness(storage_blocked=blocked, beacon=beacon))
    assert re.fullmatch(r"[0-9a-f]{24}", d["sid"]) and len(d["out"]) == 4, "still sends everything, falling back to fetch"
    assert (d["stored"] is None) == blocked


@pytest.mark.skipif(not NODE, reason="node not installed")
@pytest.mark.parametrize("choice", ["unset", "denied"])
def test_tracking_script_does_nothing_until_the_visitor_has_accepted(choice):
    d = run_node(node_harness(consent=choice))
    assert d["out"] == [] and d["sid"] is None and d["stored"] is None


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_session_id_matches_what_the_service_accepts():
    from lead_service.schemas import EventIn
    d = run_node(node_harness())
    for o in d["out"]:
        EventIn(**{k: v for k, v in o["body"].items()})


# ---- live: the sequence --------------------------------------------------------------------------------------
async def run_sequence(width, height, mobile, reduced=False, keyboard=False):
    async with probe.Browser() as b:
        page = await b.new_page(width, height, mobile)
        if reduced:
            await page.reduced_motion(True)
        p = await page.goto(f"{BASE}{HERO_URL}", settle_ms=1200)
        await page.evaluate("""window.__log = []; window.__ann = []; const h = document.querySelector('[data-weam-hero]');
            new MutationObserver(() => window.__log.push([Math.round(performance.now() - window.__t0), h.className])).observe(h, {attributes: true, attributeFilter: ['class']});
            new MutationObserver(() => window.__ann.push(document.querySelector('[data-hero-announce]').textContent)).observe(document.querySelector('[data-hero-announce]'), {childList: true, characterData: true, subtree: true});""")
        before = json.loads(await page.evaluate("""JSON.stringify({cls: document.querySelector('[data-weam-hero]').className, label: document.querySelector('[data-hero-label]').textContent,
            count: document.querySelector('[data-hero-count]').textContent, disabled: document.querySelector('[data-hero-go]').disabled,
            ctasHidden: document.querySelector('[data-hero-ctas]').hidden, announce: document.querySelector('[data-hero-announce]').textContent})"""))
        await page.evaluate("window.__t0 = performance.now()")
        if keyboard:
            for _ in range(12):
                await page.press("Tab")
                if await page.evaluate("document.activeElement && document.activeElement.hasAttribute('data-hero-go')"):
                    break
            assert await page.evaluate("document.activeElement.hasAttribute('data-hero-go')"), "connect button not reachable by keyboard"
            await page.press("Enter")
        else:
            await page.click("[data-hero-go]")
        await page.wait(300)
        await page.evaluate("document.querySelector('[data-hero-go]').click(); document.querySelector('[data-hero-go]').click()")      # attempted replays
        await page.wait(3400)
        after = json.loads(await page.evaluate("""JSON.stringify({label: document.querySelector('[data-hero-label]').textContent, count: document.querySelector('[data-hero-count]').textContent,
            connectHidden: document.querySelector('[data-hero-connect]').hidden, ctasHidden: document.querySelector('[data-hero-ctas]').hidden,
            ctas: [...document.querySelectorAll('[data-hero-ctas] a')].map(a => ({cta: a.dataset.cta, text: a.textContent.trim(), bottom: Math.round(a.getBoundingClientRect().bottom), h: Math.round(a.getBoundingClientRect().height)})),
            focus: document.activeElement.dataset.cta || document.activeElement.tagName, log: window.__log, ann: window.__ann,
            billsVisible: [...document.querySelectorAll('.hero__rain .bill')].filter(e => getComputedStyle(e).display !== 'none').length,
            tileAnims: [...document.querySelectorAll('.tile')].slice(0, 3).map(e => getComputedStyle(e).animationName + ' ' + getComputedStyle(e).animationDuration),
            pillsDisplay: getComputedStyle(document.querySelector('.pills')).display, vh: innerHeight})"""))
        return p, before, after


@live
def test_five_stages_fire_at_the_documented_times_and_the_end_state_is_reached():
    p, before, after = asyncio.run(run_sequence(1440, 900, False))
    assert before["cls"].split() == ["hero", "a"] and before["label"] == "Connect your tools" and before["count"] == "0" and not before["disabled"]
    assert before["ctasHidden"] is True and before["announce"] == ""
    stages = {tuple(c.split()[1:]): ms for ms, c in after["log"]}
    expect = {("a", "b"): 0, ("a", "b", "c"): 900, ("a", "b", "c", "d"): 1800, ("a", "b", "c", "d", "e"): 2700}
    assert set(stages) == set(expect), after["log"]
    for k, want in expect.items():
        assert abs(stages[k] - want) <= 250, f"stage {k} at {stages[k]} ms, spec says {want}"
    assert after["label"] == "Connected" and after["count"] == "24" and after["connectHidden"] and not after["ctasHidden"]
    assert [c["cta"] for c in after["ctas"]] == ["book", "pilot"] and [c["text"] for c in after["ctas"]] == ["Book a call", "Request a pilot"]
    assert p.cls < 0.1, f"layout shift {p.cls}"


@live
def test_no_replay_path_exists_and_a_reload_starts_over():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=800)
            await page.click("[data-hero-go]")
            await page.wait(3200)
            end = json.loads(await page.evaluate("""JSON.stringify({replayControls: document.querySelectorAll('[data-hero-go]:not([disabled])').length,
                goVisible: !!document.querySelector('[data-hero-go]').offsetParent, cls: document.querySelector('[data-weam-hero]').className})"""))
            await page.evaluate("document.querySelector('[data-hero-go]').click()")          # even a forced click does nothing
            await page.wait(300)
            same = await page.evaluate("document.querySelector('[data-weam-hero]').className")
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=800)
            fresh = json.loads(await page.evaluate("""JSON.stringify({cls: document.querySelector('[data-weam-hero]').className, disabled: document.querySelector('[data-hero-go]').disabled,
                count: document.querySelector('[data-hero-count]').textContent})"""))
            return end, same, fresh

    end, same, fresh = asyncio.run(go())
    assert end["replayControls"] == 0 or not end["goVisible"], "after the run the connect button must be gone or disabled"
    assert end["cls"].split() == ["hero", "a", "b", "c", "d", "e"] and same.split() == end["cls"].split()
    assert fresh == {"cls": "hero a", "disabled": False, "count": "0"}


@live
def test_reduced_motion_removes_shake_and_bills_but_still_reaches_the_end():
    p, before, after = asyncio.run(run_sequence(1440, 900, False, reduced=True))
    assert after["label"] == "Connected" and not after["ctasHidden"] and after["count"] == "24"
    assert after["billsVisible"] == 0, "falling bills must not be drawn"
    for anim in after["tileAnims"]:
        name, dur = anim.rsplit(" ", 1)
        assert float(dur.rstrip("s")) < 0.05, f"tile animation still takes {dur} ({name})"


@live
def test_screen_reader_gets_two_short_messages_and_never_the_ticking_counter():
    p, before, after = asyncio.run(run_sequence(1440, 900, False))
    assert after["ann"] == ["Connecting your tools.", "All 24 tools connected. Choose how to continue: Book a call or Request a pilot."]

    async def tree():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=800)
            return json.loads(await page.evaluate("""JSON.stringify({
                counterInLive: !!document.querySelector('[data-hero-count]').closest('[aria-live]'),
                counterHidden: !!document.querySelector('[data-hero-count]').closest('[aria-hidden=true]'),
                tilesHidden: [...document.querySelectorAll('.tile')].every(t => t.closest('[aria-hidden=true]')),
                focusableInScene: document.querySelectorAll('[data-hero-stage] a, [data-hero-stage] button, [data-hero-stage] [tabindex]').length,
                headingLevels: [...document.querySelectorAll('h1')].length,
                buttonName: document.querySelector('[data-hero-go]').textContent.trim(),
                liveRegions: [...document.querySelectorAll('[data-weam-hero] [aria-live]')].map(e => e.getAttribute('role'))})"""))

    t = asyncio.run(tree())
    assert t == {"counterInLive": False, "counterHidden": True, "tilesHidden": True, "focusableInScene": 0, "headingLevels": 1,
                 "buttonName": "Connect your tools", "liveRegions": ["status"]}


@live
def test_keyboard_only_user_can_run_the_hero_and_lands_on_the_first_cta():
    p, before, after = asyncio.run(run_sequence(1440, 900, False, keyboard=True))
    assert after["label"] == "Connected" and after["focus"] == "book", f"focus after the swap: {after['focus']}"


@live
@pytest.mark.parametrize("w,h", [(320, 640), (390, 844), (720, 900), (768, 1024), (1024, 768), (1280, 800), (1440, 900)])
def test_hero_never_scrolls_sideways_and_first_paint_is_stable(w, h):
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(w, h, mobile=w < 720)
            p = await page.goto(f"{BASE}{HERO_URL}", settle_ms=1500)
            return p, await page.contrast_failures("body", ".hero__stage, .hero__rain, #wpadminbar")

    p, fails = asyncio.run(go())
    assert not p.horizontal_overflow, f"{w}px: page is {p.scroll_width}px wide"
    assert p.cls < 0.1
    assert not [f for f in fails if not f.get("unknown")], f"{w}px: {fails}"


@live
def test_phone_after_the_sequence_shows_both_ctas_without_scrolling_and_hides_pills():
    p, before, after = asyncio.run(run_sequence(390, 844, True))
    assert after["pillsDisplay"] == "none"
    assert all(c["bottom"] <= 844 for c in after["ctas"]), f"CTAs below the fold: {after['ctas']}"
    assert all(c["h"] >= 44 for c in after["ctas"])
    assert not p.horizontal_overflow


# ---- 2.4 funnel end to end -------------------------------------------------------------------------------------
def _internal_key():
    envfile = ROOT / ".env"
    if envfile.exists():
        for line in envfile.read_text(encoding="utf-8").splitlines():
            if line.startswith("INTERNAL_API_KEY="):
                return line.split("=", 1)[1].strip()
    return None


def _funnel():
    r = httpx.get(f"{LEAD_DIRECT}/api/v1/leads/admin/funnel?days=1", headers={"X-Internal-Key": _internal_key()}, timeout=20)
    assert r.status_code == 200, r.text
    return {s["step"]: s["sessions"] for s in r.json()["steps"]}


@live
def test_one_visitor_walking_the_whole_funnel_is_counted_at_every_step():
    if not _internal_key():
        pytest.skip("no INTERNAL_API_KEY in .env")
    before = _funnel()
    marker = uuid.uuid4().hex[:8]

    async def journey():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=1200)
            await page.click("[data-hero-go]")
            await page.wait(3300)
            await page.click("[data-hero-ctas] [data-cta=book]")
            assert await page.wait_for("location.pathname.includes('book-a-call')", 8000), "CTA did not navigate"
            await page.wait(800)
            for sel, val in [("input[name=name]", "Funnel Tester"), ("input[name=email]", f"qa+{marker}@example.com"), ("input[name=company]", f"QA Funnel {marker}"),
                             ("input[name=locations]", "12"), ("input[name=consent]", "on")]:
                await page.fill(sel, val)
            await page.click("form[data-weam-form] button[type=submit]")
            ok = await page.wait_for("document.querySelector('[data-done]') && !document.querySelector('[data-done]').hidden", 10000)
            return ok, await page.evaluate("document.querySelector('[data-summary-title]').textContent + ' / ' + document.querySelector('[data-done]').textContent.trim()")

    ok, msg = asyncio.run(journey())
    assert ok, "form gave no response"
    time.sleep(2.5)                                                    # the writer flushes every second
    after = _funnel()
    for step in ("hero_view", "connect_click", "hero_complete", "cta_click", "lead_submitted"):
        assert after[step] >= before[step] + 1, f"{step} not counted: before {before[step]}, after {after[step]} (form said: {msg!r})"
