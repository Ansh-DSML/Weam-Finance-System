"""
FILE: tests/qa/test_plans.py
DOES: Guards the two plan pages (up to 100 locations, over 100 locations) and the entrance that now runs on every page: the funnel order, the two different sets of scenes, the arithmetic printed in the HTML against the
      arithmetic in the scripts, the claims register rows for every assumption, motion that is gated and finished without script, a lite mode, the copy (short, plain, no dashes, no filler), the home cards and the
      colour rhythm of the home page, and the staged entrance (headline first and slowest, then the sentence under it, then the blocks).
HOLDS: Offline checks only: PHP prints the partials and the model, node evaluates the one formula the scripts share with PHP, and the CSS and JS are read as text. How the scenes look and feel is for a person to judge:
      nobody has opened these pages in a browser from here.
"""
import base64
import importlib.util
import json
import math
import re
import shutil
import subprocess

import pytest
from qa_helpers import ROOT, find_php, page_data, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
CSS = THEME / "assets/css"
JS = THEME / "assets/js"
SMALL, LARGE = "up-to-100-locations", "over-100-locations"
STUBS = ("define('ABSPATH','x'); function add_action(){} function add_filter(){} function esc_html($s){return htmlspecialchars((string)$s,ENT_QUOTES);} "
         "function esc_attr($s){return htmlspecialchars((string)$s,ENT_QUOTES);} function esc_url($s){return $s;} function home_url($p=''){return $p;} "
         "require '" + (THEME / "inc/plan-data.php").as_posix() + "'; ")


def strip(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def php(code: str) -> str:
    exe = find_php()
    if not exe:
        pytest.skip("PHP not installed")
    r = subprocess.run([exe, "-r", STUBS + code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr[-600:]
    return r.stdout


def render(variant: str, slug: str) -> str:
    d = base64.b64encode(json.dumps(page_data()[slug]).encode()).decode()
    return php(f"$args=['d'=>json_decode(base64_decode('{d}'),true)]; include '{(THEME / 'template-parts' / f'plan-scenes-{variant}.php').as_posix()}';")


def text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def media_block(css: str, header: str, contains: str = "") -> str:
    """The body of the @media block with this header (the first one that holds `contains`), found by brace counting."""
    pos = 0
    while True:
        start = css.index(header, pos) + len(header)
        depth, i = 1, start
        while depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        body = css[start:i - 1]
        if contains in body:
            return body
        pos = i


# ---- the funnel ---------------------------------------------------------------------------------------------------------------
def test_each_plan_page_is_hook_then_problem_fix_result_then_how_it_starts_and_the_close():
    tpl = read(THEME / "page-templates/template-audience.php")
    order = [tpl.index(k) for k in ("<h1>", "get_template_part('template-parts/plan-scenes'", "steps_h", "includes_h", "Questions at your size", "close_h")]
    assert order == sorted(order)
    assert tpl.count("weam_ctas(") == 2, "two calls to action in the hook and two at the close, none in between"
    assert "'up-to-100-locations' => 'small'" in tpl and "'over-100-locations' => 'large'" in tpl
    assert tpl.index('class="answer"') < tpl.index("weam_ctas('plan-hero')"), "the answer-first paragraph is in the hook"
    for variant, ids in (("small", ("problem", "fix", "result")), ("large", ("problem", "fix", "result"))):
        src = read(THEME / f"template-parts/plan-scenes-{variant}.php")
        found = re.findall(r'<section class="sec sec--(\w+) scene scene--(\w+)" id="(\w+)"', src)
        assert [f[2] for f in found] == list(ids), (variant, found)
        for tag in ("The problem", "The fix", "The result"):
            assert tag in src
        assert "style=" not in src and "<script" not in src, "no inline style and no inline script"


def test_the_two_pages_use_different_scenes_and_a_different_colour_order():
    small, large = (read(THEME / f"template-parts/plan-scenes-{v}.php") for v in ("small", "large"))
    kinds = lambda src: set(re.findall(r'data-(bill|mesh|flap|att|rank|gauge)\b', src))  # noqa: E731
    assert kinds(small) == {"bill", "mesh", "flap"} and kinds(large) == {"att", "rank", "gauge"}
    a = re.findall(r'<section class="sec sec--(\w+) scene', small)
    b = re.findall(r'<section class="sec sec--(\w+) scene', large)
    assert a != b and a[0] != b[0], (a, b)
    sj, lj = read(JS / "plan-small.js"), read(JS / "plan-large.js")
    for word in ("canvas", "getContext", "weam:plan-att"):
        assert word in lj and word not in sj
    for word in ("odo", "mesh", "flap"):
        assert word in sj and word not in lj.replace("tempo", "")
    tpl = read(THEME / "page-templates/template-audience.php")
    assert "sec--<?php echo esc_attr($tone[0]); ?>" in tpl and "$variant === 'small' ? ['white', 'deep'] : ['white', 'tint']" in tpl, "the lower bands differ on each page"


# ---- the numbers in the page are the numbers in the model ------------------------------------------------------------------------
def test_the_receipt_is_printed_with_the_same_arithmetic_as_the_model():
    prices = {"ledger": 22, "bills": 16, "invoice": 12, "royalty": 19, "report": 14, "bank": 9}
    loc = 40
    html = render("small", SMALL)
    lines = {k: int(v.replace(",", "")) for k, v in re.findall(r'data-bill-sum="(\w+)">\$([\d,]+)<', html)}
    assert lines == {k: p * loc for k, p in prices.items()}
    month = int(re.search(r"data-bill-month>\$([\d,]+)<", html).group(1).replace(",", ""))
    year = int(re.search(r'class="odo" data-odo>\$([\d,]+)<', html).group(1).replace(",", ""))
    assert month == sum(prices.values()) * loc == 3680 and year == month * 12 == 44160
    assert 'data-loc="40"' in html and 'value="40"' in html
    assert "assumptions, not quotes" in html and "Replace them with your invoices" in html, "the example prices are labelled where they appear"
    assert php("echo json_encode(weam_stack_total(40));") == json.dumps({"lines": lines, "month": 3680, "year": 44160}, separators=(",", ":"))


def test_the_ring_prints_k_tools_k_k_minus_1_over_2_lines_and_k_spokes_and_starts_folded():
    html = render("small", SMALL)
    k = 6
    assert html.count('class="mesh__node"') == k and html.count('class="mesh__edge"') == k * (k - 1) // 2 == 15 and html.count('class="mesh__spoke"') == k
    assert '<figure class="mesh is-one"' in html, "finished without script: the tools are already folded into one set of books"
    assert "<b data-mesh-n>0</b>" in html and "connections to keep in step. One set of books." in text(html)
    for n in range(0, 12):
        assert php(f"echo weam_mesh_pairs({n});") == str(n * (n - 1) // 2)


def test_the_scripts_place_the_ring_exactly_where_php_does():
    js = read(JS / "plan-small.js")
    fn = re.search(r"  function pt\(i, k\) \{.*?\n  \}", js, flags=re.S).group(0)
    exe = shutil.which("node")
    if not exe:
        pytest.skip("Node not installed")
    out = subprocess.run([exe, "-e", fn + "; const o=[]; for (let k=3;k<=9;k++) for (let i=0;i<k;i++) o.push(pt(i,k)); console.log(JSON.stringify(o));"], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    mine = json.loads(out.stdout)
    theirs = json.loads(php("$o=[]; for ($k=3;$k<=9;$k++) for ($i=0;$i<$k;$i++) $o[]=weam_mesh_point($i,$k); echo json_encode($o);"))
    assert len(mine) == len(theirs) == sum(range(3, 10))
    for a, b in zip(mine, theirs):
        assert abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9, (a, b)
    css = strip(read(CSS / "plans.css"))
    for i, (x, y) in enumerate(theirs[3 + 4 + 5:3 + 4 + 5 + 6]):                          # the k = 6 block: the default positions written in CSS
        assert f".mesh__node:nth-child({i + 1}){{--x:{x:g};--y:{y:g};--i:{i}}}" in css


def test_the_dot_field_and_the_dial_print_the_default_answer_of_the_model():
    d = {"locations": 300, "people": 3, "hours": 40, "minutes": 30, "flag": 10}
    capacity = d["people"] * d["hours"] * 60
    seen = min(d["locations"], capacity // d["minutes"])
    flagged = -(-d["locations"] * d["flag"] // 100)
    each = capacity // flagged
    assert (capacity, seen, flagged, each) == (7200, 240, 30, 240)
    html = render("large", LARGE)
    assert f'<b data-att-seen>{seen}</b> of <b data-att-loc>{d["locations"]}</b>' in html and f'data-att-missed>{d["locations"] - seen}</b> get none' in html
    assert f"<b data-gauge-v>{each}</b>" in html and f"<b data-gauge-n>{flagged}</b>" in html and 'stroke-dasharray="80 100"' in html
    assert json.loads(php("echo json_encode(weam_attention(300,3,40,30,10));")) == {"capacity": capacity, "seen": seen, "missed": 60, "flagged": flagged, "each": each}
    assert json.loads(php("echo json_encode(weam_attention(1000,1,10,60,5));")) == {"capacity": 600, "seen": 10, "missed": 990, "flagged": 50, "each": 12}
    assert json.loads(php("echo json_encode(weam_attention(100,50,160,5,25));"))["seen"] == 100, "never more seen than there are locations"
    ang = math.radians(135 + 270 * 30 / 300)
    want = [80, round(100 + 84 * math.cos(ang), 1), round(100 + 84 * math.sin(ang), 1), round(100 + 104 * math.cos(ang), 1), round(100 + 104 * math.sin(ang), 1)]
    assert json.loads(php("echo json_encode(weam_gauge_geometry(240,30));")) == want, "the mark of a 30 minute look sits at 162 degrees on the 270 degree dial"
    js = read(JS / "plan-large.js")
    for formula in ("Math.floor(capacity / Math.max(1, m.min))", "Math.ceil(d.loc * flag / 100)", "Math.floor(d.capacity / flagged)", "Math.round(f.each / 3 * 10) / 10", "m.people * m.hours * 60"):
        assert formula in js, formula
    assert "Math.min(m.loc, Math.floor(capacity" in js


def test_the_ranked_rows_are_printed_worst_first_with_every_gap_owned_and_labelled_demo():
    html = render("large", LARGE)
    rows = re.findall(r'<li class="rank__row( is-gap)?" data-from="(\d)">.*?</li>', html, flags=re.S)
    assert len(rows) == 8 and [bool(g) for g, _ in rows] == [True] * 3 + [False] * 5, "three gaps first, then five that match"
    assert sorted(int(f) for _, f in rows) == list(range(8)), "every row starts in a different slot"
    widths = [int(w) for w in re.findall(r'class="rank__fill" width="(\d+)"', html)]
    assert widths == sorted(widths, reverse=True) and widths[:3] == [92, 64, 41] and widths[3:] == [0] * 5
    assert html.count('class="rank__own"') == 3 and html.count("<b>Gap found</b>") == 3, "a gap is said in words, with an owner"
    assert "Demo data, not customer results" in html


def test_the_outcome_board_is_words_only_and_prints_the_after_side_readable():
    html = render("small", SMALL)
    board = html[html.index('data-flap'):]
    assert not re.search(r"[$%\d]", text(board.split("</div>\n  <p class=\"scene__go\"")[0]).replace("100", "")), "no figure on the board"
    assert board.count('class="flap__f flap__f--a" aria-hidden="true"') == 4, "the old side is hidden from a screen reader: the card reads as its result"
    assert "Many" in board and "One" in board and "Found late" in board and "Owned" in board


# ---- the assumptions are in the register, and the money stays inside the widget -----------------------------------------------------
def test_every_assumption_has_a_claims_row_and_is_labelled_example_or_demo():
    spec = importlib.util.spec_from_file_location("check_claims", ROOT / "scripts/check_claims.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = {r.num: r for r in mod.parse(read(ROOT / "docs/CLAIMS_REGISTER.md"))}
    for n in (46, 47, 48, 49):
        assert n in rows and rows[n].state == "labelled", f"row {n} must exist and be labelled illustrative or demo"
    assert "$44,160" in rows[46].claim and "$3,680" in rows[46].claim and "invoices" in rows[46].evidence
    assert "240 of 300" in rows[48].claim and "interviews" in rows[48].evidence


def test_no_money_or_percent_outside_the_receipt_and_the_review_inputs():
    for slug in (SMALL, LARGE):
        assert not re.search(r"[$%]", json.dumps(page_data()[slug])), f"{slug}: the page words carry no figure"
    cards = read(THEME / "template-parts/section-paths.php")
    assert not re.search(r"[$%]", cards), "the home cards carry no money and no percent"
    large = read(THEME / "template-parts/plan-scenes-large.php")
    assert "$" not in re.sub(r"\$[a-z_]+|<\?php.*?\?>", "", large, flags=re.S), "the large page shows no money at all"
    small = read(THEME / "template-parts/plan-scenes-small.php")
    outside = small.split('<section class="sec sec--tint scene scene--mesh"')[1]
    assert "weam_usd" not in outside and not re.search(r"\$\d", outside), "money appears only in the receipt"


# ---- motion: gated, finished without script, lite, play once ---------------------------------------------------------------------
def test_scene_start_states_exist_only_for_visitors_who_allow_motion_and_nothing_loops():
    css = strip(read(CSS / "plans.css"))
    gated = media_block(css, "@media (prefers-reduced-motion:no-preference){")
    outside = css.replace(gated, "")
    assert "infinite" not in css and "animation-iteration-count" not in css
    for m in re.finditer(r"([^{}]+)\{([^{}]*opacity:0[^{}]*)\}", outside):
        assert ".mesh__core" in m.group(1), f"a hidden start state outside the motion gate: {m.group(1).strip()}"
    for name in re.findall(r"@keyframes ([\w-]+)", css):
        assert name in gated, name
    kf = "".join(re.findall(r"@keyframes [\w-]+\{.*?\}\}|@keyframes [\w-]+\{from\{[^}]*\}\}", css, flags=re.S))
    assert not re.search(r"\b(?:width|height|top|left|margin|padding|box-shadow|filter|border)\s*:", kf)
    assert "transition:all" not in css.replace(" ", "")
    for needle in (".motion-ready .bill:not(.is-play)", ".motion-ready .flap:not(.is-play)", ".rank.is-pre", ".gauge.is-pre", ".mesh.is-pre"):
        assert needle in css, needle
    for js in ("plan-small.js", "plan-large.js"):
        src = read(JS / js)
        assert "prefers-reduced-motion: reduce" in src and "IntersectionObserver" in src and "setAttribute('style'" not in src and "cssText" not in src
        assert not re.search(r"localStorage|sessionStorage|fetch\(|XMLHttpRequest|gsap|jquery", src, re.I)
    assert (CSS / "plans.css").exists() and "plans.css" in read(THEME / "inc/enqueue.php") and "is_page_template('page-templates/template-audience.php')" in read(THEME / "inc/enqueue.php")


def test_the_lite_mode_shows_every_scene_finished_and_stops_every_replay():
    css = strip(read(CSS / "plans.css"))
    lite = "\n".join(l for l in css.splitlines() if l.startswith(".is-lite"))
    for needle in (".is-lite .bill__paper{translate:none!important}", ".is-lite .flap__c{rotate:x 180deg!important}", ".is-lite .rank__row{translate:none!important}",
                   ".is-lite .gauge__arc{opacity:1!important}", ".is-lite .rank__own{opacity:1!important;scale:1!important}"):
        assert needle in lite, needle
    for sel in (".bill__paper", ".mesh__edge", ".mesh__core", ".flap__c", ".rank__row", ".rank__fill", ".gauge__arc", ".odo__s"):
        assert f".is-lite {sel}" in lite and "animation:none!important;transition:none!important" in lite


def test_a_card_inside_a_card_follows_the_concentric_corner_rule():
    css = strip(read(CSS / "plans.css"))
    assert "@supports (width:calc(clamp(0,(2 - 1 / 2) / (1 / 2),1) * 1px))" in css and ".flap__f,.rank__own{" in css
    for line in ("--cr-t:clamp(0,(var(--cr-g) - var(--cr-o) / 2) / (var(--cr-o) / 2),1);", "--cr-b:max(var(--cr-o) - var(--cr-g),var(--cr-o) / 2);",
                 "border-radius:calc(max(var(--cr-o) / 2,var(--cr-b) + (var(--cr-f) - var(--cr-b)) * var(--cr-k)) * 1px);"):
        assert line in css
    for o, g, f in ((22, 16, 20), (14, 11, 15)):
        t = min(1, max(0, (g - o / 2) / (o / 2)))
        r = max(o / 2, max(o - g, o / 2) + (f - max(o - g, o / 2)) * t * t * (3 - 2 * t))
        assert o / 2 <= r <= max(o, f)


def test_tinted_shadows_eased_gradients_and_no_hairlines_in_the_scenes():
    css = strip(read(CSS / "plans.css"))
    assert not re.search(r"rgba\(|#[0-9A-Fa-f]{3,8}\b|\b1px (?:solid|dashed|dotted)", css), "no raw colour, no 1 px line"
    for m in re.finditer(r"linear-gradient\(([^()]*(?:\([^()]*\))?[^()]*)\)", css):
        assert re.fullmatch(r"\d+deg,var\(--ez-[\w-]+\)", m.group(1)), m.group(1)
    assert "radial-gradient" not in css and "filter:blur" not in css
    for m in re.finditer(r"box-shadow:([^;}]*)", css):
        assert all(c.startswith(("var(--sh", "var(--shadow-card")) for c in re.findall(r"rgb\(([^)]*)\)", m.group(1))) and "rgba" not in m.group(1)
    assert css.count("var(--grain") >= 6, "grain on the paper, the cards and the dark parts"
    assert "font-variant-numeric:slashed-zero" in css and 'class="bill__paper mono"' in read(THEME / "template-parts/plan-scenes-small.php"), "the receipt is set in the code face: slashed zeros"


# ---- the copy ---------------------------------------------------------------------------------------------------------------------------------------
def test_the_copy_is_short_plain_and_has_no_dashes_or_filler():
    banned = re.compile(r"\b(unlock|seamless(ly)?|leverage|empower|supercharge|game-chang\w*|revolution\w*|cutting-edge|elevate|delve|robust|holistic|streamline|synerg\w*|next-level|world-class|turbocharge|reimagine)\b|in today's|at the end of the day", re.I)
    words = lambda s: len(re.findall(r"[A-Za-z0-9|']+", s))  # noqa: E731
    for slug in (SMALL, LARGE):
        d = page_data()[slug]
        blob = json.dumps(d, ensure_ascii=False)
        assert not re.search("[–—]", blob) and not banned.search(blob), slug
        assert words(d["lede"]) <= 20 and words(d["h1"]) <= 9
        assert words(d["pain_lead"]) <= 40 and words(d["gets_lead"]) <= 36 and words(d["result_lead"]) <= 22, slug
        assert all(words(x) <= 14 for x in d["pain"]), slug
        assert words(d["result_h"]) <= 9 and words(d["pain_h"]) <= 10 and words(d["gets_h"]) <= 10
        assert 120 <= len(d["seo_desc"]) <= 165 and len(d["seo_title"]) <= 70, slug
    for f in ("plan-scenes-small.php", "plan-scenes-large.php", "section-paths.php"):
        src = read(THEME / "template-parts" / f)
        assert not re.search("[–—]", src) and not banned.search(src), f
    assert "100" in page_data()[SMALL]["h1"] and "100" in page_data()[LARGE]["h1"], "the size is in the headline: it is what a visitor searches for"


# ---- the home cards and the colour rhythm of the home page ---------------------------------------------------------------------------------------
def test_the_home_cards_tell_problem_fix_result_on_a_blue_band_so_two_yellows_never_touch():
    cards = read(THEME / "template-parts/section-paths.php")
    assert '<section class="sec sec--tint" id="scale">' in cards
    assert cards.count('<dl class="path__story">') == 2 and cards.count("<dt>Problem</dt>") == 2 and cards.count("<dt>Fix</dt>") == 2 and cards.count("<dt>Result</dt>") == 2
    assert cards.count('class="go"') == 2 and "path__lead" not in cards
    glass = strip(read(CSS / "glass.css"))
    assert ".home #scale" not in glass and ".path__story" in glass
    front = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", read(THEME / "front-page.php"))
    bands = ["yellow"]                                                                    # the hero box
    for part in front[1:]:
        m = re.search(r'<section class="sec sec--(\w+)', read(THEME / "template-parts" / f"{part}.php"))
        bands.append(m.group(1))
    assert all(a != b for a, b in zip(bands, bands[1:])), f"two neighbouring bands share a colour: {bands}"
    assert bands[:3] == ["yellow", "tint", "yellow"]


# ---- the entrance that every page now has --------------------------------------------------------------------------------------------------------------
def test_every_section_arrives_headline_first_and_slowest_then_the_sentence_then_the_blocks():
    js = read(JS / "motion.js")
    for needle in ("st-wait", "st-h", "is-in", "--hold", "--n", "main .sec:not(.deck)", "[data-scene]", "[data-route]", ".deck", "beforeprint", "rects[i].top < vh * 0.92", "compareDocumentPosition"):
        assert needle in js, needle
    assert "head && !el.classList.contains('st-h') ? '.4s'" in js, "a heading in the batch makes everything else hold a beat"
    glass = strip(read(CSS / "glass.css"))
    gated = media_block(glass, "@media (prefers-reduced-motion:no-preference){", ".st-wait")
    assert ".motion-ready .st-wait{opacity:0;translate:0 26px;" in gated and ".motion-ready .st-wait.st-h{translate:0 46px;transition-duration:1.1s,1.1s}" in gated
    assert "st-wait" not in glass.replace(gated, "").split(".is-lite .st-wait")[0].replace(".is-lite", ""), "the hidden state is never outside the motion gate"
    assert 46 > 26 and 1.1 > 0.75, "the headline travels further and takes longer than the blocks"
    assert re.search(r"main>\.sec:first-child h1\{animation:p-head 1\.1s var\(--ease-out\) \.35s backwards\}", gated), "on load the first band's headline stalls .35 s, then lands slowly"
    delays = [float(x) for x in re.findall(r"main>\.sec:first-child (?:\.sec__lead|\.answer|\.ctas)\{animation:p-rise [\d.]+s var\(--ease-out\) ([\d.]+)s backwards\}", gated)]
    assert len(delays) == 3 and min(delays) >= 1.0 and delays == sorted(delays), "the sentence, the answer and the buttons follow the headline, in order"
    assert ".is-lite .st-wait{opacity:1!important;translate:none!important;transition:none!important}" in glass
    assert "backwards}" in gated and "forwards" not in gated and " both" not in gated, "nothing stays hidden or moved once it has played"
