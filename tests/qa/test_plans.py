"""
FILE: tests/qa/test_plans.py
DOES: Guards the two plan pages (up to 100 locations, over 100 locations) and the entrance that now runs on every page: the funnel order, the two different sets of scenes, the animated picture beside each headline,
      the headline that lands word by word and the held beat before the sentence, the arithmetic printed in the HTML against the arithmetic in the scripts (the receipt, the ring, the review-load chart, the dial), the
      claims register rows for every assumption, motion that is gated and finished without script, a lite mode, the copy (short, plain, no dashes, no filler, no random red dots, no small-print notes in the page), the
      home cards and the colour rhythm of the home page, and the staged entrance (headline first and slowest, then the sentence under it, then the blocks).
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
    kinds = lambda src: set(re.findall(r'data-(bill|mesh|flap|load|rank|gauge)\b', src))  # noqa: E731
    assert kinds(small) == {"bill", "mesh", "flap"} and kinds(large) == {"load", "rank", "gauge"}
    a = re.findall(r'<section class="sec sec--(\w+) scene', small)
    b = re.findall(r'<section class="sec sec--(\w+) scene', large)
    assert a != b and a[0] != b[0], (a, b)
    assert "tint" not in a + b and "blue" not in a + b, "no blue band on any plan page"
    sj, lj = read(JS / "plan-small.js"), read(JS / "plan-large.js")
    assert "weam:plan-load" in lj and "weam:plan-load" not in sj and "canvas" not in lj and "getContext" not in lj, "the dot field is gone"
    for word in ("odo", "mesh", "flap"):
        assert word in sj and word not in lj.replace("tempo", "")
    tpl = read(THEME / "page-templates/template-audience.php")
    assert "sec--<?php echo esc_attr($tone[0]); ?>" in tpl and "$variant === 'small' ? ['white', 'deep'] : ['white', 'cream']" in tpl, "the lower bands differ on each page"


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
    assert html.count("<i></i>") == 11, "the year is twelve monthly sheets: the receipt and eleven more behind it"
    assert "12 months" in html and "data-months" in html
    assert "assumptions, not quotes" not in html and "Replace them with your invoices" not in html and "bill__note" not in html and "bill__hint" not in html, "no small-print notes in the page: the footer says it once"
    assert php("echo json_encode(weam_stack_total(40));") == json.dumps({"lines": lines, "month": 3680, "year": 44160}, separators=(",", ":"))


def test_the_receipt_cannot_run_over_and_the_odometer_stops_exactly_on_a_digit():
    css = strip(read(CSS / "plans.css"))
    assert "grid-template-columns:auto minmax(0,1fr) auto" in re.search(r"\.rcpt__lines li\{[^}]*\}", css).group(0), "the name, the leader and the price share one row, and the middle one can shrink to nothing"
    assert re.search(r"\.rcpt__lead\{[^}]*border-bottom:2px dotted", css) and "bill__dots" not in css, "the leader is drawn by CSS, not typed dots that can overflow"
    assert "overflow:hidden" in re.search(r"\.rcpt__feed\{[^}]*\}", css).group(0)
    odo = re.search(r"\.odo\{[^}]*\}", css).group(0)
    assert "letter-spacing:0" in odo and "slashed-zero" not in odo, "no negative tracking inside a clipped digit box, no slashed zero in the big number"
    assert "translate:0 calc(var(--d,0) * -10%)" in css, "the strip moves by a percentage of its own height, so it always stops on a digit"
    js = read(JS / "plan-small.js")
    assert "slashed" not in js and "1em" not in css.split(".odo{")[1].split("}")[0].replace("1.15em", "")
    html = render("small", SMALL)
    assert "<span" in html and "rcpt__lead" in html and ".." not in text(html), "no typed leader dots anywhere"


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


def test_the_review_load_chart_and_the_dial_print_the_default_answer_of_the_model():
    d = {"locations": 300, "people": 3, "hours": 40, "minutes": 30, "flag": 10}
    capacity = d["people"] * d["hours"] * 60
    need = -(-d["locations"] * d["minutes"] // 60)
    team = d["people"] * d["hours"]
    flagged = -(-d["locations"] * d["flag"] // 100)
    each = capacity // flagged
    idle = round((d["locations"] - flagged) * d["minutes"] / 60)
    people = -(-d["locations"] * d["minutes"] // (d["hours"] * 60))
    assert (capacity, need, team, flagged, each, idle, people) == (7200, 150, 120, 30, 240, 135, 4)
    assert need - idle == flagged * d["minutes"] / 60 == 15, "the hours on locations with a gap are the flagged locations times a proper look: the two bars agree"
    html = render("large", LARGE)
    assert f"<b data-load-need>{need}</b>" in html and f"<b data-load-team>{team}</b>" in html and "30 hours short" in html
    assert f'data-load-people>{people}</dd>' in html and f"data-load-idle2>{idle}</dd>" in html and f'data-load-idlep>{idle} h</b>' in html
    assert f"<b data-gauge-v>{each}</b>" in html and f"<b data-gauge-n>{flagged}</b>" in html and 'stroke-dasharray="80 100"' in html
    assert "close look disappears" not in html and "get none" not in html, "the old headline claimed some locations get no look; with six people every location is covered, so it is gone"
    want = {"capacity": capacity, "flagged": flagged, "each": each, "need_hours": need, "team_hours": team, "people_needed": people, "idle_hours": idle}
    assert json.loads(php("echo json_encode(weam_attention(300,3,40,30,10));")) == want
    assert json.loads(php("echo json_encode(weam_attention(1000,1,10,60,5));")) == {"capacity": 600, "flagged": 50, "each": 12, "need_hours": 1000, "team_hours": 10, "people_needed": 100, "idle_hours": 950}
    assert json.loads(php("echo json_encode(weam_attention(100,50,160,5,25));")) == {"capacity": 480000, "flagged": 25, "each": 19200, "need_hours": 9, "team_hours": 8000, "people_needed": 1, "idle_hours": 6}
    ang = math.radians(135 + 270 * 30 / 300)
    wantg = [80, round(100 + 84 * math.cos(ang), 1), round(100 + 84 * math.sin(ang), 1), round(100 + 104 * math.cos(ang), 1), round(100 + 104 * math.sin(ang), 1)]
    assert json.loads(php("echo json_encode(weam_gauge_geometry(240,30));")) == wantg, "the mark of a 30 minute look sits at 162 degrees on the 270 degree dial"
    js = read(JS / "plan-large.js")
    for formula in ("Math.ceil(m.loc * m.min / 60)", "m.people * m.hours", "Math.ceil(m.loc * m.min / (m.hours * 60))", "Math.ceil(m.loc * m.flag / 100)",
                    "Math.round(Math.max(0, m.loc - flagged) * m.min / 60)", "Math.floor(d.capacity / flagged)", "Math.round(f.each / 3 * 10) / 10"):
        assert formula in js, formula


def test_the_script_model_gives_the_same_answers_as_php_for_a_grid_of_inputs():
    exe = shutil.which("node")
    if not exe:
        pytest.skip("Node not installed")
    fn = re.search(r"    function model\(\) \{.*?\n    \}", read(JS / "plan-large.js"), flags=re.S).group(0)
    cases = [(300, 3, 40, 30, 10), (1000, 1, 10, 60, 5), (100, 50, 160, 5, 25), (101, 7, 33, 45, 12), (250, 2, 80, 20, 7), (999, 4, 5, 240, 20)]
    code = "const out=[];for (const [loc,people,hours,min,flag] of " + json.dumps(cases) + "){ const m={loc,people,hours,min,flag}; " + fn + " out.push(model()); } console.log(JSON.stringify(out));"
    run = subprocess.run([exe, "-e", code], capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    for got, case in zip(json.loads(run.stdout), cases, strict=False):
        want = json.loads(php("echo json_encode(weam_attention(" + ",".join(map(str, case)) + "));"))
        assert (got["need"], got["team"], got["capacity"], got["people"], got["flagged"], got["idle"]) == (want["need_hours"], want["team_hours"], want["capacity"], want["people_needed"], want["flagged"], want["idle_hours"]), case
        assert got["gap"] == max(0, want["need_hours"] - want["idle_hours"]), case


def test_the_ranked_rows_are_printed_worst_first_with_every_gap_owned():
    html = render("large", LARGE)
    rows = re.findall(r'<li class="rank__row( is-gap)?" data-from="(\d)">.*?</li>', html, flags=re.S)
    assert len(rows) == 8 and [bool(g) for g, _ in rows] == [True] * 3 + [False] * 5, "three gaps first, then five that match"
    assert sorted(int(f) for _, f in rows) == list(range(8)), "every row starts in a different slot"
    widths = [int(w) for w in re.findall(r'class="rank__fill" width="(\d+)"', html)]
    assert widths == sorted(widths, reverse=True) and widths[:3] == [92, 64, 41] and widths[3:] == [0] * 5
    assert html.count('class="rank__own"') == 3 and html.count("<b>Gap found</b>") == 3, "a gap is said in words, with an owner"
    assert "Demo data, not customer results" not in html and "rank__cap" in html and "worst first" in html, "the list carries a plain title, not a small-print note"


def test_the_outcome_board_is_words_only_with_equal_chips_and_no_line_through_them():
    html = render("small", SMALL)
    board = html[html.index('data-flap'):]
    assert not re.search(r"[$%\d]", text(board.split("</div>\n  <p class=\"scene__go\"")[0]).replace("100", "")), "no figure on the board"
    assert board.count('class="flap__row"') == 4 and board.count('class="flap__a"') == 4 and board.count('class="flap__b"') == 4 and board.count('class="flap__arrow"') == 4
    assert board.count(" becomes ") == 4, "a screen reader hears each row as old, becomes, new"
    for word in ("Many", "One", "By hand", "Automatic", "Unseen", "Flagged", "Found late", "Owned"):
        assert word in board
    css = strip(read(CSS / "plans.css"))
    assert "flap__f" not in css and "rotate:x 180deg" not in css and "backface-visibility" not in css, "the hinged card, and the line drawn through it, are gone"
    columns = re.search(r"\.flap__head,\.flap__row\{[^}]*grid-template-columns:([^;}]*)", css).group(1)
    assert columns == "minmax(0,1.2fr) minmax(0,1fr) 44px minmax(0,1fr)", "the two chip columns are the same width on every row, so the chips are even"


# ---- the assumptions are in the register, and the money stays inside the widget -----------------------------------------------------
def test_every_assumption_has_a_claims_row_and_is_labelled_example_or_demo():
    spec = importlib.util.spec_from_file_location("check_claims", ROOT / "scripts/check_claims.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows = {r.num: r for r in mod.parse(read(ROOT / "docs/CLAIMS_REGISTER.md"))}
    for n in (46, 47, 48, 49):
        assert n in rows and rows[n].state == "labelled", f"row {n} must exist and be labelled illustrative or demo"
    assert "$44,160" in rows[46].claim and "$3,680" in rows[46].claim and "invoices" in rows[46].evidence
    assert "150 hours a month" in rows[48].claim and "240 minutes each" in rows[48].claim and "interviews" in rows[48].evidence


def test_no_money_or_percent_outside_the_receipt_and_the_review_inputs():
    for slug in (SMALL, LARGE):
        assert not re.search(r"[$%]", json.dumps(page_data()[slug])), f"{slug}: the page words carry no figure"
    cards = read(THEME / "template-parts/section-paths.php")
    assert not re.search(r"[$%]", cards), "the home cards carry no money and no percent"
    large = read(THEME / "template-parts/plan-scenes-large.php")
    assert "$" not in re.sub(r"\$[a-z_]+|<\?php.*?\?>", "", large, flags=re.S), "the large page shows no money at all"
    small = read(THEME / "template-parts/plan-scenes-small.php")
    outside = small.split('<section class="sec sec--cream scene scene--mesh"')[1]
    assert "weam_usd" not in outside and not re.search(r"\$\d", outside), "money appears only in the receipt"
    for kind in ("small", "large"):
        words = text(re.sub(r'<span class="dsk__win">.*?</span></span>|<svg.*?</svg>', " ", stage(kind), flags=re.S))      # the words you can read: not the counter strip 0 to 5, not the arrow
        assert not re.search(r"[$%\d]", re.sub(r"Unit \d+|of 5 matched", "", words)), f"the animated pictures carry no figure about a customer (only unit labels): {words}"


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
    for needle in (".motion-ready .bill:not(.is-play)", ".motion-ready .flap:not(.is-play)", ".motion-ready .load:not(.is-play)", ".motion-ready .pain:not(.is-play)", ".rank.is-pre", ".gauge.is-pre", ".mesh.is-pre"):
        assert needle in css, needle
    for js in ("plan-small.js", "plan-large.js"):
        src = read(JS / js)
        assert "prefers-reduced-motion: reduce" in src and "IntersectionObserver" in src and "setAttribute('style'" not in src and "cssText" not in src
        assert not re.search(r"localStorage|sessionStorage|fetch\(|XMLHttpRequest|gsap|jquery", src, re.I)
    assert (CSS / "plans.css").exists() and "plans.css" in read(THEME / "inc/enqueue.php") and "is_page_template('page-templates/template-audience.php')" in read(THEME / "inc/enqueue.php")


def test_the_lite_mode_shows_every_scene_finished_and_stops_every_replay():
    css = strip(read(CSS / "plans.css"))
    lite = "\n".join(l for l in css.splitlines() if l.startswith(".is-lite"))
    for needle in (".is-lite .rcpt__sheet{translate:none!important;opacity:1!important}", ".is-lite .flap__arrow path{stroke-dashoffset:0!important}", ".is-lite .rank__row{translate:none!important}",
                   ".is-lite .gauge__arc{opacity:1!important}", ".is-lite .rank__own{opacity:1!important;scale:1!important}", ".is-lite .load__grow{scale:1 1!important}"):
        assert needle in lite, needle
    for sel in (".rcpt__sheet", ".rcpt__sheets i", ".mesh__edge", ".mesh__core", ".flap__b", ".flap__arrow path", ".load__grow", ".pain__i", ".pic *", ".rank__row", ".rank__fill", ".gauge__arc", ".odo__s", ".stage", ".aud h1 .w"):
        assert f".is-lite {sel}" in lite and "animation:none!important;transition:none!important" in lite, sel
    stage = strip(read(CSS / "stage.css"))
    assert ".is-lite .stage *" in stage and "transition:none!important" in stage


def test_a_card_inside_a_card_follows_the_concentric_corner_rule():
    css = strip(read(CSS / "plans.css"))
    assert "@supports (width:calc(clamp(0,(2 - 1 / 2) / (1 / 2),1) * 1px))" in css and ".flap__a,.flap__b,.rank__own,.load__stats>div{" in css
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
    assert 'class="rcpt__paper mono"' in read(THEME / "template-parts/plan-scenes-small.php") and "slashed-zero" in strip(read(CSS / "glass.css")).split(".mono")[1].split("}")[0], "the receipt is set in the code face: slashed zeros"
    assert "--red)" not in css.replace("stroke:var(--red)", "").replace("fill:var(--red)", "").replace("background:var(--red)", ""), "red appears only where something is wrong (a disagreeing line, hours nobody has, a gap found)"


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
        assert "close look disappears" not in blob, slug
        assert all(words(x) <= 14 for x in d["pain"]), slug
        assert words(d["result_h"]) <= 9 and words(d["pain_h"]) <= 10 and words(d["gets_h"]) <= 10
        assert 120 <= len(d["seo_desc"]) <= 165 and len(d["seo_title"]) <= 70, slug
    for f in ("plan-scenes-small.php", "plan-scenes-large.php", "plan-stage.php", "section-paths.php"):
        src = read(THEME / "template-parts" / f)
        assert not re.search("[–—]", src) and not banned.search(src), f
    assert "100" in page_data()[SMALL]["h1"] and "100" in page_data()[LARGE]["h1"], "the size is in the headline: it is what a visitor searches for"


# ---- the home cards and the colour rhythm of the home page ---------------------------------------------------------------------------------------
def test_the_home_cards_tell_problem_fix_result_on_the_cream_page_so_two_yellows_never_touch():
    cards = read(THEME / "template-parts/section-paths.php")
    assert '<section class="sec sec--cream" id="scale">' in cards
    assert cards.count('<dl class="path__story">') == 2 and cards.count("<dt>Problem</dt>") == 2 and cards.count("<dt>Fix</dt>") == 2 and cards.count("<dt>Result</dt>") == 2
    assert cards.count('class="go"') == 2 and "path__lead" not in cards
    glass = strip(read(CSS / "glass.css"))
    assert ".home #scale" not in glass and ".path__story" in glass
    front = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", read(THEME / "front-page.php"))
    bands = ["yellow"]                                                                    # the hero box
    for part in front[1:]:
        m = re.search(r'<section class="sec sec--(\w+)', read(THEME / "template-parts" / f"{part}.php"))
        bands.append(m.group(1) if m else "marquee")                                      # the marquee is not a band: it is its own black strip
    assert all(a != b for a, b in zip(bands, bands[1:])), f"two neighbouring bands share a colour: {bands}"
    assert bands[:3] == ["yellow", "cream", "yellow"]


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


# ---- the hook band: a plan tag, a headline that lands word by word, a held beat, then the rest ---------------------------------------------------------------------------------
def test_the_hook_band_has_a_plan_tag_a_word_by_word_headline_the_sentence_the_answer_and_the_buttons_in_that_order():
    tpl = read(THEME / "page-templates/template-audience.php")
    order = [tpl.index(k) for k in ("class=\"crumbs\"", "aud__tag", "<h1>", "sec__lead", "class=\"answer\"", "weam_ctas('plan-hero')", "aud__stage")]
    assert order == sorted(order)
    assert "weam_words(" in tpl and "plan-stage" in tpl
    out = php("echo weam_words('One finance system <b>for</b> up to 100 locations');")
    assert out == '<span class="w">One</span> <span class="w">finance</span> <span class="w">system</span> <span class="w">&lt;b&gt;for&lt;/b&gt;</span> <span class="w">up</span> <span class="w">to</span> <span class="w">100</span> <span class="w">locations</span>', "one span per word, the words escaped, a plain space between"
    for slug in (SMALL, LARGE):
        assert len(page_data()[slug]["h1"].split()) <= 9, "the word delays cover nine words"
    css = strip(read(CSS / "plans.css"))
    gated = media_block(css, "@media (prefers-reduced-motion:no-preference){")
    assert "main>.sec.aud:first-child h1{animation:none}" in gated and re.search(r"\.aud h1 \.w\{animation:p-word \.7s var\(--ease-out\) calc\(\.45s \+ var\(--i,0\) \* \.1s\) backwards\}", gated)
    assert len(re.findall(r"\.aud h1 \.w:nth-child\((\d)\)\{--i:(\d)\}", gated)) == 8
    d = {k: float(v) for k, v in re.findall(r"main>\.sec\.aud:first-child \.(sec__lead|answer|ctas|stage|aud__tag)\{animation:p-rise [\d.]+s var\(--ease-out\) ([\d.]+)s backwards\}", gated)}
    assert set(d) == {"sec__lead", "answer", "ctas", "stage", "aud__tag"}
    landed = 0.45 + 8 * 0.1 + 0.7                                   # the ninth word of the headline has landed
    assert d["aud__tag"] < 0.45 < d["stage"] < landed and d["sec__lead"] >= landed + 0.15, "the tag first, the picture while the headline lands, then a held beat before the sentence"
    assert d["sec__lead"] < d["answer"] < d["ctas"], "the sentence, then the answer, then the buttons"
    assert d["ctas"] + 0.8 <= 3.5, "the whole sequence is over in three and a half seconds"
    assert re.search(r"\.aud h1\{[^}]*font-size:clamp\(46px,6\.4vw,92px\)", css) and re.search(r"\.aud \.answer\{[^}]*border-left:6px solid var\(--yellow\)", css), "a bigger headline, and the answer as a callout, so there is a clear first, second and third read"
    assert "@keyframes p-word{from{opacity:0;translate:0 .55em}}" in gated


# ---- the animated picture beside the headline ---------------------------------------------------------------------------------------------------------------------------------
def stage(kind: str) -> str:
    return php(f"$args=['kind'=>'{kind}']; include '{(THEME / 'template-parts/plan-stage.php').as_posix()}';")


def test_each_plan_page_has_its_own_animated_stage_printed_in_its_final_frame_and_labelled_as_one_picture():
    desk, grid = stage("small"), stage("large")
    assert desk.count('data-stage="desk"') == 1 and grid.count('data-stage="grid"') == 1
    for html in (desk, grid):
        assert 'role="img"' in html and re.search(r'aria-label="An animation\.', html) and html.count("<svg") <= 1
        assert "style=" not in html and "<script" not in html and "<img" not in html and "href=" not in html
        assert not re.search(r"[$%]", html) and "random" not in html and "dot" not in html.lower().replace("dotted", "")
    assert desk.count('class="dsk__row dsk__row--') == 5 and desk.count(" is-ok") == 6, "five rows and the button, all in their finished state"
    assert "Deposit short" in desk and "Approve" in desk and "Nothing posts until you approve." in desk
    assert grid.count('<i class="gt') == 40 and grid.count("gt--f") == 3, "forty tiles, three of them flagged"
    assert grid.count('class="gd__msg') == 3 and "Every gap owned" in grid
    assert "slot-art" not in read(THEME / "inc/template-tags.php")


def test_the_stage_is_driven_by_script_but_finished_without_it_and_never_loops_in_css():
    css, js = strip(read(CSS / "stage.css")), read(JS / "stage.js")
    gated = media_block(css, "@media (prefers-reduced-motion:no-preference){")
    outside = css.replace(gated, "")
    assert "infinite" not in css and "@keyframes" not in css and "animation" not in css, "no CSS loop: the script replays the story"
    assert "transition" not in outside.replace(".is-lite .stage *", "").replace("transition:none!important", ""), "every transition sits inside the motion gate"
    assert not re.search(r"rgba\(|#[0-9A-Fa-f]{3,8}\b|\b1px (?:solid|dashed|dotted)|radial-gradient|filter:blur", css)
    for m in re.finditer(r"box-shadow:([^;}]*)", css):
        assert all(c.startswith("var(--sh") for c in re.findall(r"rgb\(([^)]*)\)", m.group(1))), m.group(0)
    for needle in ("prefers-reduced-motion: reduce", "IntersectionObserver", "visibilitychange", "is-lite", "document.hidden", "is-snap"):
        assert needle in js, needle
    assert "setAttribute('style'" not in js and "cssText" not in js and not re.search(r"localStorage|sessionStorage|fetch\(|XMLHttpRequest|gsap|jquery|setInterval", js, re.I)
    assert "if (reduce || !('IntersectionObserver' in window)) return;" in js, "reduced motion: the finished frame is all there is"
    enq = read(THEME / "inc/enqueue.php")
    assert "css/stage.css" in enq and "js/stage.js" in enq and enq.index("plans.css") < enq.index("stage.css"), "loaded after plans.css, on the plan template only"
    assert enq.index("template-audience.php") < enq.index("stage.css")


def test_the_two_stories_end_on_the_printed_frame_and_the_desk_counts_to_five():
    js = read(JS / "stage.js")
    desk = js[js.index("function desk(el)"):js.index("/* ---- over 100 locations: the grid ---- */")]
    assert "count(rows.length)" in desk and "btn.classList.add('is-ok')" in desk and "mark(r, 'is-ok')" in desk, "finish() puts back the printed frame: every row ticked, the button approved, five of five"
    grid = js[js.index("function grid(el)"):]
    assert "COLS = 8" in grid and "i % COLS === c" in grid and "SWEEP = 2400" in grid and "flagged" in grid
    css = strip(read(CSS / "stage.css"))
    assert ".gd__beam{transition:none}" in css and "translate:-100% 0" in css, "the beam sweeps by its own width, whatever the column"
    assert css.count("repeat(8,minmax(0,1fr))") == 1
