"""
FILE: tests/qa/test_finish.py
DOES: Guards the finishing round: the things that make a generated site look generated and that the owner asked to be gone. Eased gradients with grain and no glow, shadows tinted to their surface, one hue per colour, no hairlines
      around things, concentric corners, the type floor and slashed zeros in code, svh for full-screen heights, nothing scrolling sideways, the focus ring, one-line buttons, words for status, a headline-first load, groups that
      fade as one, a 24 frames a second guard, a left edge, the share tags and the share picture.
HOLDS: Offline checks only (files and arithmetic), so they run everywhere including CI. The tests that need to be looked at (does it read as designed?) are the owner's eye: nobody has been able to open this page in a browser from here.
"""
import colorsys
import importlib.util
import re
import struct

from qa_helpers import ROOT, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
SHEETS = [p for p in sorted(CSS.glob("*.css")) if p.name != "style-guide.css"]      # the style guide is an editors-only draft page: it has its own swatches and rings


def strip(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def all_css() -> str:
    return "\n".join(strip(read(p)) for p in SHEETS)


def rules(css: str):
    """(selector, body) for every innermost rule, however deeply it sits in @media or @supports."""
    return [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]


def first(css: str, selector: str) -> str:
    """The body of the first rule whose selector is exactly this (a selector can come back inside a media query with other properties)."""
    for sel, body in rules(css):
        if sel == selector:
            return body
    raise AssertionError(f"no rule for {selector}")


def tokens_src() -> str:
    return read(CSS / "tokens.css")


def hue_of(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return h * 360, s, v


# ---- eased gradients --------------------------------------------------------------------------------------------
def test_the_eased_gradient_tokens_are_exactly_what_the_generator_writes():
    spec = importlib.util.spec_from_file_location("ease_gradients", ROOT / "scripts/ease_gradients.py")
    eg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(eg)
    src = tokens_src()
    block = src[src.index(eg.BEGIN):src.index(eg.END) + len(eg.END)]
    assert block == eg.render(), "tokens.css is out of date: run python scripts/ease_gradients.py and paste the block between the markers"
    assert eg.ease(0) == 0 and eg.ease(1) == 1 and abs(eg.ease(0.5) - 0.5) < 1e-9 and eg.ease(0.1) < 0.1 and eg.ease(0.9) > 0.9, "smoothstep: slow at both ends"
    for name, kind, args in eg.TOKENS:
        stops = re.search(rf"--{name}:([^;]*);", src).group(1).split("%,")
        assert len(stops) == eg.STEPS, f"--{name} has {len(stops)} stops"


def test_every_linear_gradient_is_eased_or_a_flat_fill_never_a_straight_two_colour_ramp():
    css = all_css()
    for m in re.finditer(r"linear-gradient\(((?:[^()]|\([^()]*\))*)\)", css):
        args = m.group(1).strip()
        flat = re.fullmatch(r"var\((--[\w-]+)\),\s*var\(\1\)", args)                      # the underline trick: one colour, no ramp
        eased = re.fullmatch(r"\d+deg,\s*var\(--(?:ez|fz|lg|wz|ft)-[\w-]+\)", args)           # an eased stop list from tokens.css (the --ft-* ones are the home page's footer palette)
        assert flat or eased, f"a straight gradient (the eye finds its start and its end): linear-gradient({args[:80]})"
    for m in re.finditer(r"radial-gradient\(((?:[^()]|\([^()]*\))*)\)", css):
        assert re.search(r"var\(--(?:lg-(?:spot|glint)|ft-[\w-]+)\)$", m.group(1).strip()), f"a hand-picked radial gradient: {m.group(1)[:80]}"   # a glow or a spot is always an eased fade from tokens.css


def test_grain_is_a_small_data_image_in_the_owners_brown_and_sits_on_every_big_gradient():
    src = tokens_src()
    for name, rgb in (("grain", (54, 44, 20)), ("grain-lit", (255, 237, 191))):
        tok = re.search(rf"--{name}:url\(\"data:image/svg\+xml,([^\"]+)\"\) 0 0/180px 180px;", src)
        assert tok, f"--{name} is one 180 px tile"
        assert "feTurbulence" in tok.group(1) and "stitchTiles" in tok.group(1) and len(tok.group(1)) < 800
        m = re.search(r"values='0 0 0 0 ([\d.]+) 0 0 0 0 ([\d.]+) 0 0 0 0 ([\d.]+)", tok.group(1))
        r, g, b = (round(float(v) * 255) for v in m.groups())
        h, s, _ = hue_of(r, g, b)
        assert 38 <= h <= 52 and s > 0.2, f"--{name} is a warm tint, not gray ({r},{g},{b})"
    csp = read(ROOT / "wordpress/wp-content/mu-plugins/weam-security.php") if (ROOT / "wordpress/wp-content/mu-plugins/weam-security.php").exists() else ""
    sec = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-security.php")
    assert re.search(r"img-src[^;']*'self'[^;]*data:", sec + csp), "the grain is a data: image, which the CSP must allow for images"
    glass, hero, sections = (strip(read(CSS / f)) for f in ("glass.css", "hero.css", "sections.css"))
    for sel in (".sec--yellow", ".sec--ink", ".sec--deep"):
        assert "var(--grain" in dict(rules(glass))[sel], sel
    assert "var(--grain)" in first(hero, ".hero__box") and "var(--grain)" in first(hero, ".stmt")
    assert "var(--grain)" in first(sections, ".slot__ph")


def test_the_generic_glow_is_gone_everywhere():
    for f in list(CSS.glob("*.css")) + list((THEME / "assets/js").glob("*.js")) + list(THEME.rglob("*.php")):
        code = strip(read(f)) if f.suffix == ".css" else read(f)
        assert not re.search(r"hero__(sun|orb|spot)|o-drift|--o1|--o2|--par\b", code), f"{f.name} still has a glow"
    assert "filter:blur" not in re.sub(r"backdrop-filter:blur", "", all_css()), "no blurred blobs"


# ---- shadows ----------------------------------------------------------------------------------------------------------
def test_every_shadow_is_tinted_to_its_surface_and_none_is_gray_or_black():
    css = all_css()
    for sel, body in rules(css):
        for m in re.finditer(r"(?<![-\w])box-shadow:([^;]*)", body):
            val = m.group(1)
            assert not re.search(r"rgba\(|#(?:000|111|222|333|444|555)\b|rgb\(0[ ,]+0[ ,]+0", val), f"{sel}: a gray or black shadow: {val[:80]}"
            for c in re.findall(r"rgb\(([^)]*)\)", val):
                assert c.startswith(("var(--sh", "var(--rim", "255 255 255", "255 201 12")), f"{sel}: shadow colour {c} is not a surface tint"
            for h in re.findall(r"#[0-9A-Fa-f]{3,6}\b", val):
                assert h.lower() in ("#fff", "#ffffff"), f"{sel}: {h}"
    src = tokens_src()
    sh = re.findall(r"^([^{}\n]+)\{[^}]*--sh:", src, re.M)
    redeclared = re.search(r"^(:root,[^{]+)\{\s*--lg-edge", src, re.M).group(1).split(",")
    assert sorted({s.strip() for s in redeclared if s.strip() != ":root"}) == sorted({s.strip() for line in sh for s in line.split(",") if s.strip() != ":root"}), \
        "every surface that sets --sh must also redeclare the tokens built from it (and the other way round)"


def test_the_shadow_and_rim_colours_keep_the_hue_of_their_surface():
    src = tokens_src()
    surfaces = {"yellow": (38, 52), "blue": (195, 215), "red": (5, 20), "ink": (36, 52)}
    for sel, key in ((".sec--yellow,", "yellow"), (".dcard--blue{", "blue"), (".dcard--red{", "red"), (".sec--ink,", "ink")):
        line = next(ln for ln in src.splitlines() if ln.startswith(sel))
        sh = re.search(r"--sh:(\d+) (\d+) (\d+)", line)
        rim = re.search(r"--rim:(\d+) (\d+) (\d+)", line)
        lo, hi = surfaces[key]
        for name, m in (("--sh", sh), ("--rim", rim)):
            h, s, _ = hue_of(*(int(v) for v in m.groups()))
            assert lo <= h <= hi and s > 0.25, f"{key} surface {name} is hue {h:.0f}, saturation {s:.2f}"


# ---- one hue per colour -------------------------------------------------------------------------------------------------
def test_every_colour_in_every_stylesheet_stays_in_the_hue_of_one_of_the_owners_colours():
    """Yellow and brown (38 to 52), red (0 to 20), light blue and the blue rings of the footer picture (195 to 230). A colour with no real saturation is a neutral (the blue-whites, the greys, the black and the white).
    A gradient that ran from yellow to blue would pass through a green: none does, and nothing sits between 255 and 345 (purple, magenta). The red and blue rings are the home page's footer palette (--ft-* in tokens.css)."""
    families = ((36, 52), (0, 20), (195, 230))
    found = []
    for p in list(CSS.glob("*.css")):
        css = strip(read(p))
        css = re.sub(r"url\(\"data:[^\"]*\"\)", "", css)
        for h in re.findall(r"#([0-9A-Fa-f]{6})\b", css):
            found.append((p.name, tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))))
        for m in re.finditer(r"rgba?\((\d+)[ ,]+(\d+)[ ,]+(\d+)", css):
            found.append((p.name, tuple(int(v) for v in m.groups())))
        for m in re.finditer(r"--(?:sh|rim):(\d+) (\d+) (\d+)", css):
            found.append((p.name, tuple(int(v) for v in m.groups())))
    assert len(found) > 100
    for name, rgb in found:
        h, s, v = hue_of(*rgb)
        if s < 0.12 or v < 0.1:
            continue
        assert any(lo <= h <= hi for lo, hi in families), f"{name}: rgb{rgb} has hue {h:.0f}, outside yellow, brown, red and blue"


def test_a_gradient_never_runs_between_two_hues():
    src = tokens_src()
    for name in ("ez-sun", "ez-cream", "ez-ink", "ez-deep"):
        hues = []
        for r, g, b in re.findall(r"rgb\((\d+) (\d+) (\d+)\) [\d.]+%", re.search(rf"--{name}:([^;]*);", src).group(1)):
            hues.append(hue_of(int(r), int(g), int(b))[0])
        assert max(hues) - min(hues) < 12, f"--{name} drifts from hue {min(hues):.0f} to {max(hues):.0f}"


# ---- hairlines ------------------------------------------------------------------------------------------------------------
def test_no_hairline_borders_except_where_they_carry_meaning():
    allowed = (".compare th", ".sandbox__table th", ".faq details", ".faq__group details", ".stmt__table th", ".site-footer__bar")          # the rows of a table, the dividers of a list of questions, and the one divider in the footer (the owner's reference picture has it: near-black on black)
    # the home page is black like the footer and separates a card from the page the way the footer separates its links from its small print: one hairline in the footer's own divider colour (test_home_palette.py checks that every line in home.css is that colour)
    no_home = lambda: "\n".join(strip(read(p)) for p in SHEETS if p.name != "home.css")   # noqa: E731
    for sel, body in rules(no_home()):
        for m in re.finditer(r"(?<![-\w])(?:border(?:-(?:top|bottom|left|right))?|outline):\s*1px[^;]*", body):
            assert any(sel.startswith(a) for a in allowed), f"a 1 px line around or between things: {sel}{{{m.group(0)}}}"
    for sel, body in rules(no_home()):
        assert not re.search(r"box-shadow:[^;]*0 0 0 1px", body), f"a 1 px ring made of a shadow: {sel}"
    base, sections = strip(read(CSS / "base.css")), strip(read(CSS / "sections.css"))
    assert "border-bottom:1px solid var(--gray)}" not in dict(rules(base)).get(".site-header", "") and "border-top" not in dict(rules(base))[".sections-nav"]
    for card in (".calc__in", ".panel", ".ask__a", ".scroll", ".sandbox__scroll", ".sandbox__csv"):
        body = dict(rules(sections))[card]
        assert "border:" not in body and "var(--shadow-card)" in body, f"{card} is separated by a tinted shadow, not a line"


# ---- concentric corners ----------------------------------------------------------------------------------------------------
def concentric(o: float, g: float, f: float) -> float:
    """The same arithmetic as the CSS: floor at half the outer radius, eased toward the piece's own full radius as the gap passes that floor."""
    t = min(1.0, max(0.0, (g - o / 2) / (o / 2)))
    k = t * t * (3 - 2 * t)
    b = max(o - g, o / 2)
    return max(o / 2, b + (f - b) * k)


def test_concentric_radius_follows_outer_minus_border_minus_padding_with_a_floor_and_an_easing():
    assert concentric(30, 8, 22) == 22                                           # a close gap: exactly outer minus gap
    assert concentric(56, 10, 30) == 46
    assert concentric(56, 28, 30) == 28 and concentric(56, 56, 30) == 30        # at the floor, then eased up to the piece's own radius once the edges are a full radius apart
    for o in (12, 22, 30, 56):
        prev = None
        for g in range(0, 121):
            r = concentric(o, g, o * 0.4)
            assert r >= o / 2 - 1e-9, f"below half the outer radius: o={o} g={g} r={r}"
            if g <= o / 2:
                assert abs(r - (o - g)) < 1e-9 or r == o / 2, "while the edges are close the corner is exactly concentric"
            if prev is not None and g > o / 2:
                assert abs(r - prev) <= abs(o * 0.4 - o / 2) * 0.35 + 1e-9, "the easing is gradual: no jump"
            prev = r
    assert abs(concentric(22, 200, 16) - 16) < 1e-9 or concentric(22, 200, 16) == 11, "far apart: the piece's own radius (never under the floor)"


def test_every_nested_pair_states_its_numbers_and_the_css_formula_matches_the_arithmetic():
    glass = strip(read(CSS / "glass.css"))
    pairs = [(sel, dict(re.findall(r"--cr-(o|g|f):([\d.]+)", body))) for sel, body in rules(glass) if re.search(r"--cr-o:[\d.]", body)]
    assert len(pairs) >= 5
    for sel, v in pairs:
        o, g, f = float(v["o"]), float(v["g"]), float(v["f"])
        assert o > 0 and g >= 0 and f > 0, sel
        assert concentric(o, g, f) >= o / 2, sel
    got = {sel: concentric(float(v["o"]), float(v["g"]), float(v["f"])) for sel, v in pairs}
    assert got[".site-header .nav>a,.nav__item,.nav__blob"] == 22, "a 44 px link 8 px inside a 30 px pill is a pill"
    assert got[".switch button"] == 6.5, "1.5 px border and 4 px padding inside 12 px"
    assert 14.5 <= got[".hero__facts li::before"] <= 14.6, "the 28 px tick disc in the fact pill stays a circle"
    formula = [b for s, b in rules(glass) if s.startswith(".site-header .nav>a,.nav__item,.nav__blob,.nav__item>a")][0]
    assert "--cr-t:clamp(0,(var(--cr-g) - var(--cr-o) / 2) / (var(--cr-o) / 2),1)" in formula
    assert "--cr-k:calc(var(--cr-t) * var(--cr-t) * (3 - 2 * var(--cr-t)))" in formula
    assert "--cr-b:max(var(--cr-o) - var(--cr-g),var(--cr-o) / 2)" in formula
    assert "border-radius:calc(max(var(--cr-o) / 2,var(--cr-b) + (var(--cr-f) - var(--cr-b)) * var(--cr-k)) * 1px)" in formula
    assert "@supports (width:calc(clamp(" in glass, "a browser that cannot do the maths keeps the plain pill radius"


# ---- type ----------------------------------------------------------------------------------------------------------------------
def test_nothing_is_thin_body_is_450_and_small_text_is_500():
    css = all_css()
    assert "--fw-body:450;--fw-small:500" in tokens_src() and "font-weight:var(--fw-body)" in dict(rules(strip(read(CSS / "base.css"))))["body"]
    assert not re.search(r"font-weight:\s*[123]\d\d\b|font:\s*[123]\d\d\s", css), "nothing lighter than 400"
    for sel, body in rules(css):
        m = re.search(r"(?<![-\w])font:\s*(\d{3})\s+(\d+(?:\.\d+)?)px", body)
        if m and "var(--font-serif)" not in body:
            assert int(m.group(1)) >= 450, f"{sel}: weight {m.group(1)}"
            if float(m.group(2)) < 16:
                assert int(m.group(1)) >= 500, f"{sel}: small text at weight {m.group(1)}"
        m = re.search(r"(?<![-\w])font:\s*(\d+(?:\.\d+)?)px", body)
        assert not m, f"{sel}: a font shorthand with no weight resets it to 400"
    floor = [b for s, b in rules(strip(read(CSS / "glass.css"))) if s.startswith(":where(small,figcaption")][0]
    assert "font-weight:var(--fw-small)" in floor


def test_code_has_a_monospace_face_with_a_slashed_zero_and_the_site_uses_code_for_field_names():
    glass = strip(read(CSS / "glass.css"))
    code = dict(rules(glass))["code,kbd,samp,pre,.mono"]
    assert "var(--font-mono)" in code and "slashed-zero" in code and '"zero" 1' in code
    assert re.search(r"--font-mono:[^;]*monospace;", tokens_src())
    assert "<code>unit</code>" in read(THEME / "single-weam_module.php")


# ---- full screen, sideways, focus, wrap ----------------------------------------------------------------------------------------
def test_every_full_screen_height_has_an_svh_line_after_its_vh_line():
    for p in SHEETS:
        for sel, body in rules(strip(read(p))):
            if re.search(r"\d(?:vh)\b", body):
                assert re.search(r"\d(?:svh)\b", body), f"{p.name}: {sel} uses vh and has no svh line"
                for prop in set(re.findall(r"([\w-]+):[^;]*\d(?:vh)\b", body)):
                    last_vh = max(m.start() for m in re.finditer(rf"{re.escape(prop)}:[^;]*\dvh\b", body))
                    last_svh = max(m.start() for m in re.finditer(rf"{re.escape(prop)}:[^;]*\dsvh\b", body))
                    assert last_svh > last_vh, f"{p.name}: {sel} {prop}: the svh line must come after the vh line (the later one wins where it is understood)"


def test_nothing_scrolls_sideways():
    glass = strip(read(CSS / "glass.css"))
    assert "overflow-x:clip" in dict(rules(glass))["html"] and "overflow-x:clip" in dict(rules(glass))["body"]
    assert "100vw" not in all_css(), "100vw is wider than the page by a scrollbar: use 100%"
    for sel, body in rules(all_css()):
        m = re.search(r"(?<![-\w])min-width:(\d+)px", body)
        if m and int(m.group(1)) > 320:
            assert "scroll" in sel or sel.startswith((".tool", ".nav__peek", ".compare")), f"{sel}: a fixed min-width of {m.group(1)}px can push the page sideways"
    assert dict(rules(glass))[".compare,.demo,.matrix"].strip() == "min-width:0"


def test_the_focus_ring_is_kept_and_no_stylesheet_takes_it_away():
    base = strip(read(CSS / "base.css"))
    assert re.search(r":focus-visible\{outline:3px solid var\(--ink\);outline-offset:3px\}", base)
    for sel, body in rules(all_css()):
        if re.search(r"(?<![-\w])outline:\s*(?:none|0)\b|outline-width:\s*0", body):
            assert False, f"{sel} removes the focus outline"
    glass = all_css()
    assert "outline" not in "".join(b for s, b in rules(strip(read(CSS / "glass.css"))) if "focus" in s), "the glass layer never restyles the ring"


def test_button_labels_stay_on_one_line_and_wrap_evenly_on_a_very_narrow_phone():
    glass = strip(read(CSS / "glass.css"))
    assert "white-space:nowrap" in dict(rules(glass))[".btn"]
    narrow = glass.split("@media(max-width:420px){")[1]
    assert "white-space:normal" in narrow and "text-wrap:balance" in narrow and ".btn,.connect,.consent__btn" in narrow


def test_the_main_call_to_action_is_the_biggest_thing_you_can_press():
    glass = strip(read(CSS / "glass.css"))
    base = strip(read(CSS / "base.css"))
    assert re.search(r"\.btn\{[^}]*min-height:48px", base), "the base button stays at the 48 px minimum"
    book = first(glass, ".btn--book:not(.btn--sm)")
    hero = first(glass, ".hero__cta .btn--book,.ctas .btn--book")
    pilot = first(glass, ".btn--pilot:not(.btn--sm)")
    px = lambda b, p: int(re.search(rf"{p}:(\d+)px", b).group(1))  # noqa: E731
    assert px(hero, "min-height") > px(book, "min-height") > px(pilot, "min-height") > 48, "hero 64, book 58, pilot 56, base 48"
    assert px(book, "font-size") >= 18 and ".btn--book:not(.btn--sm)::after" in glass, "bigger type and an arrow"


# ---- words, not only colour ------------------------------------------------------------------------------------------------------
def test_a_problem_is_said_in_words_as_well_as_shown_in_red():
    glass = strip(read(CSS / "glass.css"))
    sel = ".sandbox__summary.is-error::before,.ask__status.is-error::before,.form__msg.err::before"
    assert 'content:"Problem: "' in dict(rules(glass))[sel]
    assert "Error: " in read(CSS / "sections.css"), "field errors already carry the word"
    php = read(THEME / "template-parts/hero-connect.php")
    assert "'Gap found' : 'Matched'" in php, "the red chip says what it is"


# ---- the load order, groups, frame rate ------------------------------------------------------------------------------------------
def test_the_page_loads_box_then_a_held_beat_then_the_headline_then_the_rest():
    css = read(CSS / "hero.css")
    motion = css.split("@media (prefers-reduced-motion:no-preference){")[1]
    def anim(sel):
        m = re.search(rf"(?m)^\s*{re.escape(sel)}\{{animation:([\w-]+) ([\d.]+)s [^;]*?(?:([\d.]+)s)? backwards", motion)
        return m
    box = re.search(r"\.hero__box\{animation:l-box ([\d.]+)s var\(--ease-out\) backwards\}", motion)
    head = re.search(r"\.hero h1\{animation:l-head ([\d.]+)s var\(--ease-out\) ([\d.]+)s backwards\}", motion)
    assert box and head
    assert float(head.group(2)) >= 0.5, "a held beat: the box is in and nothing else is, before the headline lands"
    assert float(head.group(1)) >= 1.0 and float(head.group(1)) > float(box.group(1)), "the headline is the slowest, longest move on the page"
    start = float(head.group(2))
    for sel in (".hero__sub", ".hero__cta .btn", ".stage"):
        m = re.search(rf"{re.escape(sel)}\{{animation:l-rise ([\d.]+)s var\(--ease-out\) ([\d.]+)s backwards\}}", motion)
        assert m and float(m.group(2)) >= start + 0.6, f"{sel} waits for the headline"
    assert re.search(r"\.hero__facts li\{animation:l-rise [\d.]+s var\(--ease-out\) calc\(1\.75s \+ var\(--n,0\) \* \.09s\) backwards\}", motion), "the four facts come one after another"
    assert "both" not in "".join(re.findall(r"\.hero(?:__box|\s+h1|__sub|__cta \.btn|__facts li)[^{]*\{animation:[^}]*\}", motion)), "a backwards fill only: nothing stays hidden or moved once it has played"
    for name in ("l-box", "l-head", "l-rise"):
        kf = re.search(rf"@keyframes {name}\{{(.*?)\}}\}}", motion, re.S).group(1)
        assert not re.search(r"\b(?:width|height|top|left|right|bottom|margin|padding)\s*:", kf), f"{name} moves only compositor properties"
    glass = read(CSS / "glass.css")
    assert "@keyframes g-drop{from{translate:0 -22px;scale:.97}to{translate:0 0;scale:1}}" in glass and "opacity" not in re.search(r"@keyframes g-drop\{(.*?)\}\}", glass).group(1), "the header drops in without fading (a fading parent takes the glass's blur away)"


def test_groups_fade_as_one_and_the_peek_card_is_one_isolated_element():
    hero = read(CSS / "hero.css")
    assert ".tools{isolation:isolate}" in hero and "@keyframes g-out{from{opacity:1}to{opacity:0}}" in hero
    assert "isolation:isolate" in first(strip(read(CSS / "glass.css")), ".nav__peek")


def test_the_frame_rate_guard_measures_the_median_frame_and_switches_to_a_lite_mode_at_24_fps():
    js = read(THEME / "assets/js/glass.js")
    assert "1000 / 24" in js and "classList.add('is-lite')" in js and "deltas.length >> 1" in js, "the median frame time against 1/24 s"
    assert "ts - prev < 500" in js and "document.hidden" in js, "a stalled or hidden tab is not a slow page"
    assert "localStorage" not in js and "sessionStorage" not in js, "nothing is stored"
    glass, hero = strip(read(CSS / "glass.css")), strip(read(CSS / "hero.css"))
    assert "backdrop-filter:none!important" in dict(rules(glass))[".is-lite *"]
    assert ".is-lite .hero.is-before:not(.is-back) .tool{animation:none!important}" in hero
    assert "backdrop-filter" not in dict(rules(hero))[".tool"], "seven moving pieces are not re-blurred every frame"
    kf = "".join(re.findall(r"@keyframes [\w-]+\{.*?\}\}", hero, re.S))
    assert not re.search(r"\b(?:width|height|top|left|margin|padding|box-shadow|filter|backdrop-filter|border)\b\s*:", kf), "keyframes move only transform, opacity and friends"


def test_the_statement_figures_count_up_and_the_finished_text_is_always_restored():
    js = read(THEME / "assets/js/hero.js")
    assert "function countFigures()" in js and "function settle()" in js and "f.final" in js
    assert js.count("addEventListener('click'") == 1 and "settle();" in js.split("function back()")[1], "going back puts the finished figures in place"
    assert "reduce" in js.split("function countFigures()")[1].split("}")[0], "no counting under reduced motion"
    assert "2400 + row * 250" in js and "4400" in js, "each figure starts when its row appears (the same clock as hero.css)"
    php = read(THEME / "template-parts/hero-connect.php")
    assert "esc_html($usd($r['reported']))" in php, "the finished figures are in the HTML, not made by script"


# ---- one left edge ------------------------------------------------------------------------------------------------------------------
def test_no_page_uses_the_centred_closing_band_and_the_royalty_slip_sits_square():
    for f in THEME.rglob("*.php"):
        if f.name in ("template-style-guide.php",):
            continue
        assert "sec__center" not in read(f), f"{f.name} centres a block"
    hero = strip(read(CSS / "hero.css"))
    assert "rotate(" not in dict(rules(hero))[".stmt__tag"] and ".stmt{transform:rotate" not in hero
    assert "text-align:center" not in dict(rules(strip(read(CSS / "sections.css")))).get(".pp__cta", "")


# ---- the design system is the only source of colour and shape -----------------------------------------------------------------------------------
def test_components_use_the_design_system_tokens_not_their_own_colours_or_radii():
    for p in SHEETS:
        if p.name == "tokens.css":
            continue
        css = re.sub(r"url\(\"data:[^\"]*\"\)", "", strip(read(p)))
        for h in re.findall(r"#[0-9A-Fa-f]{3,8}\b", css):
            assert h.lower() in ("#fff", "#ffffff"), f"{p.name}: {h} is a colour that is not in tokens.css"
        for sel, body in rules(css):
            for m in re.finditer(r"(?<![-\w])border-radius:([^;]*)", body):
                val = m.group(1)
                atom = r"(?:var\(--r-(?:s|m|l|pill|box)\)|50%|inherit|0|\d+(?:\.\d+)?(?:px|%)?)"
                assert re.fullmatch(rf"{atom}(?: {atom}){{0,3}}", val.replace("!important", "").strip()) or "--cr-" in val, f"{p.name}: {sel}: radius {val}"
    doc = read(ROOT / "docs/DESIGN_SYSTEM.md")
    for word in ("Concentric corners", "Hairlines are the exception", "Shadows are never gray", "One hue per colour", "Eased gradients, grain, no glow", "Liquid glass", "slashed zero", "svh", "Frame rate", "Groups fade as one"):
        assert word in doc, f"the design doc says nothing about: {word}"


# ---- share tags and picture ------------------------------------------------------------------------------------------------------------------------
def test_the_share_tags_are_complete_and_the_picture_is_the_site_not_a_flat_slab():
    seo = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-seo.php")
    paper = re.search(r"--paper:(#[0-9A-Fa-f]{6})", tokens_src()).group(1)
    assert f"THEME_COLOR = '{paper}'" in seo, "the browser bar takes the page colour"
    for needle in ('name=\\"theme-color\\"', 'name=\\"color-scheme\\" content=\\"light\\"', "'og:locale' => 'en_US'", "'og:image:type' => 'image/png'", "'twitter:image:alt' => self::IMAGE_ALT", "'og:image:alt' => self::IMAGE_ALT", "'twitter:card' => 'summary_large_image'"):
        assert needle in seo, needle
    png = (THEME / "assets/img/og-default.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", png[16:24]) == (1200, 630) and len(png) < 400_000
    assert png[25] == 3, "a palette picture (the grain is kept small by a limited palette)"
    plte = png[png.index(b"PLTE") + 4:png.index(b"PLTE") + 4 + 3 * 256]
    colours = [tuple(plte[i:i + 3]) for i in range(0, len(plte), 3)]
    assert len(set(colours)) >= 200, "a gradient with grain, not one flat colour"
    assert colours.count((255, 201, 12)) <= 1, "the old flat yellow slab is gone"
    assert (ROOT / "scripts/og_text_mask.png").exists() and "Pillow" in read(ROOT / "scripts/make_og_image.py") and "headless" not in read(ROOT / "scripts/make_og_image.py").split('"""')[1].split("Run:")[1]
