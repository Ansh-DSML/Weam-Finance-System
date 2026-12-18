"""
FILE: tests/qa/test_hero.py
DOES: Tests the home hero, a before and an after: its demo data, markup, pure-CSS sequence, reduced motion, the Connect and "See it before" button, screen-reader and keyboard behaviour,
      phone and tablet layout, and the funnel events that reach the database.
HOLDS: Static checks on hero data, markup, CSS and script; Node checks of tracking.js; live Chrome runs of the hero at 1440 / 390 / 320 px (overflow, call-to-action position,
      announcements, the Connect round trip); an end-to-end funnel run hero -> Connect -> CTA -> form -> lead checked through the lead service's funnel report. Live tests need GATEWAY_URL and Chrome.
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


def hero_php(name):
    """Evaluate one hero-data function with PHP itself (skips where PHP is not installed)."""
    from qa_helpers import find_php
    php = find_php()
    if not php:
        pytest.skip("PHP not installed")
    code = ("define('ABSPATH','x'); require " + json.dumps((THEME / "inc/content-data.php").as_posix()) + "; require " + json.dumps((THEME / "inc/hero-data.php").as_posix())
            + f"; echo json_encode({name}());")
    r = subprocess.run([php, "-r", code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


# ---- 2.1 data ----------------------------------------------------------------------------------------------
def test_the_hero_shows_seven_distinct_tools_each_placed_around_the_head_and_three_units():
    tools = hero_php("weam_hero_sources")
    assert len(tools) == 7 and len({t["slug"] for t in tools}) == 7 and len({t["name"] for t in tools}) == 7
    for tool in tools:
        assert 0 <= tool["x"] <= 100 and 0 <= tool["y"] <= 100 and abs(tool["r"]) <= 10, f"{tool['slug']} sits outside the picture"
    rows = hero_php("weam_hero_rows")
    assert [r["unit"] for r in rows] == ["Unit 12", "Unit 41", "Unit 77"]
    assert sum(1 for r in rows if r["gap"]) == 1, "exactly one unit has a gap"


def test_the_demo_arithmetic_holds_and_matches_the_claims_register():
    rows = {r["unit"]: r for r in hero_php("weam_hero_rows")}
    gap = rows["Unit 41"]
    assert gap["recorded"] - gap["reported"] == gap["gap"] == 12650
    assert gap["recorded"] == gap["deposits"], "the bank agrees with the job system, so the report is the odd one out"
    assert round(gap["gap"] * 0.06) == hero_php("weam_demo_match")["royalty"] == 759
    for unit in ("Unit 12", "Unit 77"):
        assert rows[unit]["reported"] == rows[unit]["recorded"] == rows[unit]["deposits"] and rows[unit]["gap"] == 0
    register = read(ROOT / "docs/CLAIMS_REGISTER.md")
    for figure in ("184,200", "196,850", "12,650", "759", "92,400", "148,650"):
        assert figure in register, f"{figure} is shown on the home page and must be in the claims register"


# ---- 2.2 markup, CSS and script (static) ---------------------------------------------------------------------
def test_markup_has_one_h1_one_live_region_a_real_table_and_a_connect_button():
    php = read(THEME / "template-parts/hero-connect.php")
    assert php.count("<h1") == 1 and php.count("aria-live") == 1
    assert re.search(r'class="sr-only" role="status" aria-live="polite" data-hero-announce', php)
    assert '<table class="stmt__table">' in php and "<caption" in php and php.count('scope="col"') == 5 and 'scope="row"' in php
    assert not re.search(r"hero__(sun|orb|spot)", php), "no decorative glow blobs: the colour is an eased gradient on the box itself"
    assert "Demo data" in php and "Made-up figures" in php
    assert re.search(r'<button type="button" class="connect" data-hero-connect>', php), "Connect is a real button"
    assert "data-hero-label" in php and "Connect your tools" in php and "stmt__replay" not in php
    assert "weam_ctas('hero')" in php, "the two calls to action are in the hero from the first paint, not behind an animation"
    assert php.index("weam_ctas('hero')") < php.index('class="stage"'), "the calls to action come before the picture in the page flow"


def test_the_before_is_only_seven_floating_tool_logos_no_picture_no_map_no_ring():
    """The owner: remove the picture of the man at the desk, keep just the tools, floating. Also no map, no link line, no hub flash, no grid."""
    php = read(THEME / "template-parts/hero-connect.php")
    assert "<img class=\"before__img\"" not in php and "hero-before.jpg" not in php, "the picture is gone"
    assert not (THEME / "assets/img/hero-before.jpg").exists(), "and so is the file: nothing unused is served"
    assert re.search(r'<ul class="tools" aria-hidden="true">', php), "the floating logos are decoration: the real list of tools is in the statement"
    assert php.count('class="tool"') == 1 and "foreach ($src as $i => $t)" in php
    assert php.count("<svg") == 1 and '<svg class="stmt__ring"' in php, "the one drawing in the hero is the pen ring round the gap on the statement"
    assert php.count("<canvas") == 1 and '<canvas class="hero__field" data-field aria-hidden="true">' in php and php.index("<canvas") < php.index('class="hero__box"'), "the background is one canvas of dots (home.js), full width, outside the box that animates in"
    for gone in ('class="links"', "links__p", "before__hub", "before__tag"):
        assert gone not in php, f"{gone} must not come back"
    css = read(THEME / "assets/css/hero.css")
    for gone in (".links", "before__hub", "before__tag", "before__img", "l-draw", "b-flash", "b-drain", "linear-gradient(rgba("):
        assert gone not in css, f"{gone} was removed from the hero: no picture, ring, hub flash, tag or grid lines"
    before = re.search(r"\.before\{([^}]*)\}", css).group(1)
    assert "background" not in before and "box-shadow" not in before and "border-radius" not in before, "nothing sits behind the logos: they float on the yellow"


def test_the_seven_logos_start_scattered_so_they_look_random_and_never_touch():
    data = read(THEME / "inc/hero-data.php")
    pts = [(s, int(x), int(y)) for s, x, y in re.findall(r"'slug'=>'([a-z-]+)','name'=>'[^']+','x'=>(\d+),'y'=>(\d+)", data)]
    assert len(pts) == 7 and len({s for s, _, _ in pts}) == 7, pts
    assert all(12 <= x <= 88 and 8 <= y <= 92 for _, x, y in pts), "none on the edge of the stage"
    for i, (_, x1, y1) in enumerate(pts):
        for _, x2, y2 in pts[i + 1:]:
            assert abs(x1 - x2) >= 20 or abs(y1 - y2) >= 20, f"two logos start too close: ({x1},{y1}) and ({x2},{y2})"
    assert len({x for _, x, _ in pts}) >= 6 and len({y for _, _, y in pts}) >= 6, "no neat rows or columns"
    css = read(THEME / "assets/css/hero.css")
    scales = [float(v) for v in re.findall(r"\.tool:nth-child\(\d\)\{[^}]*--sc:([\d.]+)\}", css)]
    assert len(scales) == 7 and len(set(scales)) >= 5 and 0.85 <= min(scales) and max(scales) <= 1.15, "slightly different sizes give the field some depth"


def test_the_statement_opens_like_a_lens_from_where_the_logos_meet_and_the_drift_pauses_out_of_sight():
    css = read(THEME / "assets/css/hero.css")
    assert re.search(r"\.before\{--hx:50;--hy:50;", css), "the logos meet in the middle of the stage"
    assert re.search(r"\.hero\.is-before \.stmt\{visibility:hidden;clip-path:circle\(0% at 50% 50%\)\}", css), "closed until Connect"
    assert re.search(r"\.hero\.is-after \.stmt\{transition:clip-path 1\.1s var\(--ease-io\) 1\.3s,visibility 0s 1\.3s\}", css), "opens as the logos arrive"
    nojs = read(THEME / "assets/css/hero-nojs.css")
    assert "clip-path:none" in nojs, "without script the finished statement is fully open"
    pause = ".hero.is-paused:not(.is-back) .tool{animation-play-state:paused}"
    assert pause in css and css.index(pause) > css.index("@keyframes t-split") and css.rindex("animation:t-float") < css.index(pause), "declared after every animation shorthand, so none can reset it"
    js = read(THEME / "assets/js/hero.js")
    assert "is-paused" in js and "IntersectionObserver" in js and "visibilitychange" in js, "off screen or in a background tab, the drift stops"
    assert ".connect:active{scale:.96}" in css, "a press you can feel"


def test_without_script_a_noscript_stylesheet_shows_the_finished_after_state():
    php = read(THEME / "template-parts/hero-connect.php")
    assert re.search(r"<noscript><link rel=\"stylesheet\" href=\"<\?php echo esc_url\(get_theme_file_uri\('assets/css/hero-nojs\.css'\)", php)
    css = read(THEME / "assets/css/hero-nojs.css")
    assert ".hl__b" in css and ".hl__a" in css and ".before" in css and ".stage__bar" in css and ".stmt" in css, "hides the before and the button, shows the after"
    assert "animation" not in css and "transition" not in css


def test_the_headlines_are_short_one_for_each_state():
    php = read(THEME / "template-parts/hero-connect.php")
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', php, re.S).group(1)
    for cls in ("hl__b", "hl__a"):
        words = re.sub(r"<[^>]+>", "", re.search(rf'<span class="{cls}">(.*?)</span>', h1).group(1)).split()
        assert 3 <= len(words) <= 9, f"{cls}: {words}"


def test_the_sequence_is_pure_css_inside_the_no_preference_query_and_only_the_logos_drift():
    css = read(THEME / "assets/css/hero.css")
    head, _, motion = css.partition("@media (prefers-reduced-motion:no-preference){")
    assert motion, "the animations must live in prefers-reduced-motion:no-preference"
    assert "animation:" not in head and "animation-name" not in head, "no animation outside the no-preference query (a reduced-motion visitor would wait for the delays)"
    loops = re.findall(r"animation:([^;}]*\binfinite\b[^;}]*)", css)
    assert loops and all(x.strip().startswith("t-float") for x in loops), "the only thing that repeats is the logos drifting (the glows are gone: a drifting glow is the generic AI look)"
    assert css.count("infinite") == len(loops) and "@keyframes t-float" in motion and "o-drift" not in css
    merge = re.search(r"@keyframes t-merge\{(.*?)\}\}", motion, re.S).group(1)
    assert "opacity" not in merge, "the tiles do not fade one by one (overlapping half-clear tiles show through each other): the whole list fades as a group"
    assert re.search(r"\.hero\.is-after \.tools\{animation:g-out", motion) and re.search(r"\.hero\.is-back \.tools\{animation:g-in", motion) and ".tools{isolation:isolate}" in motion
    params = re.findall(r"\.tool:nth-child\((\d)\)\{--d:([\d.]+)s;--w:(-?[\d.]+)s;--fx:(-?\d+)px;--fy:(-?\d+)px;--gx:(-?\d+)px;--gy:(-?\d+)px;--sc:[\d.]+\}", css)
    assert [p[0] for p in params] == [str(i) for i in range(1, 8)], "each of the seven logos has its own path"
    assert len({p[1] for p in params}) == 7 and len({p[2] for p in params}) == 7, "no two logos share a speed or a start point, so they never move in step"
    assert all(5 <= float(p[1]) <= 12 for p in params), "slow drifts, 5 to 12 seconds a loop"
    assert all(max(abs(int(v)) for v in p[3:]) <= 20 for p in params), "a drift of at most 20 px, so a logo never covers his face"
    t0 = float(re.search(r"\.stmt\{--t0:([\d.]+)s", css).group(1))
    assert re.search(r"\.stmt\.is-run \.stmt__flag\{animation:h-rise \.5s var\(--ease-out\) calc\(var\(--t0\) \+ 2\.9s\) both\}", motion), "the last step"
    js = read(THEME / "assets/js/hero.js")
    run_ms = int(re.search(r"RUN_MS\s*=\s*(\d+)", js).group(1))
    last_end = t0 + 2.9 + 0.5
    assert last_end * 1000 <= run_ms <= last_end * 1000 + 600, f"the button waits {run_ms} ms but the sequence ends at {last_end * 1000:.0f} ms"
    for body in re.findall(r"@keyframes [\w-]+\{(.*?)\}\s*(?=@keyframes|\.|\}|$)", motion, re.S):
        assert not re.search(r"(?<![-\w])(width|height|top|left|right|bottom|margin|padding)\s*:", body), "animate transform, opacity, colour, filter and clip-path, never layout"


def test_the_script_runs_connect_and_back_fires_the_two_events_and_never_blocks_the_ctas():
    js = read(THEME / "assets/js/hero.js")
    assert js.count("addEventListener('click'") == 1
    assert "weam:hero-complete" in js and "weam:connect-click" in js and "prefers-reduced-motion: reduce" in js
    assert "if (busy) return;" in js and "aria-disabled" in js and "btn.disabled" not in js, "aria-disabled keeps keyboard focus on the button while it works"
    assert js.count("weam:hero-complete") >= 1 and "completed" in js, "hero_complete is sent once, not on every press"
    assert re.search(r"is-before", js) and re.search(r"is-after", js) and re.search(r"is-back", js)
    assert "hidden = true" not in js, "the script never hides a call to action"


def test_reduced_motion_global_guard_still_exists():
    assert "animation-duration:.01ms!important" in read(THEME / "assets/css/base.css")


def test_subtitle_never_drops_below_large_text_size():
    css = read(THEME / "assets/css/hero.css")
    m = re.search(r"\.hero__sub\{[^}]*font-size:clamp\((\d+)px", css)
    assert m and int(m.group(1)) >= 18, "the subtitle sits on the yellow hero at 11.7:1, so 18 px is the floor, never smaller"


def test_the_statement_fits_a_phone_without_scrolling_sideways():
    css = read(THEME / "assets/css/hero.css")
    assert "table-layout:fixed" in css and "@media(max-width:520px){" in css and ".stmt__table{font-size:14px}" in css.split("@media(max-width:520px){")[1]
    assert re.search(r"@media\(max-width:960px\)\{\s*\.hero__in\{grid-template-columns:1fr\}", css), "one column below 960 px"
    assert "container-type:size" in css, "the logos are placed in container units, so they meet in the middle at every width"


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
SNAPSHOT = """JSON.stringify({
    hero: document.querySelector('[data-weam-hero]').className, label: document.querySelector('[data-hero-label]').textContent,
    busy: document.querySelector('[data-hero-connect]').getAttribute('aria-disabled'), announce: document.querySelector('[data-hero-announce]').textContent,
    stmt: getComputedStyle(document.querySelector('.stmt')).visibility, before: getComputedStyle(document.querySelector('.before')).visibility,
    tools: document.querySelectorAll('.tool').length, logos: [...document.querySelectorAll('.tool img')].filter(i => i.complete && i.naturalWidth > 0).length,
    flag: getComputedStyle(document.querySelector('.stmt__flag')).opacity, row: getComputedStyle(document.querySelector('.stmt__table tbody tr')).opacity,
    rows: document.querySelectorAll('.stmt__table tbody tr').length, gap: document.querySelector('.row--gap th').textContent,
    ctas: [...document.querySelectorAll('.hero__cta a')].map(a => ({cta: a.dataset.cta, text: a.textContent.trim(), bottom: Math.round(a.getBoundingClientRect().bottom), h: Math.round(a.getBoundingClientRect().height)}))})"""


async def snap(page):
    return json.loads(await page.evaluate(SNAPSHOT))


async def hero_state(width, height, mobile, reduced=False):
    """Load the home page, look at the before, press Connect, look again once the sequence has ended."""
    async with probe.Browser() as b:
        page = await b.new_page(width, height, mobile)
        if reduced:
            await page.reduced_motion(True)
        p = await page.goto(f"{BASE}{HERO_URL}", settle_ms=300)
        early = await snap(page)
        await page.click("[data-hero-connect]")
        await page.wait(300 if reduced else 5200)
        late = await snap(page)
        return p, early, late


@live
def test_the_first_paint_is_the_before_with_the_ctas_in_place_and_connect_builds_the_statement():
    p, early, late = asyncio.run(hero_state(1440, 900, False))
    assert [c["cta"] for c in early["ctas"]] == ["book", "pilot"] and [c["text"] for c in early["ctas"]] == ["Book a call", "Request a pilot"]
    assert "is-before" in early["hero"] and early["label"] == "Connect your tools" and early["before"] == "visible" and early["stmt"] == "hidden"
    assert early["tools"] == 7 and early["logos"] == 7, f"every logo must load: {early}"
    assert "is-after" in late["hero"] and late["label"] == "See it before" and late["busy"] is None
    assert late["before"] == "hidden" and late["stmt"] == "visible"
    assert float(late["flag"]) == 1 and float(late["row"]) == 1 and late["rows"] == 3 and late["gap"] == "Unit 41"
    assert late["announce"].startswith("Demo result: Unit 41 has a gap of $12,650")
    assert p.cls < 0.1, f"layout shift {p.cls}"


@live
def test_reduced_motion_swaps_to_the_after_at_once_with_nothing_left_waiting():
    p, early, late = asyncio.run(hero_state(1440, 900, False, reduced=True))
    assert "is-after" in late["hero"] and float(late["flag"]) == 1 and float(late["row"]) == 1 and late["before"] == "hidden"
    assert late["label"] == "See it before" and late["busy"] is None, "no waiting for visitors who asked for less motion"


@live
def test_connect_cannot_be_pressed_twice_while_it_runs_and_see_it_before_plays_the_way_back():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=300)
            await page.click("[data-hero-connect]")
            await page.wait(300)
            running = await snap(page)
            await page.click("[data-hero-connect]")                          # a second press while it runs must do nothing
            await page.wait(300)
            still = await snap(page)
            await page.wait(5000)
            await page.click("[data-hero-connect]")                          # "See it before"
            await page.wait(2200)
            back = await snap(page)
            await page.click("[data-hero-connect]")                          # and Connect works again
            await page.wait(5200)
            again = await snap(page)
            return running, still, back, again

    running, still, back, again = asyncio.run(go())
    assert running["busy"] == "true" and running["announce"] == "Connecting your tools." and running["label"] == "Connecting..."
    assert "is-after" in still["hero"] and "is-back" not in still["hero"], "the second press was ignored"
    assert "is-before" in back["hero"] and "is-back" not in back["hero"] and back["label"] == "Connect your tools" and back["busy"] is None and back["stmt"] == "hidden"
    assert "is-after" in again["hero"] and again["label"] == "See it before" and float(again["flag"]) == 1


@live
def test_keyboard_user_reaches_book_pilot_and_connect_in_the_hero_without_any_trap():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}{HERO_URL}", settle_ms=500)
            seen = []
            for _ in range(18):
                await page.press("Tab")
                seen.append(await page.evaluate("document.activeElement.dataset.cta || (document.activeElement.hasAttribute('data-hero-connect') ? 'connect' : document.activeElement.tagName)"))
            await page.press("Enter")                                        # Enter on the focused Connect (if reached) starts it
            return seen

    seen = asyncio.run(go())
    assert "book" in seen and "pilot" in seen and "connect" in seen, seen


@live
@pytest.mark.parametrize("w,h", [(320, 640), (390, 844), (720, 900), (768, 1024), (1024, 768), (1280, 800), (1440, 900)])
def test_hero_never_scrolls_sideways_and_first_paint_is_stable(w, h):
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(w, h, mobile=w < 720)
            p = await page.goto(f"{BASE}{HERO_URL}", settle_ms=1500)
            return p, await page.contrast_failures("body", ".hero__sun, .before, #wpadminbar")

    p, fails = asyncio.run(go())
    assert not p.horizontal_overflow, f"{w}px: page is {p.scroll_width}px wide"
    assert p.cls < 0.1
    assert not [f for f in fails if not f.get("unknown")], f"{w}px: {fails}"


@live
def test_phone_shows_both_ctas_inside_the_first_screen_or_just_below_the_headline():
    p, early, late = asyncio.run(hero_state(390, 844, True))
    assert all(c["h"] >= 44 for c in early["ctas"]) and not p.horizontal_overflow
    assert all(c["bottom"] <= 844 for c in early["ctas"]), f"CTAs below the fold on a phone: {early['ctas']}"
    assert "is-after" in late["hero"] and float(late["row"]) == 1, "Connect works on a phone too"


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
            await page.click("[data-hero-connect]")                        # pressing Connect is the connect_click
            await page.wait(5400)                                          # the sequence ends on its own: hero_complete
            await page.click(".hero__cta [data-cta=book]")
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
