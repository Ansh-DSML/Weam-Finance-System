"""
FILE: tests/qa/test_home_palette.py
DOES: Guards the home page's own world, the footer's: that it reaches the home page and no other, that the footer is left exactly as it was (a picture on its own, nothing printed on it), that no surface has a gradient, that every
      line is the footer's divider colour, that every text and fill pair reads (4.5 to 1 or better, measured from the real token values), that no endless motion runs for a visitor who asks for none or while its box is off screen,
      and that the hero's dot field, the serif marquee, the closing box and the back-to-top ring are what they are meant to be.
HOLDS: Offline checks only (files and arithmetic). The palette is the footer card's black, the red ring and the blue rings of its picture (tokens.css, --ft-*); assets/css/home.css points the theme's own token names at it
      under body.home. How the page looks, and whether the motion feels right, is for a person to judge.
"""
import re

from qa_helpers import ROOT, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"


def strip(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def tokens() -> str:
    return read(CSS / "tokens.css")


def tok(name: str) -> str:
    return re.search(rf"--{name}:(#[0-9A-Fa-f]{{6}})", tokens()).group(1).upper()


def rgb(hex_colour: str) -> tuple[int, int, int]:
    return tuple(int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))


def lum(c) -> float:
    lin = [v / 255 / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def home_css() -> str:
    return re.sub(r"url\(\"data:[^\"]*\"\)", "url()", strip(read(CSS / "home.css")))


def top_level(selector: str) -> list[str]:
    """Split a selector list on the commas that are not inside :is( ) or another bracket."""
    out, depth, cur = [], 0, ""
    for ch in selector:
        depth += ch in "(["
        depth -= ch in ")]"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return [*out, cur.strip()]


def home_rules():
    """(selector, body) of every innermost rule of home.css; the steps of a @keyframes ("from", "to", "40%") are not selectors and are left out."""
    rules = [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", home_css())]
    return [(s, b) for s, b in rules if s not in ("from", "to") and not s.endswith("%") and not s.startswith("@keyframes")]


def media_blocks(css: str, header: str) -> list[str]:
    """The text inside every '@media (...)' block whose header starts with this text, found by matching braces."""
    out, i = [], 0
    while (i := css.find("@media " + header, i)) != -1:
        j = css.index("{", i)
        depth, k = 1, j + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        out.append(css[j + 1:k - 1])
        i = k
    return out


# ---- scope: the home page and nothing else, and not the footer -----------------------------------------------------------------------------------------
def test_home_css_and_js_load_on_the_front_page_only_and_after_glass_css():
    src = read(THEME / "inc/enqueue.php")
    assert src.count("wp_enqueue_style('weam-home'") == 1 and src.count("wp_enqueue_script('weam-home'") == 1, "one enqueue each, nowhere else"
    block = re.search(r"if \(is_front_page\(\)\) \{[^}]*css/home\.css[^}]*js/home\.js[^}]*\}", src)
    assert block, "both are enqueued inside one is_front_page() check"
    assert "'weam-glass'" in block.group(0) and "'weam-hero'" in block.group(0), "the stylesheet loads after glass.css and hero.css so it wins every tie"
    assert "'weam-motion'" in block.group(0), "the script loads after motion.js (it adds to the back-to-top button that motion.js shows and hides)"
    for page in list(THEME.rglob("*.php")) + list((THEME / "assets/js").glob("*.js")):
        if page.name != "enqueue.php":
            code = strip(read(page))                                                      # a header comment may name its own file
            assert "css/home.css" not in code and "js/home.js" not in code, f"{page.name} names a home asset"


def test_every_selector_in_home_css_starts_with_home_so_no_other_page_can_change():
    for sel, body in home_rules():
        if sel.startswith(("@property", "@font-face")):
            continue
        for one in top_level(sel):
            assert re.match(r"(?:\.(?:is-lite|motion-ready) )?(?:body)?\.home\b|:root:has\(body\.home\)", one), f"not scoped to the home page: {one[:80]}"
    assert re.search(r"if \(!document\.body\.classList\.contains\('home'\)\) return;", read(THEME / "assets/js/home.js")), "and the script does nothing on any other page"


def test_the_footer_is_left_exactly_as_it_was_a_picture_on_its_own():
    css = strip(read(CSS / "home.css"))
    assert ".site-footer" not in css and "footer-trails" not in css, "home.css writes no footer rule at all"
    assert not re.search(r"--foot(?:-[a-z]+)?\s*:", css), "and sets none of the footer's own tokens"
    assert re.search(r"--foot:#0D0D0D;", tokens()) and re.search(r"--foot-head:#FFFFFF;", tokens()), "the footer's tokens are what they were"
    php = read(THEME / "footer.php")
    assert "site-footer__stage" not in php and "section-final-cta" not in php and "get_template_part" not in php, "nothing is printed on the footer's picture, and there is no wrapper round it"
    assert php.count("is_front_page()") == 1, "the only is_front_page() in the footer is the Sections tile that marks Home as the current page (as it always was)"
    js = read(THEME / "assets/js/home.js")
    assert "site-footer" not in js and "--ig" not in js, "and the script does not touch it either"


def test_home_css_names_colours_only_through_tokens():
    css = re.sub(r"url\(\"data:[^\"]*\"\)", "", strip(read(CSS / "home.css")))
    assert not re.findall(r"#[0-9A-Fa-f]{3,8}\b", css), "a hex colour in home.css: every colour is a token in tokens.css"
    for name in ("yellow", "ink", "blue", "cream", "muted", "card"):
        m = re.search(rf"body\.home\{{[^}}]*?--{name}:([^;]+);", css, re.S)
        assert m and m.group(1).strip().startswith("var(--"), f"--{name} is pointed at a palette token"
    assert "ft-" not in "".join(re.findall(r"@media[^{]*\{", css)), "palette tokens are names, not media conditions"


# ---- flat: no gradient on any surface, one line colour -----------------------------------------------------------------------------------------------------
def test_no_surface_has_a_gradient_and_the_only_ring_of_colours_is_the_back_to_top_button():
    css = home_css()
    assert "radial-gradient" not in css and "repeating-" not in css, "no glow, no wash"
    for m in re.finditer(r"linear-gradient\(((?:[^()]|\([^()]*\))*)\)", css):
        assert re.fullmatch(r"(var\(--[\w-]+\)),\s*\1", m.group(1).strip()), f"a gradient that is not a flat fill (the underline trick): linear-gradient({m.group(1)[:60]})"
    conic = [(s, b) for s, b in home_rules() if "conic-gradient" in b]
    assert len(conic) == 1 and ".to-top" in conic[0][0], "the one multi-colour ring is the back-to-top button's (the footer picture's light, filling as the page is read)"
    assert "grain" not in re.sub(r"--grain(?:-lit)?:none", "", css), "no grain on the home page"
    assert "-webkit-text-stroke" not in css, "no outlined type: the contours of a variable font show through"
    assert "box-shadow:var(--lg-edge)" not in css and "backdrop-filter:blur" not in css.replace(" ", ""), "no glass bodies added: the header keeps the glass it already had and nothing else gains one"


def test_every_line_on_the_home_page_is_the_footers_divider_colour():
    for sel, body in home_rules():
        for m in re.finditer(r"(?<![-\w])(?:border(?:-(?:top|bottom|left|right))?|outline):\s*1px[^;]*", body):
            assert re.fullmatch(r"[\w-]+:\s*1px solid var\(--foot-line\)", m.group(0).strip()), f"{sel}: a 1 px line that is not the footer's divider: {m.group(0)}"


# ---- the palette reads ---------------------------------------------------------------------------------------------------------------------------------
def test_text_reads_on_the_black_and_on_the_raised_card():
    black, raised = rgb(tok("foot")), rgb(tok("ft-raised"))
    for name, fg, need in (("white", (255, 255, 255), 15), ("the footer grey link", rgb(tok("foot-link")), 10), ("the soft grey", rgb(tok("ft-grey")), 7.5), ("the red as text", rgb(tok("ft-red")), 4.5)):
        for ground, gname in ((black, "the black"), (raised, "the card")):
            assert ratio(fg, ground) >= need, f"{name} on {gname}: {ratio(fg, ground):.2f}:1"


def test_the_red_carries_ink_as_a_fill_and_the_slabs_carry_white():
    black, white = rgb(tok("foot")), (255, 255, 255)
    assert ratio(black, rgb(tok("ft-red"))) >= 4.5 and ratio(black, rgb(tok("ft-red-hot"))) >= 4.5, "ink on the red fill and on its hover"
    for name in ("ft-slab-red", "ft-blue-ring", "ft-blue-deep", "ft-red-deep"):
        assert ratio(white, rgb(tok(name))) >= 4.5, f"white on {name}: {ratio(white, rgb(tok(name))):.2f}:1"
    for name in ("ft-blue-ring", "ft-blue-deep"):
        assert ratio(rgb(tok("ft-blue-pale")), rgb(tok(name))) >= 4.5, f"the small text on {name}"
    assert ratio(black, rgb(tok("ft-page"))) >= 15 and ratio(rgb(tok("ft-page")), rgb(tok("ft-blue-ring"))) >= 4.5, "the white postcard's ink and the page white on the blue slab"


def test_the_white_things_on_the_black_keep_their_own_dark_text():
    white, page = (255, 255, 255), rgb(tok("ft-page"))
    for ground in (white, page, rgb(tok("ft-mist"))):
        assert ratio(rgb(tok("ft-muted")), ground) >= 5.5, f"muted text inside a white thing on {ground}"
        assert ratio(rgb(tok("foot")), ground) >= 15
    assert ratio(rgb(tok("ft-red-deep")), white) >= 5 and ratio(rgb(tok("ft-red-deep")), rgb(tok("ft-red-wash"))) >= 4.5, "the gap row inside the statement"
    css = home_css()
    assert re.search(r"\.home :is\(\.stmt,\.tool,\.screen\)\{--ink:var\(--foot\)", css), "the statement, the logo tiles and the screens read dark text on their white"


def test_the_back_to_top_button_is_a_black_disc_whose_ring_fills_as_the_page_is_read():
    rule = next(body for sel, body in home_rules() if sel == ".home .to-top,.home .to-top:hover")
    w = int(re.search(r"width:(\d+)px", rule).group(1))
    h = int(re.search(r"height:(\d+)px", rule).group(1))
    assert w == h and w >= 48, "a round target of at least 48 px"
    assert "border-radius:50%" in rule and "var(--foot)" in rule and "color:var(--white)" in rule, "a black disc with a white arrow"
    ring = re.search(r"conic-gradient\(([^;]*?)\) border-box", rule).group(1)
    for colour in ("--ft-red", "--white", "--ft-blue", "--foot-line"):
        assert f"var({colour})" in ring, f"the ring carries {colour}"
    assert ring.count("var(--p)") >= 3, "its colours stop at the share of the page that has been read (--p)"
    assert ratio((255, 255, 255), rgb(tok("foot"))) >= 15, "the arrow on the disc"
    js = read(THEME / "assets/js/home.js")
    assert "--p" in js and "is-complete" in js, "the script writes the share read and the complete state"
    assert any(sel == ".home .to-top.is-complete" for sel, _ in home_rules()), "at the end the ring glows"
    assert any(sel == ".home .to-top.is-hidden" for sel, _ in home_rules()), "the hidden state keeps its own, shorter transition (the script hides the button near the top)"
    foot = read(THEME / "footer.php")
    assert 'href="#top"' in foot and "data-to-top" in foot, "still a plain link to #top that works without script"


# ---- motion: allowed, but never for a visitor who asks for none, and never off screen ----------------------------------------------------------------------
def test_no_motion_runs_for_a_visitor_who_asks_for_none_and_nothing_loops_while_off_screen():
    css = home_css()
    assert "infinite" not in css and "animation-iteration-count" not in css, "no endless CSS animation on the home page: the loops are the script's, and the script stops them"
    js = read(THEME / "assets/js/home.js")
    assert "prefers-reduced-motion: reduce" in js and "setInterval" not in js and "<script" not in js
    for needle in ("if (marquee && !reduce", "still = reduce ||", "IntersectionObserver", "doc.hidden", "if (!seen) { going = false; return; }", "if (!(visible && !doc.hidden)) { drawing = false; return; }"):
        assert needle in js, f"home.js: {needle}"
    assert "is-lite" in js, "and a page that cannot hold 24 frames a second gets the still grid"
    assert js.count("requestAnimationFrame") <= 2 and "raf(step)" in js and "raf(tick)" in js, "two loops only (the marquee, the dot field), each started by an observer and stopped by one"


def test_nothing_in_the_home_motion_bounces_or_animates_layout():
    css = home_css()
    assert "@keyframes" in css, "the one-time moves (the rules drawing, the headlines printing) are keyframes or transitions"
    for m in re.finditer(r"@keyframes ([\w-]+)\{(.*?)\}\s*(?=\.|@|$)", css, re.S):
        assert not re.search(r"(?<![-\w])(?:width|height|top|left|right|bottom|margin|padding)\s*:", m.group(2)), f"{m.group(1)} animates layout"
    for m in re.finditer(r"cubic-bezier\(([^)]*)\)", css):
        a, b, c, d = (float(x) for x in m.group(1).split(","))
        assert b <= 1 and d <= 1, "no overshoot"


# ---- the hero rings, the closing section, the marquee -------------------------------------------------------------------------------------------------------
def test_the_hero_background_is_a_quiet_field_of_dots_that_lights_under_the_pointer():
    php = read(THEME / "template-parts/hero-connect.php")
    assert php.count("<canvas") == 1 and "hero__rings" not in php and 'aria-hidden="true"' in php[php.index("<canvas"):php.index("</canvas>")], "one canvas, hidden from screen readers, and no ring drawing behind the hero any more"
    css = home_css()
    field = next(body for sel, body in home_rules() if sel == ".home .hero__field")
    assert "position:absolute" in field and "pointer-events:none" in field and "z-index:0" in field, "behind everything, never catching a click"
    assert "hero__rings" not in css and ".ring" not in css, "the concentric rings are gone"
    js = read(THEME / "assets/js/home.js")
    for needle in ("var SP = 34", "'--ft-red'", "'--ft-blue'", "pointermove", "pointerleave", "weam:connect-click", "e.pointerType === 'touch'"):
        assert needle in js, f"home.js: {needle}"
    assert "rgba(255,255,255,0.14)" in js, "the resting dot is white at 14 percent: a surface, not a picture"
    assert ratio((255, 255, 255), rgb(tok("foot"))) >= 15 and ratio(rgb(tok("foot-fine")), rgb(tok("foot"))) >= 10, "the headline and the sentence read on the black the dots sit on"


def test_the_closing_section_is_one_flat_red_slab_with_white_type_right_after_the_marquee():
    css = home_css()
    slab = next(body for sel, body in home_rules() if sel == ".home #start")
    assert "background:var(--ft-slab-red)" in slab and "color:var(--white)" in slab and "--yellow:var(--white)" in slab, "the red ring as one flat slab; the accent turns white on it"
    assert ".home #start .btn--book{background:var(--white)" in css and "color:var(--foot)" in css, "the main button is white with black text on the red"
    section = read(THEME / "template-parts/section-final-cta.php")
    assert 'id="start"' in section and "data-slab" in section and "weam_ctas('final')" in section and "<h2>Find the royalty you are not seeing.</h2>" in section, "the id the plan pages link to, the slab landing, and the same two calls to action"
    front = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", read(THEME / "front-page.php"))
    assert front[-2:] == ["section-marquee", "section-final-cta"], "the marquee is the drum roll, the closing box is what it leads to, then the Sections tiles and the footer"


def test_the_marquee_says_the_four_promises_of_the_hero_in_a_headline_serif_and_is_moved_by_script():
    marquee = read(THEME / "template-parts/section-marquee.php")
    hero = read(THEME / "template-parts/hero-connect.php")
    promises = re.findall(r"'([^']+)'", re.search(r"\$promises = \[([^\]]*)\]", marquee).group(1))
    facts = re.findall(r"<li>([^<]+)</li>", hero[hero.index('<ul class="hero__facts">'):hero.index("</ul>", hero.index('<ul class="hero__facts">'))])
    assert promises == facts and len(promises) == 4, "the marquee reuses the hero's four lines, word for word"
    assert marquee.count("$half(); $half();") == 2, "each row prints the list twice so the loop has no gap"
    assert marquee.count('aria-hidden="true"') == 2 and 'class="sr-only"' in marquee, "the repeated rows are hidden from screen readers, which hear the four once"
    assert "data-marquee" in marquee and "data-live" not in marquee
    css = home_css()
    item = next(body for sel, body in home_rules() if sel == ".home .marquee__item")
    assert "var(--font-editorial)" in item and "font:400" in item, "set in the editorial serif at regular weight"
    assert "'Newsreader Display'" in next(body for sel, body in home_rules() if sel == "body.home"), "Newsreader at its display size, with Georgia behind it"
    assert any(sel == ".home .marquee__row--italic .marquee__item" for sel, _ in home_rules()) and any(sel == ".home .marquee__row--roman .marquee__item" for sel, _ in home_rules()), "one row upright, one italic"
    assert "animation" not in "".join(b for s_, b in home_rules() if "marquee" in s_), "no CSS animation: the script moves it by time, so a slow frame never makes it jump"
    js = read(THEME / "assets/js/home.js")
    for needle in ("var BASE = 84", "dt", "r.dir", "translate3d", "doc.fonts.ready", "vel * 0.28"):
        assert needle in js, f"home.js: {needle}"
    assert "a.playbackRate" not in js, "it does not depend on a CSS animation having started"


# ---- the other pages ---------------------------------------------------------------------------------------------------------------------------------------------
def test_the_pages_that_were_not_asked_for_keep_the_owners_six_colours():
    """The owner asked for the home page only: the shared tokens (:root) are still yellow, brown and cream, so the plan pages, the platform pages and the inner pages look as they did."""
    t = tokens()
    root = re.search(r":root\{(.*?)\n\}", t, re.S).group(1)
    for name, value in (("yellow", "#FFC90C"), ("ink", "#362C14"), ("cream", "#FFF8E1"), ("blue", "#B9E0FA"), ("red", "#E86741"), ("paper", "#F9FBFC")):
        assert re.search(rf"--{name}:{value}", root), f"--{name} on :root is still {value}"
    assert re.search(r"--sh:54 44 20;--rim:254 222 101;", t), "and the shadows and glass rims on :root are still brown and pale yellow"
