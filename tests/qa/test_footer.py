"""
FILE: tests/qa/test_footer.py
DOES: Guards for the footer the owner asked to have exactly like their reference: a black card that runs edge to edge, the brand and three columns of links on its top third, the small print under one
      divider, and under that a long-exposure picture of rings of red, white and blue light with a dollar sign of sparks in the middle.
HOLDS: Offline checks only. The markup and the order of its parts, that every colour is a token and every text grey reads on the footer black at 10 to 1 or better, that the card is shaped like the
      hero box (edge to edge on every screen, rounded on its top corners only), that the one divider is the only line, that nothing in the footer moves (the picture is a still: "motion without animation"), that the picture is
      the right size and weight and its sky is the same black as the card (read from the generator and the tokens, because Pillow is not a test dependency), and that the old chart band is gone everywhere.
      How the picture looks is for a person to judge.
"""
import re

from qa_helpers import ROOT, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
IMG = THEME / "assets/img/footer-trails.webp"


def token(name: str) -> str:
    return re.search(rf"--{name}:(#[0-9A-Fa-f]{{6}})", read(CSS / "tokens.css")).group(1).upper()


def luminance(hex_colour: str) -> float:
    channels = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def footer_rules() -> dict[str, str]:
    css = re.sub(r"/\*.*?\*/", "", read(CSS / "base.css"), flags=re.S)
    return {sel.strip(): body for sel, body in re.findall(r"(?m)^(\.site-footer[^{}\n]*)\{([^}]*)\}", css)}


def rule(selector: str) -> str:
    return footer_rules()[selector]


def webp_size(data: bytes) -> tuple[int, int]:
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP", "a WebP file"
    kind = data[12:16]
    if kind == b"VP8 ":
        return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    if kind == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    raise AssertionError(f"unexpected WebP chunk {kind!r}")


# ---- the markup ---------------------------------------------------------------------------------------------------------------
def test_the_footer_is_the_brand_three_columns_the_small_print_and_the_picture_in_that_order():
    php = read(THEME / "footer.php")
    assert php.count("<footer") == 1 and php.count("</footer>") == 1
    order = [php.index(x) for x in ('class="site-footer__top"', 'class="brand"', 'class="site-footer__tag"', 'class="site-footer__nav"', 'class="site-footer__bar"', 'class="site-footer__art"')]
    assert order == sorted(order), "brand, the sentence, the links, then the small print, then the picture"
    assert '<nav class="site-footer__nav" aria-label="Footer">' in php
    assert re.findall(r'<h3 class="site-footer__h">([^<]+)</h3>', php) == ["Services", "Your size", "Company"]
    bar = php[php.index('class="site-footer__bar"'):php.index('class="site-footer__art"')]
    assert 'data-legal="examples"' in bar and 'data-legal="trademarks"' in bar and "data-consent-open" in bar and "&copy;" in bar, "the small print, the privacy choice and the copyright sit under the divider"
    assert "weam_render_menu('footer')" in php and "<br>" not in php[php.index('<footer class="site-footer">'):], "the company column is plain links in a column, not links split by line breaks"
    assert "style=" not in php, "the content security policy allows no inline style"


def test_the_picture_is_decoration_sized_in_the_markup_lazy_and_versioned_so_a_new_one_reaches_visitors():
    php = read(THEME / "footer.php")
    img = re.search(r'<img class="site-footer__art".*?decoding="async">', php, re.S).group(0)           # (not [^>]*: the PHP in src ends with "?>")
    assert 'alt=""' in img and 'width="2400"' in img and 'height="1200"' in img and 'loading="lazy"' in img and 'decoding="async"' in img
    assert "weam_asset_ver('img/footer-trails.webp')" in img, "the file is cached for a month as immutable, so its address changes when the file does"
    assert (THEME / "assets/img/footer-trails.webp").exists()


# ---- colour ---------------------------------------------------------------------------------------------------------------------------
def test_the_footer_colours_are_tokens_and_every_grey_reads_on_the_black_at_ten_to_one():
    black = token("foot")
    assert black == "#0D0D0D", "the owner's reference: pure black #0D0D0D"
    assert token("foot-head") == "#FFFFFF" and token("foot-text") == "#FFFFFF", "titles and the sentence are white"
    for name in ("foot-head", "foot-text", "foot-fine", "foot-link", "foot-legal"):                 # the reference's greys were 8.6:1 and under; the owner asked for more contrast, so none may sit below 10:1
        assert contrast(token(name), black) >= 10.0, f"--{name} on the footer black is {contrast(token(name), black):.2f}:1"
    assert contrast(token("foot-link"), black) >= 13.0 and contrast(token("foot-fine"), black) >= 15.0, "links and the copyright line are near white"
    assert contrast(token("foot-line"), black) >= 1.35, "the divider can be seen on the black"
    rules = footer_rules()
    body = "".join(rules.values())
    assert not re.search(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(", body), "the footer's rules use the tokens, never a colour of their own"
    assert "background:var(--foot)" in rule(".site-footer")


def test_the_picture_sky_is_the_same_black_as_the_card_so_it_has_no_edge():
    script = read(ROOT / "scripts/make_footer_art.py")
    base = int(re.search(r"^BASE = (\d+)", script, re.M).group(1))
    hexed = token("foot")
    assert (base, base, base) == tuple(int(hexed[i:i + 2], 16) for i in (1, 3, 5)), "the generator paints exactly the card's black"
    assert "np.random.default_rng(seed)" in script and "seed: int = 2026" in script, "seeded: running it twice writes the same picture"


def test_the_dollar_sign_keeps_its_own_exposure_and_colours_and_the_rings_have_a_contrast_curve():
    script = read(ROOT / "scripts/make_footer_art.py")
    assert "SIGN_WHITE" not in script, "the owner found a pure white sign too bright and asked for the earlier one back: coloured sparks"
    sparks = re.search(r"^SPARKS = \[(.*?)^\]", script, re.M | re.S).group(1)
    assert len(re.findall(r"\(\(\d+, \d+, \d+\), \.\d+\)", sparks)) >= 6, "warm, white and cool sparks, like the rings"
    assert "self.sign_acc = np.zeros" in script and "self.expose(self.sign_acc)" in script and script.index("self.expose(self.sign_acc)") > script.index("** CURVE * LIFT"), "the sign is exposed on its own plate, so the rings' contrast curve cannot burn it out"
    curve, lift, saturation = (float(x) for x in re.search(r"^CURVE, LIFT, SATURATION = ([\d.]+), ([\d.]+), ([\d.]+)", script, re.M).groups())
    assert curve >= 1.15 and lift >= 1.1 and saturation >= 1.1, "darker gaps between the rings, hotter lights, deeper colours (the owner asked for more contrast)"


# ---- shape and stillness --------------------------------------------------------------------------------------------------------------------------
def test_the_card_runs_edge_to_edge_on_every_screen_with_rounded_top_corners():
    card = rule(".site-footer")
    assert re.search(r"(?<![-\w])width:100%", card) and re.search(r"(?<![-\w])margin:0(?:;|$)", card), "edge to edge: no cream strip at either side or under it (the owner's screenshot showed one)"
    assert "max-width" not in card, "no maximum width: on a 1920, 2560 or wider screen the card still reaches both edges"
    assert re.search(r"--foot-pad:clamp\(22px,4vw,(\d+)px\)", card) and int(re.search(r"--foot-pad:clamp\(22px,4vw,(\d+)px\)", card).group(1)) > 64, "the card's own padding keeps growing past the old 1440 px box"
    body = footer_rules()
    for sel in (".site-footer__tag", ".site-footer__h", ".site-footer__col a", ".site-footer__legal"):
        assert re.search(r"font:[^;}]*clamp\(\d+px,[\d.]+vw,(\d+)px\)", body[sel]), f"{sel}: its type grows with the screen instead of stopping at a phone size"
    assert "border-radius:var(--r-l) var(--r-l) 0 0" in card and "overflow:hidden" in card and "overflow:clip" in card, "the rounded corners clip the picture"
    art = rule(".site-footer__art")
    assert "aspect-ratio:2 / 1" in art and "object-fit:cover" in art and "object-position:50% 100%" in art, "the picture keeps its shape and its rings stay at the bottom"
    assert "z-index:0" in art and all("z-index:1" in b for s, b in footer_rules().items() if s.startswith((".site-footer__top", ".site-footer__bar"))), "the links stay above the picture"
    assert re.search(r"@media\(max-width:700px\)\{[^\n]*\.site-footer__art\{aspect-ratio:5 / 4", read(CSS / "base.css")), "on a phone the picture is taller, so the dollar sign and the red ring stay in view"


def test_the_one_divider_is_the_only_line_and_nothing_in_the_footer_moves():
    rules = footer_rules()
    prop = r"(?<![-\w])border(?:-(?:top|bottom|left|right))?:[^;}]*"
    lines = {s: re.findall(prop, b) for s, b in rules.items() if re.search(prop, b)}
    assert lines == {".site-footer__bar": ["border-top:1px solid var(--foot-line)"]}, lines
    css = read(CSS / "base.css")
    for sel, body in rules.items():
        assert not re.search(r"animation|transition|@keyframes", body), f"{sel}: the picture is a still and so is the card"
    assert not re.search(r"\.site-footer[^{]*\{[^}]*(?:backdrop-filter|filter:)", css), "no blur or filter: the black is the black"


def test_the_picture_is_2400_by_1200_and_light_enough_for_the_bottom_of_every_page():
    data = IMG.read_bytes()
    assert webp_size(data) == (2400, 1200), "the same numbers as the width and height in the markup"
    assert len(data) < 450 * 1024, f"{len(data) // 1024} KB: it loads on every page, lazily, but it should stay small"
    assert len(data) > 60 * 1024, "a picture of light trails with real detail, not a flat fill"


# ---- the old band is gone ----------------------------------------------------------------------------------------------------------------------------
def test_the_chart_band_that_used_to_open_the_footer_is_gone_everywhere():
    assert not (THEME / "template-parts/footer-trend.php").exists()
    for f in [*CSS.glob("*.css"), *(THEME / "assets/js").glob("*.js"), *THEME.rglob("*.php")]:
        text = read(f)
        assert not re.search(r"trend-band|trend__|footer-trend|class=\"trend\"", text), f"{f.name} still has the footer chart"
    row = next(line for line in read(ROOT / "docs/CLAIMS_REGISTER.md").splitlines() if line.startswith("| 42 |"))
    assert "Footer picture" in row and "rising" not in row, "claims row 42 describes the picture now, not a chart"
