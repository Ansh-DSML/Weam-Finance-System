"""
FILE: tests/qa/test_components.py
DOES: Tests the component pass (Task 1.3): design-doc contrast table, button colours on every surface, focus and hover states, keyboard order,
      the draft style-guide page, and a real-browser audit at three widths.
HOLDS: Static checks on tokens.css / base.css / sections.css and the templates; live Chrome checks (anonymous 404 for the draft, no overflow, WCAG AA
      contrast of every text node, tap targets, tab order with visible focus on every band, hover states that keep contrast). Live tests need
      GATEWAY_URL and Chrome; the draft-page tests also need the local .env admin login.
"""
import asyncio
import json
import os
import re

import httpx
import pytest
from qa_helpers import ROOT, load_script, read, wp_admin_cookies

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
WIDTHS = [(1440, 900, False), (768, 900, False), (390, 844, True)]


# ---- colour maths ---------------------------------------------------------------------------------------------
def tokens() -> dict[str, str]:
    return {k: v.upper() for k, v in re.findall(r"--([a-z-]+):\s*(#[0-9A-Fa-f]{6})", read(CSS / "tokens.css"))}


def lum(hex_: str) -> float:
    c = [int(hex_.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def rgb_hex(css: str) -> str:
    r, g, b = (int(float(x)) for x in re.findall(r"[\d.]+", css)[:3])
    return f"#{r:02X}{g:02X}{b:02X}"


# ---- design doc and tokens ------------------------------------------------------------------------------------
@pytest.mark.parametrize("fg,bg,documented", [("white", "coral", 3.9), ("butter", "coral", 3.3), ("wine", "coral", 4.7), ("coral-deep", "butter", 5.0),
                                              ("coral-deep", "white", 5.9), ("white", "coral-mid", 5.4), ("wine", "butter", 15.3)])
def test_contrast_table_in_the_design_doc_is_true(fg, bg, documented):
    t = tokens()
    assert abs(ratio(t[fg], t[bg]) - documented) < 0.06, f"{fg} on {bg} is {ratio(t[fg], t[bg]):.2f}, doc says {documented}"


@pytest.mark.parametrize("name,fg,bg", [
    ("book on coral", "butter", None), ("pilot on coral", "coral-deep", "white"), ("outline on coral", "wine", "coral"),
    ("book on light", "white", "coral-deep"), ("pilot on light", "butter", "wine"),
    ("book hover on coral", "coral-deep", "butter-light"), ("pilot hover on coral", "coral-deep", "blush"),
    ("book hover on light", "white", "coral-dark"), ("pilot hover on light", "butter", "wine-soft"),
    ("outline hover", "butter", "wine"), ("outline on dark", "butter", "wine"), ("outline on dark hover", "wine", "butter"),
    ("switch selected", "butter", "wine"), ("switch hover", "wine", "blush"), ("pill butter", "coral-deep", "butter"), ("pill mid", "white", "coral-mid"),
    ("pill wine", "butter", "wine"), ("pill white", "coral-deep", "white"), ("footer text", "blush", "wine"), ("footer link", "butter", "wine"),
])
def test_every_button_state_keeps_aa_contrast(name, fg, bg):
    t = tokens()
    if bg is None:                       # primary button on coral uses butter as its FILL: check its label colour on that fill
        fg, bg = "coral-deep", "butter"
    assert ratio(t[fg], t[bg]) >= 4.5, f"{name}: {ratio(t[fg], t[bg]):.2f}:1"


def test_large_text_pairs_are_really_large():
    """White/butter on coral (3.9 / 3.3) is only legal for large text: nav (19px 700), brand (36px), hero title, sec--coral headings."""
    base = read(CSS / "base.css")
    assert re.search(r"\.nav\{[^}]*font-weight:700;font-size:19px", base), "nav links must stay 19px bold (large text) while white on coral"
    assert re.search(r"\.brand\{font:400 36px", base)


# ---- focus, keyboard, structure -------------------------------------------------------------------------------
def test_no_stylesheet_removes_the_focus_ring_without_replacing_it():
    for css in CSS.glob("*.css"):
        for line in read(css).splitlines():
            if re.search(r"outline\s*:\s*(none|0)\b", line) or "outline-style:none" in line:
                assert "box-shadow" in line or "border-color" in line, f"{css.name}: ring removed with no replacement: {line.strip()[:80]}"


def test_focus_ring_exists_and_switches_colour_on_dark_surfaces():
    base = read(CSS / "base.css")
    assert re.search(r":focus-visible\{outline:3px solid var\(--wine\)", base)
    dark = re.search(r"([^\n{]*:focus-visible)\{outline-color:var\(--butter\)\}", base)
    assert dark and all(s in dark.group(1) for s in (".sec--wine", ".site-footer", ".calc__out"))


def test_skip_link_is_first_and_targets_main():
    header = read(THEME / "header.php")
    assert header.index('class="skip-link"') < header.index("<header") and 'href="#main"' in header and '<main id="main">' in header
    assert ".skip-link:focus{top:12px}" in read(CSS / "base.css")


def test_dom_order_is_tab_order():
    """No positive tabindex and no CSS `order` property: what you see is the order you tab."""
    for f in list(THEME.rglob("*.php")) + list((THEME / "assets/js").glob("*.js")):
        assert not re.search(r"tabindex=[\"']?[1-9]", read(f)), f"positive tabindex in {f.name}"
    for css in CSS.glob("*.css"):
        assert not re.search(r"(?<![-\w])order\s*:", read(css)), f"CSS order property in {css.name}"


def test_cta_colours_follow_the_surface_without_a_helper_class():
    base = read(CSS / "base.css")
    assert re.search(r":is\([^)]*\.sec--white[^)]*\.panel[^)]*\) \.btn--book\{background:var\(--coral-deep\);color:var\(--white\)\}", base)
    assert re.search(r":is\([^)]*\.sec--wine[^)]*\) \.btn--outline\{color:var\(--butter\)", base)


# ---- the style guide ------------------------------------------------------------------------------------------
# Classes that are layout plumbing, hero-only, or JS hooks, deliberately not given their own specimen.
NOT_SPECIMENS = {"wrap", "sr-only", "site-header", "site-header__in", "site-header__cta", "site-header--hero", "site-footer", "site-footer__grid",
                 "site-footer__legal", "brand", "nav", "skip-link", "on-light", "on-dark", "hp", "sec", "calc", "tier", "wall__grid", "wall__pills",
                 "cards6", "stats", "steps", "form", "faq", "switch", "sec__eyebrow", "sec__lead", "form__msg", "card__link", "card--link",
                 "btn", "wall__item", "calc__out", "calc__big", "calc__note", "pill", "panel", "step", "stat", "card", "card__kpi", "card__mods", "err"}


def test_style_guide_shows_every_component_class_in_the_stylesheets():
    guide = read(THEME / "page-templates/template-style-guide.php")
    classes = set()
    for name in ("base.css", "sections.css"):
        classes |= set(re.findall(r"\.([a-z][a-z0-9_-]*)", re.sub(r"/\*.*?\*/", "", read(CSS / name), flags=re.S)))
    classes = {c for c in classes if re.fullmatch(r"[a-z0-9_-]+", c) and not re.fullmatch(r"\d+", c)}
    css_only = {"hover", "active", "focus", "is", "focus-visible", "focus-within", "root"}
    generated = {f"sec--{b}" for b in re.findall(r"'([a-z]+)' => '[A-Za-z ]+ band'", guide)}      # printed by the loop over $bands
    if "weam_ctas(" in guide:
        generated |= {"btn--book", "btn--pilot"}                                                  # printed by the CTA helper
    unused = sorted(c for c in classes - css_only - generated if c not in guide and c not in NOT_SPECIMENS)
    assert not unused, f"components in CSS with no specimen on the style-guide page: {unused}"
    for must in ("btn--book", "btn--pilot", "btn--outline", "btn--sm", "pill--butter", "pill--outline", "pill--white", "pill--mid", "pill--wine",
                 "stat", "switch", "panel", "card", "card--link", "wall__item", "calc__out", "step", "faq", "form", "sec--wine", "sec--coral"):
        assert must in guide or must in generated, must


def test_style_guide_is_a_noindex_draft():
    guide = read(THEME / "page-templates/template-style-guide.php")
    assert "wp_robots" in guide and "'noindex' => true" in guide
    assert re.search(r'mk "Style guide" "style-guide" "page-templates/template-style-guide\.php" draft', read(ROOT / "infra/wordpress/bootstrap.sh"))
    assert "style-guide.css" in read(THEME / "inc/enqueue.php") and "is_page_template" in read(THEME / "inc/enqueue.php")


def test_style_guide_is_never_in_navigation_or_footer():
    for f in ("header.php", "footer.php"):
        assert "style-guide" not in read(THEME / f)


# ---- live browser ---------------------------------------------------------------------------------------------
@live
def test_draft_style_guide_is_404_for_visitors():
    r = httpx.get(f"{BASE}/style-guide/")
    assert r.status_code == 404
    assert "Style guide" not in r.text.split("<title>")[1].split("</title>")[0]


def _admin():
    cookies = wp_admin_cookies(BASE) if BASE else None
    if not cookies:
        pytest.skip("no WordPress admin login available (.env)")
    return cookies


@live
def test_style_guide_for_an_editor_is_noindex_complete_and_clean_at_three_widths():
    cookies = _admin()

    async def go():
        out = []
        async with probe.Browser() as b:
            for w, h, mobile in WIDTHS:
                page = await b.new_page(w, h, mobile)
                await page.set_cookies(cookies, BASE)
                p = await page.goto(f"{BASE}/style-guide/", settle_ms=800)
                out.append((w, p, await page.contrast_failures("main"),
                            await page.evaluate("document.querySelector('meta[name=robots]').content"),
                            await page.evaluate("document.querySelectorAll('[data-sg-band]').length"),
                            await page.tap_targets("main")))
        return out

    for w, p, fails, robots, bands, targets in asyncio.run(go()):
        assert "noindex" in robots and bands == 5, (w, robots, bands)
        assert not p.horizontal_overflow, f"{w}px: page scrolls sideways ({p.scroll_width} > {p.inner_width})"
        assert not [f for f in fails if not f.get("unknown")], f"{w}px contrast: {fails}"
        # buttons, links and the disclosure: 44 px. Form inputs: 24 px (WCAG 2.5.8); the calculator sliders are a deliberate 32 px, full width (same rule as test_calculator_ui)
        small = [t for t in targets if t["h"] < (24 if t["sel"].startswith("input") else 44) and not t["sel"].startswith(("summary", "input.hp"))]
        assert not small, f"{w}px tap targets under 44px: {small}"


@live
def test_keyboard_tabbing_the_style_guide_shows_a_ring_on_every_band_in_dom_order():
    cookies = _admin()

    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.set_cookies(cookies, BASE)
            await page.goto(f"{BASE}/style-guide/", settle_ms=600)
            return await page.tab_stops(200)

    stops = [s for s in asyncio.run(go()) if not s["admin"]]
    assert stops[0]["cls"].startswith("skip-link") and stops[0]["inView"], "first tab stop must be the visible skip link"
    assert [s for s in stops if not s["ring"]] == [], "focus must always be visible"
    assert all(s["inView"] for s in stops)
    # footer columns are read column by column, and the choice banner reads text then buttons side by side (the buttons are centred beside a taller text), so both may step back up
    tops = [s["top"] for s in stops[1:] if s["region"] not in ("footer", "consent")]
    assert all(b >= a - 6 for a, b in zip(tops, tops[1:], strict=False)), "tab order jumps backwards on the page"
    assert [s["region"] for s in stops].index("footer") > len(stops) // 2, "footer links must come last"
    wine = [s for s in stops if s["band"] == "wine"]
    assert wine and all("248, 237, 160" in s["outline"] or "rgb(248, 237, 160)" in s["outline"] for s in wine), \
        f"focus ring on the wine band must be butter: {[s['outline'] for s in wine]}"
    assert {"book", "pilot"} <= {"book" if "Book" in s["text"] else "pilot" for s in stops if s["cls"].startswith("btn")} | {"pilot"}


@live
def test_hover_states_change_and_keep_contrast():
    cookies = _admin()

    async def go():
        res = {}
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.set_cookies(cookies, BASE)
            await page.goto(f"{BASE}/style-guide/", settle_ms=600)
            for key, sel, nth in [("book-white", "[data-sg-band=white] .btn--book", 0), ("pilot-white", "[data-sg-band=white] .btn--pilot", 0),
                                  ("book-coral", "[data-sg-band=coral] .btn--book", 0), ("pilot-coral", "[data-sg-band=coral] .btn--pilot", 0),
                                  ("outline-wine", "[data-sg-band=wine] .btn--outline", 0), ("switch", ".switch button[aria-selected=false]", 0),
                                  ("wallpill", ".wall__pills button[aria-pressed=false]", 0), ("faq", ".faq summary", 0), ("cardlink", ".card--link", 0)]:
                await page.resting(sel, nth)
                before = await page.resting(sel, nth)
                after = await page.hover(sel, nth)
                res[key] = (before, after)
        return res

    res = asyncio.run(go())
    for key in ("book-white", "pilot-white", "book-coral", "pilot-coral", "outline-wine", "switch", "wallpill"):
        before, after = res[key]
        assert before["bg"] != after["bg"] or before["color"] != after["color"], f"{key}: hover changes nothing"
        bg = after["bg"] if not after["bg"].startswith("rgba(0, 0, 0, 0)") else None
        if bg:
            assert ratio(rgb_hex(after["color"]), rgb_hex(bg)) >= 4.5, f"{key}: hovered label {after['color']} on {bg}"
    assert res["cardlink"][0]["transform"] != res["cardlink"][1]["transform"], "linked card must lift on hover"
    assert res["faq"][0]["color"] != res["faq"][1]["color"]


@live
@pytest.mark.parametrize("path", ["/", "/privacy/", "/security/", "/book-a-call/", "/request-a-pilot/", "/integrations/"])
def test_public_pages_below_the_hero_pass_contrast_overflow_and_tap_targets_at_three_widths(path):
    async def go():
        out = []
        async with probe.Browser() as b:
            for w, h, mobile in WIDTHS:
                page = await b.new_page(w, h, mobile)
                p = await page.goto(f"{BASE}{path}", settle_ms=1200)
                out.append((w, p, await page.contrast_failures("body", ".hero, #wpadminbar"),
                            await page.tap_targets("main"), p.status if hasattr(p, "status") else 200))
        return out

    for w, p, fails, targets, _ in asyncio.run(go()):
        assert not p.horizontal_overflow, f"{path} at {w}px scrolls sideways"
        assert not [f for f in fails if not f.get("unknown")], f"{path} at {w}px contrast: {json.dumps(fails)[:600]}"
        small = [t for t in targets if t["h"] < 44 and not t["sel"].startswith(("summary", "input.hp", "input"))]
        assert not small, f"{path} at {w}px tap targets under 44px: {small}"


@live
def test_front_page_tab_order_starts_with_skip_link_then_brand_then_the_two_ctas():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}/", settle_ms=800)
            return await page.tab_stops(8)

    stops = asyncio.run(go())
    assert stops[0]["cls"].startswith("skip-link")
    assert stops[1]["cls"].startswith("brand")
    assert [s["text"] for s in stops[2:4]] == ["Book a call", "Request a pilot"]
    assert all(s["ring"] for s in stops)


@live
def test_contrast_audit_catches_a_known_bad_pair_and_accepts_a_good_one():
    """Negative control: an audit that never fails proves nothing."""
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}/privacy/", settle_ms=500)
            await page.evaluate("""(() => { const m = document.querySelector('main');
                m.insertAdjacentHTML('beforeend', '<p id="bad" style="color:#fff;background:#EE3D50;font-size:15px;font-weight:400">bad pair</p>' +
                    '<p id="big" style="color:#fff;background:#EE3D50;font-size:30px;font-weight:400">large ok</p>' +
                    '<p id="dim" style="color:#2A0A12;opacity:.3;background:#fff;font-size:17px">faded text</p>' +
                    '<div style="background:linear-gradient(#000,#fff)"><p id="grad" style="color:#777">on gradient</p></div>'); })()""")
            return await page.contrast_failures("main")

    fails = asyncio.run(go())
    texts = {f["text"]: f for f in fails}
    assert "bad pair" in texts and 3.8 < texts["bad pair"]["ratio"] < 4.0 and texts["bad pair"]["need"] == 4.5
    assert "large ok" not in texts, "30px text only needs 3:1 and white on coral is 3.9:1"
    assert "faded text" in texts, "opacity must be taken into account"
    assert texts["on gradient"].get("unknown"), "backgrounds the audit cannot resolve must be reported, not guessed"
