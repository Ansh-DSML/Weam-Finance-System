"""
FILE: tests/qa/test_redesign_cards_footer.py
DOES: Guards for the third round of the redesign: the services as a deck of big postcards (three leads first, the rest behind as empty outlines), the footer band with its rising
      royalty chart, the drawings that fill the image spaces, and the removal of the word highlighting.
HOLDS: Offline checks only (PHP is run to print the partials and to test the helper; CSS and JS are read as text), so they run everywhere including CI. How the scroll feels is for a person to judge.
"""
import json
import re
import subprocess

import pytest
from qa_helpers import ROOT, find_php, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
STUBS = ("define('ABSPATH','x'); function add_action(){} function add_filter(){} function esc_html($s){return htmlspecialchars((string)$s,ENT_QUOTES);} "
         "function esc_attr($s){return htmlspecialchars((string)$s,ENT_QUOTES);} function esc_url($s){return $s;} function home_url($p=''){return $p;} ")


def php(code: str) -> str:
    exe = find_php()
    if not exe:
        pytest.skip("PHP not installed")
    r = subprocess.run([exe, "-r", STUBS + code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr[-600:]
    return r.stdout


def render(partial: str, args: str = "[]", extra: str = "") -> str:
    return php(f"{extra} $args={args}; include '{(THEME / 'template-parts' / partial).as_posix()}';")


# ---- no highlighting ------------------------------------------------------------------------------------------------
def test_no_word_is_highlighted_anywhere_the_helper_the_marks_and_the_stars_are_gone():
    """The owner: highlight perfectly or not at all. Not at all: no helper, no <mark>, no star syntax, no CSS for it."""
    for f in list(THEME.rglob("*.php")):
        src = read(f)
        assert "weam_mark" not in src, f"{f.name} still calls the highlight helper"
        assert not re.search(r"<mark\b", src), f"{f.name} prints a <mark>"
    for css in CSS.glob("*.css"):
        assert not re.search(r"(^|[,}\s])mark\s*[{,]", read(css)), f"{css.name} styles <mark>"
    data = read(THEME / "inc/content-data.php")
    block = data[data.index("function weam_default_command_cards"):data.index("/**\n * The three services that lead")]
    assert "*" not in block.replace("/**", "").replace("*/", ""), "no star syntax left in the default card text"
    assert "stars" not in read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-cpt.php"), "the editor is no longer told to put stars around words"


def test_a_star_an_editor_has_already_typed_never_shows_on_the_page():
    out = php("require '" + (THEME / "inc/content-data.php").as_posix() + "'; class WP_Post { public $ID; public $post_name; } "
              "function sanitize_title($s){return strtolower(preg_replace('/[^A-Za-z0-9]+/','-',$s));} function post_type_exists($t){return true;} "
              "function get_posts($a){ $x=new WP_Post; $x->ID=1; $x->post_name='network-radar'; return [$x]; } function get_the_title($p){return 'Network radar';} "
              "function get_post_meta($id,$k,$s){ return $k==='_weam_points' ? \"Edited *one*\\nEdited two\" : ''; } "
              "echo json_encode(weam_command_cards());")
    cards = json.loads(out)
    radar = next(c for c in cards if c["slug"] == "network-radar")
    assert radar["points"] == ["Edited one", "Edited two"], "stars from an earlier version of the editor are stripped, not shown"


# ---- the three lead services ------------------------------------------------------------------------------------------
def cards_json(posts: str = "[]") -> list[dict]:
    """weam_command_cards() with no posts (the defaults), or with module posts given as 'slug|title|menu' triples in `posts` order."""
    out = php("require '" + (THEME / "inc/content-data.php").as_posix() + "'; class WP_Post { public $ID; public $post_name; } "
              "function sanitize_title($s){return strtolower(preg_replace('/[^A-Za-z0-9]+/','-',$s));} "
              f"$P = {posts}; function post_type_exists($t){{return (bool) $GLOBALS['P'];}} "
              "function get_posts($a){ $o=[]; foreach ($GLOBALS['P'] as $i=>$s){ $x=new WP_Post; $x->ID=$i+1; $x->post_name=$s; $o[]=$x; } return $o; } "
              "function get_the_title($p){ return ucfirst(str_replace('-', ' ', $p->post_name)); } "
              "function get_post_meta($id,$k,$s){ return $k==='_weam_points' ? \"A\\nB\" : ''; } "
              "echo json_encode(weam_command_cards());")
    return json.loads(out)


def test_three_services_lead_in_the_owners_order_and_the_rest_follow():
    cards = cards_json()
    titles = [c["title"] for c in cards]
    assert titles[:3] == ["Royalty and fee engine", "Churn prediction", "Revenue forecasting"], titles
    assert len(cards) == 8 and [c["is_lead"] for c in cards] == [True] * 3 + [False] * 5
    assert [c["slug"] for c in cards][:3] == ["royalty-and-fee-engine", "churn-prediction", "revenue-forecasting"], "the royalty page address is kept"


def test_the_lead_promises_say_what_the_owner_asked_for_and_stay_inside_the_claims_rules():
    royalty, churn, forecast = (c["lead"] for c in cards_json()[:3])
    assert "royalty gaps as they happen" in royalty and "recover what is owed" in royalty, "spot gaps live, recover (what is owed, not 'everything': that would be a guarantee)"
    assert "operational signals" in churn and "reviews" in churn and "sales trend" in churn
    assert "90 days earlier" in churn and "aiming to" in churn, "90 days is a target: it says 'aiming to', and the claims register lists it"
    assert "time-series forecasting" in forecast.lower() and "revenue forecasts" in forecast
    for text in (royalty, churn, forecast):
        assert not re.search(r"\b(guarantee\w*|certified|best|trusted by|free|everything)\b|[$%]", text, re.I), text
    reg = read(ROOT / "docs/CLAIMS_REGISTER.md")
    assert "90 days" in reg and re.search(r"target, not measured", reg, re.I), "the 90-day wording is in the claims register as a target"


def test_leads_sort_first_even_when_the_editor_orders_the_posts_differently():
    cards = cards_json('["network-radar","brand-fund-vault","royalty-and-fee-engine","books-ledger-and-payables"]')
    assert [c["slug"] for c in cards] == ["royalty-and-fee-engine", "churn-prediction", "revenue-forecasting", "network-radar", "brand-fund-vault", "books-ledger-and-payables"]
    assert [c["is_lead"] for c in cards] == [True, True, True, False, False, False]
    assert cards[0]["lead"].startswith("Spot royalty gaps"), "a post-driven royalty card still carries its promise"
    cards = cards_json('["network-radar","books-ledger-and-payables"]')
    assert [c["slug"] for c in cards][:2] == ["churn-prediction", "revenue-forecasting"] and not any(c["is_lead"] for c in cards[2:]), "a deleted royalty post never breaks the list"


def test_the_deck_markup_is_nine_postcards_a_jump_nav_of_plain_dots_and_the_footnote():
    html = php("require '" + (THEME / "inc/content-data.php").as_posix() + "'; require '" + (THEME / "inc/template-tags.php").as_posix() + "'; "
               "function sanitize_title($s){return strtolower(preg_replace('/[^A-Za-z0-9]+/','-',$s));} function post_type_exists($t){return false;} "
               "include '" + (THEME / "template-parts/section-command-cards.php").as_posix() + "';")
    assert html.count("data-dcard") == 9 and html.count("deck__dot") == 9 and "dcard__no" not in html, "no numbers on the cards: the services are a set, not a sequence"
    assert not re.search(r'<button[^>]*class="deck__dot"[^>]*>[^<]+</button>', html), "the nav dots carry no numerals or plus sign: the name is in aria-label"
    assert len(re.findall(r'<button[^>]*class="deck__dot"[^>]*aria-label="[^"]+"', html)) == 9
    tones = re.findall(r'class="dcard dcard--(blue|ink|sun|red)"', html)
    assert tones == ["blue", "ink", "sun", "red", "blue"] and html.count("dcard dcard--more") == 1, "the cards after the leads each take their own palette colour, never one repeated white"
    assert html.count("dcard--lead") == 3, "the three leads are the yellow postcards"
    assert "Six services" not in html and "One team" not in html, "the old heading is gone: there are more than six now"
    assert 'data-deck' in html and "data-deck-track" in html and "data-deck-pin" in html and "data-deck-nav hidden" in html, "the nav is hidden until script switches the deck on"
    assert "<mark" not in html
    assert 'data-legal="examples"' in html and "90 days is a target" in html, "figures are examples and the 90 days is a target, and the page says so"
    assert html.count('data-pos="0"') == 1 and 'data-pos="4"' in html
    assert re.search(r'<span class="sr-only">Service 1 of 9: </span>', html), "screen readers hear the position"
    assert 'id="card-royalty-and-fee-engine"' in html, "the card anchors are kept"
    assert "Spot royalty gaps as they happen" in html and "aiming to catch it 90 days earlier" in html and "Time-series forecasting" in html
    assert "See it work" not in html and html.count("Ask about this") == 8, "with no demo address set, every card asks for a call instead of linking nowhere"


def test_cards_with_a_demo_page_link_to_it_and_the_two_new_services_ask_for_a_call():
    slugs = ["royalty-and-fee-engine", "books-ledger-and-payables", "network-radar", "unbilled-work-and-job-margin", "brand-fund-vault", "ai-cfo-assistant"]
    html = php("require '" + (THEME / "inc/content-data.php").as_posix() + "'; require '" + (THEME / "inc/template-tags.php").as_posix() + "'; class WP_Post { public $ID; public $post_name; } "
               "function sanitize_title($s){return strtolower(preg_replace('/[^A-Za-z0-9]+/','-',$s));} function post_type_exists($t){return true;} "
               f"$S = {json.dumps(slugs)}; "
               "function get_posts($a){ $o=[]; foreach ($GLOBALS['S'] as $i=>$s){ $x=new WP_Post; $x->ID=$i; $x->post_name=$s; $o[]=$x; } return $o; } "
               "function get_the_title($p){ return ucfirst(str_replace('-', ' ', $p->post_name)); } "
               "function get_post_meta($id,$k,$s){ return $k==='_weam_url' ? '/platform/'.$GLOBALS['S'][$id].'/' : ($k==='_weam_points' ? \"A\\nB\" : ''); } "
               "include '" + (THEME / "template-parts/section-command-cards.php").as_posix() + "';")
    assert html.count("See it work") == 6 and html.count("Ask about this") == 2
    assert re.search(r'href="/platform/royalty-and-fee-engine/">See it work', html)
    assert html.index("card-royalty-and-fee-engine") < html.index("card-churn-prediction") < html.index("card-revenue-forecasting") < html.index("card-books-ledger-and-payables")


def test_the_deck_is_a_plain_stack_until_script_turns_it_on():
    css = read(CSS / "sections.css")
    assert not re.search(r"(?<!\.deck\.is-on )\.dcard\[data-pos", css.replace(".deck.is-on .dcard[data-pos", "")), "position rules exist only under .deck.is-on"
    for rule in re.findall(r"^\.deck\.is-on[^{]*\{", css, re.M):
        assert rule.startswith(".deck.is-on"), rule
    sticky = [sel.strip() for sel in re.findall(r"([^{}]+)\{[^{}]*position:sticky", css) if "deck" in sel]
    assert sticky == [".deck.is-on .deck__pin"], sticky
    assert re.search(r"\.deck__nav\{display:none\}", css) and re.search(r"\.deck\.is-on \.deck__nav\{display:flex", css)
    assert "prefers-reduced-motion:reduce){.deck.is-on" in css


def test_the_cards_are_huge_and_the_ones_behind_show_only_an_outline():
    css = read(CSS / "sections.css")
    assert re.search(r"\.deck__pin\{max-width:(\d+)px", css) and int(re.search(r"\.deck__pin\{max-width:(\d+)px", css).group(1)) >= 1240, "a wide postcard"
    assert re.search(r"\.dcard__head h3\{font-size:clamp\(28px,4vw,56px\)", css) and re.search(r"\.dcard__kpi\{[^}]*clamp\(26px,3\.1vw,46px\)", css), "big type"
    assert re.search(r"\.deck\.is-on \.dcard\{[^}]*min-height:calc\(var\(--pin-h\) - ", css), "the front card fills the screen under the header"
    assert re.search(r"\.deck\.is-on \.dcard:not\(\[data-pos=\"0\"\]\)>\*\{opacity:0\}", css), "behind the front card: no heading, no number, no text, only the outline"
    assert re.search(r"\.deck\.is-on \.dcard:is\(\[data-pos=\"1\"\],\[data-pos=\"2\"\],\[data-pos=\"3\"\],\[data-pos=\"4\"\]\)\{background:var\(--paper\);box-shadow:none", css)
    for pos, limit in ((1, 20), (2, 34), (3, 46)):
        dy = int(re.search(rf'data-pos="{pos}"\]\{{z-index:\d+;transform:translateY\(-(\d+)px\)', css).group(1))
        assert 8 <= dy <= limit, f"card {pos} peeks {dy}px: enough to say there is another card, too little to read anything"
    assert re.search(r'data-pos="-1"\]\{[^}]*opacity:0;visibility:hidden', css), "a card that has gone leaves no ghost"


def test_the_deck_script_needs_a_tall_wide_calm_screen_and_keeps_links_out_of_the_tab_order_when_behind():
    js = read(THEME / "assets/js/deck.js")
    assert "(min-width: 1000px) and (min-height: 700px)" in js and "prefers-reduced-motion: reduce" in js
    assert "want = wide.matches && !calm.matches" in js, "off for a small screen and for reduced motion"
    assert "setAttribute('tabindex', pos === 0 ? '0' : '-1')" in js and "removeAttribute('tabindex')" in js
    assert "aria-current" in js and "scrollTo" in js and "passive: true" in js and "requestAnimationFrame" in js
    assert not re.search(r"\.style\.(?!setProperty|removeProperty)|setAttribute\('style'|innerHTML|eval\(|document\.write", js), "no inline style attribute, no HTML injection"
    assert "behavior: calm.matches ? 'auto' : 'smooth'" in js
    enq = read(THEME / "inc/enqueue.php")
    assert re.search(r"is_front_page\(\) \|\| is_page_template\('page-templates/template-platform\.php'\)\) \{\s*wp_enqueue_script\('weam-deck'", enq), "only the pages that show the deck load it"


def test_the_deck_cards_stay_inside_the_viewport_budget():
    css = read(CSS / "sections.css")
    assert "--pin-h:calc(100svh - var(--header-h))" in css and "calc(var(--pin-h) + (var(--n,9) - 1) * var(--step))" in css
    steps = re.search(r"--step:54svh", css)
    assert steps, "each card gets about half a screen of scrolling: quick, not a trap"


# ---- the footer band -----------------------------------------------------------------------------------------------
def band() -> str:
    return render("footer-trend.php", extra="function weam_ctas($w){echo '[ctas:'.$w.']';}")


def test_the_footer_chart_really_rises_and_its_line_ends_above_the_last_bar():
    html = band()
    heights = [int(h) for h in re.findall(r'<rect class="trend__bar[^"]*"[^>]*height="(\d+)"', html)]
    assert len(heights) == 8 and heights[-1] == max(heights) and heights[-1] > 2.5 * heights[0], heights
    assert sum(b > a for a, b in zip(heights, heights[1:], strict=False)) >= 5, "mostly up, with a dip or two so it looks real"
    path = re.search(r'<path class="trend__line" pathLength="1" d="M([^"]+)"', html).group(1)
    pts = [tuple(int(v) for v in seg.split()) for seg in path.split("L")]
    ys = [y for _, y in pts]
    xs = [x for x, _ in pts]
    assert len(pts) == 8 and xs == sorted(xs) and ys[-1] == min(ys) and ys[0] > ys[-1] + 100, "the line climbs from bottom left to top right"
    tops = [int(y) for y in re.findall(r'<rect class="trend__bar[^"]*" x="\d+" y="(\d+)"', html)]
    assert all(line_y < top for line_y, top in zip(ys, tops, strict=True)), "the line runs above every bar"
    last = re.search(r'<circle class="trend__dot" cx="(\d+)" cy="(\d+)"', html)
    assert (int(last.group(1)), int(last.group(2))) == pts[-1], "the dot sits on the end of the line"


def test_the_footer_band_says_it_is_an_illustration_and_makes_no_claim():
    html = band()
    assert "Illustration only. Not customer data." in html and 'role="img"' in html and re.search(r'aria-label="An illustration:', html)
    assert html.count("[ctas:footer-band]") == 1, "the two calls to action, once"
    visible = re.sub(r"<(svg|style)\b.*?</\1>", "", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", visible)
    assert not re.search(r"[$%\d]", text), f"no number, money or percent in the words: {text.strip()[:200]}"
    assert not re.search(r"\b(guarantee\w*|certified|best|trusted by|free)\b", text, re.I)
    assert "style=" not in html, "the content security policy allows no inline style"


def test_the_footer_band_leads_the_footer_and_the_chart_draws_in_only_when_motion_is_allowed():
    footer = read(THEME / "footer.php")
    assert re.search(r'<footer class="site-footer">\s*<\?php get_template_part\(\'template-parts/footer-trend\'\); \?>', footer), "the band is the first thing inside the footer"
    css = read(CSS / "base.css")
    head, _, motion = css.partition("@media (prefers-reduced-motion:no-preference){\n  @keyframes tr-fade")
    assert motion, "the chart animation lives in the no-preference query"
    assert "tr-grow" not in head and "tr-draw" not in head and "infinite" not in motion.split("}\n@")[0]
    assert ".motion-ready .trend:not(.is-in)" in motion, "the hidden start state needs script (html.motion-ready) and is lifted when the chart is seen"
    assert re.search(r"\.trend\[data-reveal\],\.motion-ready \.trend\[data-reveal\]\{opacity:1;transform:none", css), "the card itself does not fade up as well"
    assert 'class="trend" data-reveal' in read(THEME / "template-parts/footer-trend.php")
    for body in re.findall(r"@keyframes tr-[\w]+\{(.*?)\}\}?", motion):
        assert not re.search(r"(?<![-\w])(width|height|top|left|margin|padding)\s*:", body)


# ---- the drawings in the image spaces ------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", ["grid", "desk"])
def test_each_image_space_drawing_is_labelled_for_screen_readers_and_carries_no_claim(kind):
    html = render("slot-art.php", f"['kind'=>'{kind}']")
    assert html.count("<svg") == 1 and 'role="img"' in html and re.search(r'aria-label="An illustration', html)
    assert "style=" not in html and "<script" not in html and "<image" not in html and "href=" not in html, "drawn shapes only: nothing to load, nothing to run"
    text = " ".join(re.findall(r">([^<>]+)<", html))
    assert not re.search(r"[$%]", text) and not re.search(r"\b(guarantee|certified|trusted by|free)\b", text, re.I), text
    assert "art-orange" not in html and "art-red" in html, "a gap or an open item is drawn in red, the secondary colour"


def test_a_real_picture_always_beats_the_drawing_and_the_drawings_cover_the_three_spaces():
    src = read(THEME / "inc/template-tags.php")
    assert src.index("if (is_readable($path))") < src.index("template-parts/slot-art"), "a file the owner supplies is checked first"
    assert "how-dashboard.png" not in src, "the old exception-queue drawing is gone: the three screens replaced it"
    for file, kind in (("plan-large-scene.jpg", "grid"), ("plan-small-scene.jpg", "desk")):
        assert f"'{file}' => '{kind}'" in src
    assert render("slot-art.php", "['kind'=>'nope']").strip() == "", "an unknown kind prints nothing"


def test_the_brief_describes_each_space_and_says_what_a_real_file_replaces():
    brief = read(ROOT / "docs/IMAGE_SLOTS.md")
    for f in ("plan-small-scene.jpg", "plan-large-scene.jpg"):
        assert f"`{f}`" in brief
    assert "how-dashboard.png" not in brief
    assert "team-" not in brief and "about-team" not in brief, "the team is gone from the site, so its pictures are gone from the brief"
    assert "drawing" in brief.lower() and "hero-before.jpg" not in brief, "the hero has no picture any more"


# ---- the three screens beside "Three moves" -----------------------------------------------------------------------------
def screen(kind: str) -> str:
    return render("step-screen.php", f"['kind'=>'{kind}']")


def text_boxes(svg: str):
    """(x0, x1, y0, y1, text) for every <text>, measured generously: 0.56 em a character (0.62 bold), so a real font always fits inside the box."""
    sizes = {"art-h": 24, "art-s": 16, "art-muted": 16, "art-text": 20}
    out = []
    for m in re.finditer(r'<text class="([^"]*)" x="(\d+)" y="(\d+)"( text-anchor="(middle|end)")?>([^<]*)</text>', svg):
        cls, x, y, _, anchor, body = m.groups()
        size = next((sizes[c] for c in ("art-h", "art-s", "art-muted", "art-text") if c in cls.split()), 20)
        w = len(body) * size * (0.62 if "art-b" in cls.split() or "art-h" in cls.split() else 0.56)
        x = int(x)
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        out.append((x0, x0 + w, int(y) - size, int(y) + size * 0.25, body))
    return out


@pytest.mark.parametrize("kind", ["connect", "match", "assign"])
def test_nothing_on_a_screen_overlaps_or_leaves_the_glass(kind):
    """The owner called the old picture 'bad' and said it overlaps. Every word here sits in its own space, inside the screen, and no two words touch."""
    svg = screen(kind)
    boxes = text_boxes(svg)
    assert len(boxes) >= 7, boxes
    for x0, x1, y0, y1, body in boxes:
        assert 34 <= x0 and x1 <= 606 and 22 <= y0 and y1 <= 356, f"{kind}: {body!r} leaves the glass ({x0:.0f}..{x1:.0f}, {y0}..{y1:.0f})"
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            apart = a[1] <= b[0] - 4 or b[1] <= a[0] - 4 or a[3] <= b[2] or b[3] <= a[2]
            assert apart, f"{kind}: {a[4]!r} and {b[4]!r} overlap"
    for pill in re.finditer(r'<rect class="(?:art-yellow|art-blue|art-reddeep)" x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)" rx="1\d"/><text[^>]*x="(\d+)"[^>]*>([^<]*)</text>', svg):
        x, w, tx, body = int(pill[1]), int(pill[3]), int(pill[5]), pill[6]
        need = len(body) * 16 * 0.62
        assert w >= need + 16 and x <= tx <= x + w, f"{kind}: the label {body!r} does not fit inside its pill"


@pytest.mark.parametrize("kind", ["connect", "match", "assign"])
def test_each_screen_is_a_described_picture_with_no_number_money_or_claim(kind):
    svg = screen(kind)
    assert svg.count("<svg") == 1 and 'role="img"' in svg and re.search(r'aria-label="A computer screen titled', svg)
    assert 'preserveAspectRatio="xMidYMid meet"' in svg, "scaled whole, never cropped"
    assert "style=" not in svg and "<script" not in svg and "<image" not in svg and "href=" not in svg and "<mark" not in svg
    words = " ".join(re.findall(r">([^<>]+)<", svg))
    figures = re.sub(r"\bUnit \d{2}\b", "Unit", words)                     # the demo unit names are labels, not figures
    assert not re.search(r"[$%]|\d{2,}", figures), f"no figure on a screen: {words}"
    assert not re.search(r"\b(guarantee\w*|certified|trusted by|free|best)\b", words, re.I), words
    assert "art-red" in svg or kind == "connect", "a gap or an open item is red"


def test_the_three_screens_say_what_each_move_does():
    connect, match, assign = screen("connect"), screen("match"), screen("assign")
    assert "Read-only" in connect and "Nothing is replaced. Nothing is written back." in connect and 'Read-only glass' in connect and 'weam|FinanceOS' in connect and 'Your tools' in connect and connect.count("art-flow") >= 1
    assert "Demo data" in match and "Reported" in match and "Recorded" in match and "Deposited" in match and ">Gap<" in match and match.count("art-grow") == 9
    assert assign.count("art-card") == 3 and "Owner named" in assign and "Escalation clock" in assign and "Escalates" in assign


def test_how_it_works_is_vertical_one_row_per_move_each_with_its_screen():
    html = php("require '" + (THEME / "inc/content-data.php").as_posix() + "'; function get_template_part($slug, $name = null, $args = []){ echo '[screen:' . $args['kind'] . ']'; } "
               "include '" + (THEME / "template-parts/section-how.php").as_posix() + "';")
    assert html.count('class="how__row"') == 3 and html.count("<figure class=\"screen\" data-reveal data-tilt>") == 3
    assert re.findall(r"\[screen:(\w+)\]", html) == ["connect", "match", "assign"]
    assert "Three moves. Nothing to rip out." in html and "how__shot" not in html and "slot" not in html, "no image space here any more"
    css = read(CSS / "sections.css")
    assert ".how__row:nth-child(even){grid-template-columns:minmax(0,7fr) minmax(0,5fr)}" in css, "the screen swaps sides on every other row"
    assert not re.search(r"(?<![-\w])order\s*:", css), "placed with grid columns, never the CSS order property"
    head, _, motion = css.rpartition("@media (prefers-reduced-motion:no-preference){")
    assert "art-up" in motion and "art-across" in motion and "art-up" not in head, "the charts draw in only for visitors who allow motion"
    assert ".motion-ready .screen:not(.is-in) .art-grow{transform:scaleY(0)}" in motion, "the hidden start needs script, so with none the finished chart is simply there"
    assert "infinite" not in motion and "bounce" not in motion
    phone = css.split("@media(max-width:900px){.paths,.steps--3")[1].split("}\n@media")[0]
    assert ".how__row:nth-child(even){grid-template-columns:minmax(0,1fr)" in phone and ".how__row .screen,.how__row:nth-child(even) .screen{grid-column:1;grid-row:2}" in phone, "on a phone the rows stack: the step, then its screen"
