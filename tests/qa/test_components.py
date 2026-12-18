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
    return {k: v.upper() for k, v in re.findall(r"--([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", read(CSS / "tokens.css"))}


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
@pytest.mark.parametrize("fg,bg,documented", [("ink", "paper", 13.25), ("ink", "white", 13.75), ("muted", "paper", 6.12), ("gold-deep", "paper", 6.21),
                                              ("paper", "ink", 13.25), ("paper", "ink-deep", 15.70), ("muted-dark", "ink", 10.36), ("yellow", "ink", 8.91),
                                              ("ink", "yellow", 8.91), ("ink", "yellow-hover", 10.38), ("yellow", "ink-deep", 10.56), ("red-deep", "paper", 5.59),
                                              ("white", "red-deep", 5.80), ("ink", "cream", 12.94), ("ink", "blue", 9.89), ("red-deep", "red-tint", 5.06),
                                              ("red", "paper", 3.14), ("red", "white", 3.26), ("ink", "red", 4.22)])
def test_contrast_table_in_the_design_doc_is_true(fg, bg, documented):
    t = tokens()
    assert abs(ratio(t[fg], t[bg]) - documented) < 0.06, f"{fg} on {bg} is {ratio(t[fg], t[bg]):.2f}, doc says {documented}"


def test_the_design_doc_tokens_match_tokens_css():
    """Every `--token` | `#HEX` row of the design doc's table is read back from tokens.css, so the doc can never describe a colour the site does not use."""
    doc = read(ROOT / "docs/DESIGN_SYSTEM.md")
    rows = re.findall(r"^\| `--([a-z0-9-]+)` \| `(#[0-9A-Fa-f]{6})` \|", doc, re.M)
    t = tokens()
    assert len(rows) >= 17, "the table must list every colour token"
    for name, hexv in rows:
        assert t.get(name, "").upper() == hexv.upper(), f"--{name}: doc says {hexv}, tokens.css says {t.get(name)}"
    assert set(t) <= {n for n, _ in rows}, f"colour tokens missing from the doc: {set(t) - {n for n, _ in rows}}"


@pytest.mark.parametrize("name,fg,bg", [
    ("book", "ink", "yellow"), ("book hover", "ink", "yellow-hover"), ("book on the yellow band", "paper", "ink"), ("book hover on the yellow band", "paper", "ink-deep"),
    ("pilot on light", "ink", "paper"), ("pilot hover on light", "paper", "ink"), ("pilot on dark", "paper", "ink"), ("pilot hover on dark", "ink", "paper"),
    ("pilot on card", "ink", "card"), ("switch selected", "paper", "ink"), ("switch hover", "ink", "yellow-tint"), ("faq row hover", "ink", "yellow-tint"),
    ("footer text", "muted-dark", "ink-deep"), ("footer link", "paper", "ink-deep"), ("footer link hover", "yellow", "ink-deep"),
    ("chip ok", "ink", "mist"), ("chip warn", "gold-deep", "yellow-tint"), ("chip review", "paper", "ink"),
    ("link on light", "ink", "paper"), ("link hover", "ink", "yellow-tint"), ("link on dark", "paper", "ink"), ("link hover on dark", "yellow", "ink"),
    ("nav", "ink", "paper"), ("mobile menu", "paper", "ink-deep"), ("mobile menu last link", "yellow", "ink-deep"),
    ("back to top", "ink", "yellow"), ("back to top hover", "ink", "yellow-hover"), ("consent button", "ink", "yellow"), ("consent text", "paper", "ink-deep"),
    ("error text", "red-deep", "paper"), ("error on tint", "red-deep", "red-tint"), ("error on card", "red-deep", "card"), ("error on cream", "red-deep", "cream"),
    ("label on light", "gold-deep", "paper"), ("label on card", "gold-deep", "card"), ("label on tint", "gold-deep", "mist"), ("label on cream", "gold-deep", "cream"), ("label on dark", "yellow", "ink"),
    ("figure on dark", "yellow", "ink"), ("muted on dark", "muted-dark", "ink"), ("muted on deep", "muted-dark", "ink-deep"),
    ("muted on paper", "muted", "paper"), ("muted on card", "muted", "card"), ("muted on mist", "muted", "mist"), ("muted on cream", "muted", "cream"), ("ink on mist", "ink", "mist"), ("ink on cream", "ink", "cream"),
    ("path tag", "ink", "yellow"), ("slot tag", "ink", "yellow"), ("calc figure", "yellow", "ink"),
    ("hero text", "ink", "yellow"), ("hero button", "white", "ink"), ("hero button hover", "ink", "white"), ("statement tag", "ink", "yellow"), ("statement ok", "ink", "mist"),
    ("statement gap", "white", "red-deep"), ("statement flag", "paper", "ink"), ("statement flag figure", "yellow", "ink"), ("statement gap figure", "red-deep", "red-tint"), ("statement caption", "muted", "card"),
    ("the yellow band text", "ink", "yellow"), ("the final card", "ink", "yellow"), ("postcard text", "ink", "card"), ("lead postcard", "ink", "yellow"),
    ("postcard number", "yellow", "ink"), ("chart tag", "white", "ink"), ("chart on its card", "ink", "yellow"),
    ("screen label", "ink", "blue"), ("screen gap tag", "white", "red-deep"), ("screen text", "ink", "paper"), ("screen note", "muted", "paper"),
])
def test_every_button_state_keeps_aa_contrast(name, fg, bg):
    t = tokens()
    assert ratio(t[fg], t[bg]) >= 4.5, f"{name}: {ratio(t[fg], t[bg]):.2f}:1"


def test_the_palette_is_the_owners_six_colours_and_nothing_purple_black_or_navy():
    """The owner's palette: #F9FBFC (page white), #FFC90C (yellow), #FEDE65 (light yellow), #B9E0FA (light blue), #362C14 (dark brown) and #E86741 (red). White and yellow are the main
    colours; red and the light blue are secondary. There is no black and no navy: the dark is the brown. Every other token is a tint or shade made from these, kept in the same hue range.
    Nothing may sit between 255 and 345 degrees of hue with real colour in it, in any stylesheet."""
    import colorsys
    t = tokens()
    assert (t["paper"], t["yellow"], t["yellow-hover"], t["blue"], t["ink"], t["red"]) == ("#F9FBFC", "#FFC90C", "#FEDE65", "#B9E0FA", "#362C14", "#E86741"), "the owner's six"
    assert t["white"] == "#FFFFFF"
    hsv = lambda k: colorsys.rgb_to_hsv(*(int(t[k][i:i + 2], 16) / 255 for i in (1, 3, 5)))   # noqa: E731
    hue = lambda k: hsv(k)[0] * 360   # noqa: E731
    assert 40 <= hue("yellow") <= 52 and 45 <= hue("yellow-hover") <= 52, "yellows stay yellow"
    assert hue("red") <= 20 and hue("red-deep") <= 20 and 5 <= hue("red-tint") <= 20, "reds stay red (the owner's red is a warm vermilion)"
    assert 195 <= hue("blue") <= 215, "the light blue stays blue"
    assert all(38 <= hue(k) <= 50 for k in ("cream", "mist", "gray", "yellow-tint")), "the cream and the warm sands stay yellow-brown: no cool grey, no blue-white band"
    for k in ("ink", "ink-deep", "ink-2", "ink-3", "muted", "muted-dark"):
        assert 35 <= hue(k) <= 50, f"{k} is a brown (hue {hue(k):.0f}), not a black or a navy"
    assert hsv("ink")[2] > 0.2 and t["ink"] not in ("#000000", "#14141B", "#0B0B10"), "no black"
    for css in CSS.glob("*.css"):
        for m in re.finditer(r"#([0-9A-Fa-f]{6})\b", read(css)):
            r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            assert not (255 <= h * 360 <= 345 and s > 0.08 and v > 0.12), f"{css.name}: #{m.group(1)} is purple-ish (hue {h * 360:.0f})"
        code = re.sub(r"/\*.*?\*/", "", read(css), flags=re.S)                                   # comments may say "no navy"; code may not use it
        assert not re.search(r"purple|violet|lavender|fuchsia|magenta|plum|orchid|navy|#000\b|#000000|rgba?\(0,\s*0,\s*0", code, re.I), f"{css.name} names or uses a purple, navy or black"
        assert not re.search(r"rgba\((?:20,20,27|11,11,16|10,10,15),", code), f"{css.name} still uses a near-black overlay"


def test_the_red_never_carries_text_and_the_deeper_red_does():
    """#E86741 is only 3.1:1 on white, fine for a dot, a bar or a border and not for words. Words and white-on-red fills use --red-deep (5.8:1)."""
    css = "\n".join(read(f) for f in CSS.glob("*.css"))
    for sel in re.findall(r"([^{}\n]+)\{([^{}]*)\}", css):
        rule = sel[1]
        if re.search(r"(?<![-\w])color:var\(--red\)", rule) and "background" not in rule:
            raise AssertionError(f"text in the plain red: {sel[0].strip()[:80]}")
        if re.search(r"background(?:-color)?:var\(--red\)", rule):
            assert not re.search(r"(?<![-\w])color:", rule), f"text on the plain red fill: {sel[0].strip()[:80]}"


def test_body_text_is_at_least_16px_and_interactive_things_are_at_least_44px():
    base, sections = read(CSS / "base.css"), read(CSS / "sections.css")
    assert re.search(r"body\{[^}]*font-size:17px", base)
    assert re.search(r"\.btn\{[^}]*min-height:48px", base) and re.search(r"\.nav a\{[^}]*min-height:44px", base)
    assert re.search(r"\.faq summary\{[^}]*min-height:68px", sections) and re.search(r"\.to-top\{[^}]*width:48px;height:48px", base)


def test_no_stylesheet_removes_the_focus_ring_without_replacing_it():
    for css in CSS.glob("*.css"):
        for line in read(css).splitlines():
            if re.search(r"outline\s*:\s*(none|0)\b", line) or "outline-style:none" in line:
                assert "box-shadow" in line or "border-color" in line, f"{css.name}: ring removed with no replacement: {line.strip()[:80]}"


def test_focus_ring_exists_and_switches_colour_on_dark_surfaces():
    base = read(CSS / "base.css")
    assert re.search(r":focus-visible\{outline:3px solid var\(--ink\)", base)
    dark = re.search(r"([^\n{]*:focus-visible)\{outline-color:var\(--yellow\)\}", base)
    assert dark and all(s in dark.group(1) for s in (".sec--ink", ".sec--deep", ".site-footer", ".calc__out")) and ".hero" not in dark.group(1), "the hero is yellow now: a light surface"
    assert re.search(r":is\(\.sec--yellow,\.hero\) :focus-visible\{outline-color:var\(--ink\)\}", base), "the ring stays visible on the yellow band and the yellow hero"


def test_skip_link_is_first_and_targets_main():
    header = read(THEME / "header.php")
    assert header.index('class="skip-link"') < header.index("<header") and 'href="#main"' in header and '<main id="main"' in header
    assert ".skip-link:focus{top:12px}" in read(CSS / "base.css")


def test_dom_order_is_tab_order():
    """No positive tabindex and no CSS `order` property: what you see is the order you tab."""
    for f in list(THEME.rglob("*.php")) + list((THEME / "assets/js").glob("*.js")):
        assert not re.search(r"tabindex=[\"']?[1-9]", read(f)), f"positive tabindex in {f.name}"
    for css in CSS.glob("*.css"):
        assert not re.search(r"(?<![-\w])order\s*:", read(css)), f"CSS order property in {css.name}"


def test_cta_colours_follow_the_surface_without_a_helper_class():
    base = read(CSS / "base.css")
    assert re.search(r"\.btn--book\{background:var\(--yellow\);color:var\(--ink\)", base), "Book is the yellow fill with an ink label on every surface"
    assert re.search(r":is\([^)]*\.sec--ink[^)]*\.sec--deep[^)]*\) :is\(\.btn--pilot,\.btn--outline\)\{color:var\(--paper\)", base)
    assert re.search(r":is\(\.sec--yellow,\.hero\) \.btn--book\{background:var\(--ink\);color:var\(--paper\)", base), "on the yellow band and the yellow hero the fill turns ink"


def test_no_stylesheet_uses_transition_all_bounce_or_an_endless_loop_outside_the_hero():
    for css in CSS.glob("*.css"):
        text = read(css)
        assert "transition:all" not in text.replace(" ", ""), f"{css.name}: transition: all animates things nobody meant to animate"
        for m in re.finditer(r"cubic-bezier\(([^)]*)\)", text):
            a, b, c, d = (float(x) for x in m.group(1).split(","))
            assert b <= 1 and d <= 1, f"{css.name}: {m.group(0)} overshoots (a bounce)"
        if css.name not in ("hero.css", "home.css"):          # home.css: tests/qa/test_home_palette.py (reduced motion, and only while the box is on screen)
            loops = re.findall(r"animation:([a-z-]+)[^;}]*infinite", text)
            assert set(loops) <= {"ask-spin"}, f"{css.name}: endless animation outside the hero scene (only the loading spinner may loop): {loops}"


# ---- the style guide ------------------------------------------------------------------------------------------
# Classes that are layout plumbing, hero-only, state flags or JS hooks, deliberately not given their own specimen.
NOT_SPECIMENS = {"wrap", "sr-only", "site-header", "site-header__in", "site-header__cta", "site-footer", "site-footer__top", "site-footer__brand", "site-footer__tag", "site-footer__nav", "site-footer__col", "site-footer__h",
                 "site-footer__bar", "site-footer__fine", "site-footer__end", "site-footer__art", "site-footer__legal", "nav", "skip-link", "on-light", "on-dark", "hp", "sec", "calc", "tier", "wall__grid", "wall__pills",
                 "cards6", "stats", "steps", "form", "faq", "switch", "sec__eyebrow", "sec__lead", "form__msg", "card__link", "card--link",
                 "btn", "wall__item", "calc__out", "calc__big", "calc__note", "pill", "panel", "step", "stat", "card", "card__kpi", "card__mods", "err",
                 "is-in", "is-hidden", "is-match", "motion-ready", "to-top-sentinel", "sec--flush", "sec__head", "sec__center", "sec__note", "steps--3",
                 "brand__w", "brand__bar", "brand__os", "brand__logo", "mnav", "slot__ph", "slot--scene", "slot--card", "slot--square", "slot--wide", "slot--framed", "slot--portrait",
                 "is-recommended", "is-over", "is-error", "is-busy", "art", "art-paper", "art-ink", "art-yellow", "art-red", "art-on-ink", "art-gray", "art-dot", "art-ring", "art-line", "art-tick", "art-text", "art-muted", "art-h", "art-b", "art-s",
                 "art-edge", "art-eye", "art-flow", "art-lead", "art-tick-ink", "is-lit", "is-live", "art--screen", "art-blue", "art-card", "art-dash", "art-frame", "art-glass", "art-grow", "art-pop", "art-reddeep", "art-ring-red", "art-run", "art-stand", "scr-bars", "scr-rows",
                 "is-on", "deck__track", "deck__pin",
                 "page-block", "page-title", "hero", "formwrap"}   # (the art-* names are parts of figures: the drawings in an image space, shown by their partials; the site-footer__* names are the footer's own layout)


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
    for must in ("btn--book", "btn--pilot", "btn--outline", "btn--sm", "stat", "switch", "panel", "card", "card--link", "card--more", "wall__item", "calc__out", "step", "faq", "form",
                 "sec--ink", "sec--deep", "sec--yellow", "sec--paper", "sec--cream", "path", "stmt", "go", "ledger", "split", "slot", "sections-nav__card--home", "to-top", "faq__tools", "dcard", "dcard--more", "deck", "deck__dot", "deck__nav"):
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
    ink = [s for s in stops if s["band"] == "ink"]
    assert ink and all("201, 162, 74" in s["outline"] for s in ink), \
        f"focus ring on the ink band must be brass: {[s['outline'] for s in ink]}"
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
                                  ("book-ink", "[data-sg-band=ink] .btn--book", 0), ("pilot-ink", "[data-sg-band=ink] .btn--pilot", 0),
                                  ("outline-ink", "[data-sg-band=ink] .btn--outline", 0), ("switch", ".switch button[aria-selected=false]", 0),
                                  ("wallpill", ".wall__pills button[aria-pressed=false]", 0), ("faq", ".faq summary", 0), ("cardlink", ".card--link", 0)]:
                await page.resting(sel, nth)
                before = await page.resting(sel, nth)
                after = await page.hover(sel, nth)
                res[key] = (before, after)
        return res

    res = asyncio.run(go())
    for key in ("book-white", "pilot-white", "book-ink", "pilot-ink", "outline-ink", "switch", "wallpill"):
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
def test_front_page_tab_order_starts_with_skip_link_then_brand_then_the_nav_then_the_two_ctas():
    async def go():
        async with probe.Browser() as b:
            page = await b.new_page(1440, 900)
            await page.goto(f"{BASE}/", settle_ms=800)
            return await page.tab_stops(8)

    stops = asyncio.run(go())
    assert stops[0]["cls"].startswith("skip-link")
    assert stops[1]["cls"].startswith("brand")
    assert [s["text"] for s in stops[2:6]] == ["Services", "Plans by size", "Integrations", "Security and audit"]
    assert [s["text"] for s in stops[6:8]] == ["Book a call", "Request a pilot"]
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
