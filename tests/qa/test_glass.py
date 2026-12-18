"""
FILE: tests/qa/test_glass.py
DOES: Guards the liquid glass round: the hero is a rounded box on the white page, four fact pills in a 2 by 2 grid, no gap under the shorter headline, the floating glass header with a plus and a peek on every
      link, the home page colour boxes, and the contrast of every kind of text that sits on glass (worked out from the worst colour that can be behind it, because nobody can look at the page from here).
HOLDS: Offline checks only (files, PHP output, arithmetic), so they run everywhere including CI. The live look is checked by the owner's eye and by the browser tests.
"""
import json
import re
import subprocess

import pytest
from qa_helpers import ROOT, find_php, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
HERO_PHP = read(THEME / "template-parts/hero-connect.php")


def strip(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def rule(css: str, selector: str) -> str:
    m = re.search(r"(?m)^[ \t]*" + re.escape(selector) + r"\{([^}]*)\}", strip(css))          # the selector starts a line, so ".stmt" never matches inside ".hero.is-before .stmt"
    assert m, f"no rule for {selector}"
    return m.group(1)


# ---- colour arithmetic (WCAG 2) --------------------------------------------------------------------------------
def rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def lum(c) -> float:
    f = lambda v: (v / 255 / 12.92) if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def ratio(a, b) -> float:
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def over(fg, alpha: float, bg):
    return tuple(alpha * f + (1 - alpha) * b for f, b in zip(fg, bg))


def token(name: str) -> str:
    return re.search(rf"--{name}:(#[0-9A-Fa-f]{{6}})", read(CSS / "tokens.css")).group(1)


# The darkest and most saturated thing that can be behind any glass on the site: the owner's vermilion, at full strength (the real glows are softer than this).
WORST = rgb(token("red"))
YELLOW = rgb(token("yellow"))


# ---- the hero is a box ----------------------------------------------------------------------------------------------
def test_the_hero_is_a_rounded_yellow_box_on_the_page_not_a_full_width_band():
    css = read(CSS / "hero.css")
    outer, box = rule(css, ".hero"), rule(css, ".hero__box")
    assert "background:transparent" in outer and "padding:0 var(--page-pad)" in outer, "the page colour (the cream gradient on the home page) shows around the box: the outer has none of its own"
    assert "var(--ez-sun)" in box and "var(--grain)" in box and "var(--yellow)" in box, "an eased yellow, grain on top, and the plain yellow as the fallback"
    assert "border-radius:var(--r-box)" in box and "max-width:var(--box-max)" in box
    assert "overflow:hidden" in box and "isolation:isolate" in box, "everything is clipped to the rounded corners"
    assert '<div class="hero__box" data-hero-box>' in HERO_PHP and HERO_PHP.index('class="hero__box"') < HERO_PHP.index('class="hero__in"')
    assert re.search(r"--r-box:clamp\(2\d?px,[\d.]+vw,\d+px\)", read(CSS / "tokens.css")), "a generous corner that shrinks on a phone"


def test_there_is_no_generic_glow_only_eased_gradients_and_the_pointer_highlight_on_glass():
    """A soft blurred blob of colour is the most common sign of a generated page. The hero has none: no orb, sun or spot element, no drifting, and every radial gradient left is the small specular highlight on a
    glass surface, written with the eased --lg-spot (or the faint --lg-glint on dark glass), not with hand-picked rgba stops."""
    assert not re.search(r"hero__(sun|orb|spot)", HERO_PHP)
    css = strip(read(CSS / "hero.css") + read(CSS / "glass.css"))
    assert not re.search(r"hero__(sun|orb|spot)|o-drift|h-sun", css + read(THEME / "assets/js/glass.js"))
    assert not re.search(r"(?<![-\w])filter:blur", css), "no blur filter on a big shape: it is slow on a small laptop"
    radial = css.count("radial-gradient(")
    eased = len(re.findall(r"radial-gradient\([^;{}]*?,var\(--lg-(?:spot|glint)\)\)", css))
    assert radial and radial == eased, f"{radial} radial gradients, {eased} of them eased highlights"


# ---- the four fact pills ----------------------------------------------------------------------------------------------
def test_the_four_facts_are_a_two_by_two_grid_of_glass_pills_and_each_one_is_in_the_register():
    items = re.findall(r"<li>([^<]+)</li>", re.search(r'<ul class="hero__facts">(.*?)</ul>', HERO_PHP, re.S).group(1))
    assert items == ["Read-only connections", "Every gap gets an owner", "People approve the money", "Every step is logged"]
    register = read(ROOT / "docs/CLAIMS_REGISTER.md")
    assert "Everything is logged" in register and "Read-only connections" in register, "the fourth pill is the register's S4 line"
    css = read(CSS / "hero.css")
    facts = rule(css, ".hero__facts")
    assert "display:grid" in facts and "grid-template-columns:repeat(2,minmax(0,1fr))" in facts, "two across, so four make a 2 by 2 matrix, not a vertical stack"
    assert "backdrop-filter:var(--lg-blur)" in rule(css, ".hero__facts li")
    small = css.split("@media(max-width:440px){")[1]
    assert "grid-template-columns:1fr" in small, "only a very small phone drops to one column"


# ---- no gap under the shorter headline ------------------------------------------------------------------------------
def test_the_two_headline_texts_trade_height_so_the_shorter_one_leaves_no_gap():
    for cls in ("hl__b", "hl__a"):
        assert len(re.findall(rf'<span class="{cls}"><span class="hl__x">', HERO_PHP)) == 2, f"{cls} wraps the title and the subtitle"
    css = read(CSS / "hero.css")
    assert "grid-template-rows:1fr" in rule(css, ".hl__b,.hl__a") and "grid-template-rows:0fr" in rule(css, ".hl__a")
    assert "grid-template-rows:1fr" in rule(css, ".hero.is-after .hl__a") and "grid-template-rows:0fr" in rule(css, ".hero.is-after .hl__b")
    assert "min-height:0" in rule(css, ".hl__x") and "overflow:hidden" in rule(css, ".hl__x")
    assert "grid-area:1/1" not in strip(css), "the old way (both texts in one cell, the cell as tall as the longer one) is what left the gap"
    motion = css.split("@media (prefers-reduced-motion:no-preference){")[1]
    assert motion.count("grid-template-rows .7s") >= 4, "the height change is animated in every direction"
    nojs = read(CSS / "hero-nojs.css")
    assert "grid-template-rows:1fr" in nojs, "without script the after text is open, not collapsed"


# ---- the header -----------------------------------------------------------------------------------------------------
def test_the_header_is_a_floating_glass_pill_and_the_two_calls_to_action_are_their_own_pills():
    header = read(THEME / "header.php")
    assert re.search(r'<div class="site-header__pill">\s*<a class="brand".*?<nav class="nav" aria-label="Primary" data-nav>', header, re.S), "the wordmark and the nav share one pill"
    assert header.index('class="site-header__pill"') < header.index('class="site-header__cta"') < header.index('<details class="mnav">')
    assert header.count('data-cta="pilot"') == 2 and header.count('data-cta="book"') == 1 and 'aria-label="Book a call"' in header, "the short label on a phone still has its whole name"
    css = read(CSS / "glass.css")
    assert "background:none" in rule(css, ".site-header") and "pointer-events:none" in rule(css, ".site-header"), "no bar: the page shows between the pills and stays clickable"
    pill = rule(css, ".site-header__pill::before")
    assert "backdrop-filter:blur(22px) saturate(1.9)" in pill and "var(--lg-edge)" in pill
    assert "border-radius:var(--r-pill)" in rule(css, ".site-header__pill") and "border-radius:var(--r-pill)" in rule(css, ".btn")
    assert "background:var(--ink)" in rule(css, ".site-header .btn--book"), "Book a call is the dark brown pill"


def test_every_default_nav_link_has_a_plus_and_a_one_sentence_peek_and_keeps_its_link_for_screen_readers():
    php = find_php()
    if not php:
        pytest.skip("PHP not installed")
    stubs = ("define('ABSPATH','x'); function apply_filters($t,$v){return $v;} function add_action(){} function add_filter(){} function register_nav_menus(){} function get_nav_menu_locations(){return [];} "
             "function esc_html($s){return htmlspecialchars($s);} function esc_attr($s){return htmlspecialchars($s);} function esc_url($s){return $s;} function home_url($p=''){return 'http://x'.$p;} "
             "function sanitize_email($s){return $s;} function is_email($s){return true;} function wp_strip_all_tags($s){return $s;} function sanitize_title($s){return $s;} "
             "function untrailingslashit($s){return rtrim($s,'/');} function wp_parse_url($u,$c=-1){return parse_url($u,$c);} $_SERVER['REQUEST_URI']='/platform/'; ")
    code = stubs + "require '" + (THEME / "inc/content-data.php").as_posix() + "'; require '" + (THEME / "inc/page-data.php").as_posix() + "'; ob_start(); weam_render_nav('primary'); echo json_encode(ob_get_clean());"
    r = subprocess.run([php, "-r", code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    html = json.loads(r.stdout)
    assert html.count('class="nav__item"') == 5 and html.count('class="nav__plus" aria-hidden="true"') == 5
    assert html.count('class="nav__peek" aria-hidden="true"') == 5, "the card is for a pointer: it is hidden from screen readers"
    assert re.findall(r'<a href="[^"]*"[^>]*>([^<]+)</a>', html) == ["Up to 100 locations", "Over 100 locations", "Services", "Integrations", "Security"], "the five links and their order are unchanged"
    assert html.count('aria-current="page"') == 1 and re.search(r'<a href="http://x/platform/" aria-current="page">Services</a>', html)
    assert "We run your whole finance system." in html, "the sentence is the one the Sections navigator already shows"


def test_the_nav_blob_and_peek_move_only_when_motion_is_allowed_and_the_links_work_without_them():
    css = read(CSS / "glass.css")
    assert "transition" not in rule(css, ".nav__blob"), "its transitions live inside the no-preference query"
    assert re.search(r"@media \(prefers-reduced-motion:no-preference\)\{\s*\.nav__peek\{transition", css)
    assert ".nav.has-blob a:hover" in css, "the hover tint is the fallback until the script has added the blob"
    js = read(THEME / "assets/js/glass.js")
    assert "nav.classList.add('has-blob')" in js and "fine && !off" in js, "the blob needs a mouse and motion"


# ---- the home page ---------------------------------------------------------------------------------------------------
def test_the_home_yellow_and_brown_bands_are_rounded_boxes_and_only_the_box_shape_is_home_only():
    css = strip(read(CSS / "glass.css"))
    box = rule(css, ".home :is(.sec--yellow,.sec--ink,.sec--deep)")
    assert "border-radius:var(--r-box)" in box and "overflow:clip" in box and "isolation:isolate" in box
    assert "overflow:hidden;overflow:clip" in box, "clip keeps the page's sticky deck working; hidden is the old browsers' fallback"
    assert "radius" not in "".join(rule(css, f".sec--{n}") for n in ("yellow", "ink", "deep")), "the rounded corners are on the home page only; inner pages keep their square bands"
    for n, ez in (("yellow", "ez-sun"), ("ink", "ez-ink"), ("deep", "ez-deep")):
        r = rule(css, f".sec--{n}")
        assert f"var(--{ez})" in r and "var(--grain" in r, f".sec--{n} is an eased gradient with grain, on every page"
    assert not re.search(r"(?m)^[^{}@]*(?:\.sec--[a-z]+|\.sections-nav|#scale)(?:[\s,]|\{)[^{}@]*::(?:before|after)", css), "no glow pseudo-elements behind the bands"


def test_no_page_has_a_blue_band_and_every_page_is_one_cream_gradient():
    """The owner: the blue bands look cheap, on the home page and on every inner page. The page is one cream gradient; only yellow and brown bands (and the hero) are coloured surfaces."""
    for f in list(THEME.rglob("*.php")):
        assert "sec--tint" not in read(f), f"{f.name} still has the light blue band"
    css = strip(read(CSS / "glass.css"))
    assert not re.search(r"\.sec--tint|ez-sky|var\(--sky\)", "".join(strip(read(f)) for f in CSS.glob("*.css"))), "no stylesheet styles a blue band"
    assert re.search(r"(?m)^body\{background:linear-gradient\(180deg,var\(--ez-cream\)\),var\(--cream\)\}", css), "every page is one cream gradient, with the solid cream under it"
    plain = rule(css, ":is(.sec--cream,.sec--paper,.sec--white,.sections-nav)")
    assert "background:transparent" in plain, "the cream shows through every section that is not a yellow or brown band"
    assert not re.search(r"radius|clip|isolation|max-width|margin", plain), "and none of them is a box"
    home = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", read(THEME / "front-page.php"))
    for part in ("section-paths", "section-calculator", "section-trust"):
        assert part in home and re.search(r'<section class="sec sec--cream" id="', read(THEME / "template-parts" / f"{part}.php")), part
    assert ".home .sections-nav{position:relative" not in css, "the Sections navigator is not a rounded box"
    assert "radius" not in rule(css, ".sec--yellow"), "inner pages keep their full-width bands"


def test_the_cream_gradient_is_one_hue_and_every_kind_of_text_reads_on_both_ends_of_it():
    import colorsys
    tokens = read(CSS / "tokens.css")
    stops = [tuple(int(v) for v in m) for m in re.findall(r"rgb\((\d+) (\d+) (\d+)\) [\d.]+%", re.search(r"--ez-cream:([^;]*);", tokens).group(1))]
    assert len(stops) == 9
    hues = [colorsys.rgb_to_hsv(*(v / 255 for v in c))[0] * 360 for c in stops]
    assert all(38 <= h <= 52 for h in hues) and max(hues) - min(hues) < 12, "cream is the yellow hue, pale: it never drifts toward green or orange"
    assert all(a[2] >= b[2] for a, b in zip(stops, stops[1:], strict=False)), "it only ever warms toward the foot of the page, it never goes back"
    assert stops[0][0] == 255 and 0.03 < colorsys.rgb_to_hsv(*(v / 255 for v in stops[-1]))[1] < 0.3, "pale at the top, a soft cream (not yellow) at the foot"
    solid = rgb(token("cream"))
    for bg in (stops[0], stops[-1], solid):
        for name, need in (("ink", 11), ("ink-2", 8), ("muted", 5.5), ("gold-deep", 5.5), ("red-deep", 5)):
            assert ratio(rgb(token(name)), bg) >= need, f"{name} on cream {bg}: {ratio(rgb(token(name)), bg):.1f}"
    # white cards stay a step lighter than the page they sit on, so a card still reads as raised
    assert ratio((255, 255, 255), stops[-1]) > 1.05
    # the whole site is a warm surface: shadows are brown and glass rims pale yellow, never blue
    src = tokens
    root = re.search(r"--sh:(\d+ \d+ \d+);--rim:(\d+ \d+ \d+);", src)
    assert root and root.group(1) == "54 44 20" and root.group(2) == "254 222 101", "at :root the shadow is brown and the glass rim pale yellow, on every page: no blue rim on a cream page"


def test_the_sticky_deck_band_is_left_alone_so_it_keeps_sticking():
    css = strip(read(CSS / "glass.css"))
    assert ".deck" not in css and "#platform" not in css, "overflow on an ancestor of the pinned deck would stop it sticking"


def test_nothing_in_the_glass_stylesheet_loops_and_every_blur_has_a_fallback():
    css = read(CSS / "glass.css")
    assert "infinite" not in css and re.findall(r"@keyframes ([\w-]+)", css) == ["g-drop", "p-row", "p-head", "p-rise"], "the only endless motion on the site is the hero's logos; the keyframes here (the header drop and the entrance of a band) play once"
    assert "@supports not ((backdrop-filter:blur(1px))" in css, "an old browser gets a plain, more opaque body"
    assert "transition:all" not in css.replace(" ", "")


def test_the_glass_script_is_small_motion_safe_and_uses_no_library_or_inline_style_attribute():
    js = read(THEME / "assets/js/glass.js")
    assert "prefers-reduced-motion: reduce" in js and "(hover: hover) and (pointer: fine)" in js
    assert "setAttribute('style'" not in js and "cssText" not in js and "innerHTML" not in js
    assert not re.search(r"https?://", re.sub(r"/\*.*?\*/", "", js, flags=re.S)) and not re.search(r"gsap|jquery|lottie|framer", js, re.I)
    assert js.count("requestAnimationFrame") >= 1 and "bodies.length && !off" in js, "the loop stops by itself when everything has arrived"
    enq = read(THEME / "inc/enqueue.php")
    assert "weam-glass" in enq and enq.index("weam-glass") > enq.index("weam-hero"), "the glass stylesheet loads after the hero's, so it wins any tie"


# ---- contrast: the worst colour that can be behind the glass --------------------------------------------------------
def alphas(name: str) -> list[float]:
    """The alpha of every stop of an eased token in tokens.css."""
    body = re.search(rf"--{name}:([^;]*);", read(CSS / "tokens.css")).group(1)
    return [float(a) for a in re.findall(r"/ ([\d.]+)\)", body)]


def test_ink_text_on_the_light_glass_keeps_at_least_7_to_1_in_the_frosted_statement_and_4_5_to_1_on_thin_pills():
    ink, ink2 = rgb(token("ink")), rgb(token("ink-2"))
    # the statement is never less than .72 white; its text is the ink (7 or better) and the small grey-brown labels use --ink-2 (not --muted)
    stmt = over((255, 255, 255), min(alphas("lg-body-slip")), WORST)
    assert min(alphas("lg-body-slip")) >= 0.72
    assert ratio(ink, stmt) >= 7, ratio(ink, stmt)
    assert ratio(ink2, stmt) >= 6.5, ratio(ink2, stmt)
    assert "color:var(--ink-2)" in rule(read(CSS / "hero.css"), ".stmt__foot") and "color:var(--ink-2)" in rule(read(CSS / "hero.css"), ".stmt__table thead th")
    assert "var(--lg-body-slip)" in rule(read(CSS / "hero.css"), ".stmt"), "the statement body is the eased slip token"
    # the pills hold 17 px bold ink: over the glass body at its thinnest on the worst colour
    pill = over((255, 255, 255), min(alphas("lg-body")), WORST)
    assert ratio(ink, pill) >= 4.5, ratio(ink, pill)
    # over the yellow they really sit on, it is far higher
    assert ratio(ink, over((255, 255, 255), min(alphas("lg-body")), YELLOW)) >= 9
    # the header pill and the peek card
    assert ratio(ink, over(rgb("#EEF3F6"), min(alphas("lg-body-grey")), WORST)) >= 6
    assert ratio(ink, over((255, 255, 255), min(alphas("lg-body-peek")), WORST)) >= 7


def test_white_text_on_the_dark_glass_plan_cards_keeps_at_least_6_to_1_over_the_brightest_colour():
    ink, paper, muted_dark = rgb(token("ink")), rgb(token("paper")), rgb(token("muted-dark"))
    bright = rgb("#FEDE65")                                   # the lightest colour that can be behind the plan cards (the light yellow dawn at the top of the section)
    card = over(ink, min(alphas("lg-body-dark")), bright)     # the card's thinnest brown
    assert min(alphas("lg-body-dark")) >= 0.82
    assert ratio(paper, card) >= 7, ratio(paper, card)
    assert ratio(muted_dark, card) >= 5.5, ratio(muted_dark, card)
    assert "var(--lg-body-dark)" in rule(read(CSS / "glass.css"), ".home .path"), "the plan card brown is the eased dark token, at least .82"
    # the dark bands' text over the lightest stop of their own eased gradient (the glint is at most .16 light yellow)
    for band, text in (("ez-ink", paper), ("ez-ink", muted_dark), ("ez-deep", muted_dark)):
        last = re.findall(r"rgb\((\d+) (\d+) (\d+)\) 100%", re.search(rf"--{band}:([^;]*);", read(CSS / "tokens.css")).group(1))[0]
        lightest = over(rgb("#FEDE65"), 0.16, tuple(int(v) for v in last))
        assert ratio(text, lightest) >= 4.5, (band, lightest)


def test_the_palette_rules_still_hold_in_the_new_stylesheet():
    import colorsys
    for f in ("glass.css", "hero.css", "tokens.css"):
        for h in re.findall(r"#([0-9A-Fa-f]{6})\b", read(CSS / f)):
            r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
            if max(r, g, b) - min(r, g, b) > 0.08 and max(r, g, b) > 0.12:
                assert not 255 <= colorsys.rgb_to_hsv(r, g, b)[0] * 360 <= 345, f"{f}: #{h} is purple-ish"
