"""
FILE: tests/qa/test_redesign.py
DOES: Guards for the weam|FinanceOS redesign: the brand name, no dashes, no purple, the funnel order, the two plan pages, the Sections navigator with Home first,
      the back-to-top button, the team, the image slots and their brief, and a stylesheet rule for every class a template prints.
HOLDS: Offline checks only (files and PHP output), so they run everywhere including CI. The live look of the page is checked by the browser tests and by a person.
"""
import json
import re
import subprocess

import pytest
from qa_helpers import ROOT, find_php, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
PLUGINS = ROOT / "wordpress/wp-content/plugins"
MU = ROOT / "wordpress/wp-content/mu-plugins"
CSS = THEME / "assets/css"
BRAND = "weam|FinanceOS"


def site_files(*suffixes: str):
    for base in (THEME, PLUGINS, MU):
        for p in base.rglob("*"):
            if p.is_file() and p.suffix in suffixes and "assets/logos" not in p.as_posix():
                yield p


def php_json(code: str):
    php = find_php()
    if not php:
        pytest.skip("PHP not installed")
    stubs = ("define('ABSPATH','x'); function apply_filters($t,$v){return $v;} function sanitize_title($s){return strtolower(preg_replace('/[^A-Za-z0-9]+/','-',$s));} "
             "function add_action(){} function add_filter(){} function register_nav_menus(){} function get_nav_menu_locations(){return [];} function esc_html($s){return $s;} "
             "function esc_attr($s){return $s;} function esc_url($s){return $s;} function home_url($p=''){return $p;} function sanitize_email($s){return $s;} function is_email($s){return true;} "
             "function wp_strip_all_tags($s){return $s;} ")
    r = subprocess.run([php, "-r", stubs + code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


# ---- words and brand -------------------------------------------------------------------------------------------
def test_no_dash_characters_anywhere_on_the_site():
    """The owner's rule: no em dash. The en dash and every way of writing either one (entity, number, CSS escape) are out too."""
    bad = re.compile("—|–|&mdash;|&ndash;|&#8212;|&#8211;|&#x2014;|&#x2013;|\\\\2014|\\\\2013|\\\\u2014|\\\\u2013", re.I)
    hits = []
    for p in site_files(".php", ".js", ".css", ".json", ".html", ".txt"):
        for n, line in enumerate(read(p).splitlines(), 1):
            if bad.search(line):
                hits.append(f"{p.relative_to(ROOT).as_posix()}:{n}")
    for p in (ROOT / "infra/wordpress/bootstrap.sh", ROOT / "services/integrations/data/integrations.json", ROOT / "docs/IMAGE_SLOTS.md"):
        for n, line in enumerate(read(p).splitlines(), 1):
            if bad.search(line):
                hits.append(f"{p.relative_to(ROOT).as_posix()}:{n}")
    assert not hits, f"dash characters found: {hits[:10]}"


def test_the_brand_is_weam_pipe_financeos_in_the_header_footer_titles_and_site_name():
    header, footer = read(THEME / "header.php"), read(THEME / "footer.php")
    for part in (header, footer):
        assert 'aria-label="weam|FinanceOS home"' in part
        assert '<?php echo weam_brand_mark(); ?><span class="brand__bar" aria-hidden="true"></span><span class="brand__os">FinanceOS</span>' in part, "the logo (or the word), a hairline, then FinanceOS"
    boot = read(ROOT / "infra/wordpress/bootstrap.sh")
    assert '--title="weam|FinanceOS"' in boot and 'wp option update blogname "weam|FinanceOS"' in boot
    assert "Theme Name: weam|FinanceOS" in read(THEME / "style.css")
    data = read(THEME / "inc/page-data.php")
    assert "| Weam'" not in data and data.count("| weam|FinanceOS'") >= 10


def test_the_wordmark_shows_the_owners_weam_logo_and_falls_back_to_the_word():
    helper = read(THEME / "inc/template-tags.php")
    assert "weam_logo_url('company', 'weam')" in helper and 'class="brand__logo" src="' in helper and 'alt=""' in helper, "the logo is decoration: the link already says weam|FinanceOS home"
    assert '<span class="brand__w">weam</span>' in helper, "the plain word stays as the fallback when the file is missing"
    assert (ROOT / "logos/company/weam.avif").exists(), "the owner's own logo file"
    css = read(CSS / "base.css")
    assert re.search(r"\.brand__os\{font:400 \d+px/1 var\(--font-serif\)", css), "FinanceOS in a regular-weight serif, not bold"
    assert re.search(r"\.site-footer \.brand__logo\{[^}]*background:var\(--paper\)", css), "the logo is black: on the dark footer it sits on a light plate"


def test_the_site_describes_a_service_not_a_product():
    """Words a visitor reads never call it a platform or a product (the URL /platform/ stays so links do not break)."""
    code = ("require '" + (THEME / "inc/page-data.php").as_posix() + "'; require '" + (THEME / "inc/content-data.php").as_posix() + "'; "
            "foreach (['home','platform','solutions','up-to-100-locations','over-100-locations','integrations','security','request-a-pilot','book-a-call','case-studies','about','privacy','terms'] as $s) { $o['page-'.$s]=weam_page_data($s); } "
            "$o['faq']=weam_default_faq(); $o['how']=weam_how_steps(); $o['sections']=weam_sections(); $o['cards']=weam_default_command_cards(); $o['trust']=weam_trust_pillars(); echo json_encode($o);")

    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)

    text = " ".join(s for s in strings(php_json(code)) if not s.startswith("/"))
    text = re.sub(r"\(/[a-z0-9/-]*\)", "", text)
    text = text.replace("Product names and logos", "Names and logos")                                       # the legal line about other companies' trademarks
    hits = re.findall(r".{30}\b(?:platform|product)s?\b.{20}", text, re.I)
    assert not hits, hits[:5]
    for rel in ("template-parts/section-paths.php", "template-parts/section-how.php", "template-parts/section-command-cards.php", "template-parts/footer-trend.php", "template-parts/section-final-cta.php", "template-parts/hero-connect.php"):
        body = re.sub(r"<\?php.*?\?>", "", re.sub(r"/\*.*?\*/", "", read(THEME / rel), flags=re.S), flags=re.S)
        assert not re.search(r"\b(platform|product)\b", re.sub(r"<[^>]+>", " ", body), re.I), rel


def test_page_text_uses_none_of_the_banned_buzzwords():
    banned = r"\b(leverag\w+|synerg\w+|seamless\w*|robust|holistic|unlock\w*|empower\w*|turnkey|streamline\w*|utiliz\w+|world-class|best-in-class|cutting-edge|revolutionary)\b"
    for rel in ("inc/content-data.php", "inc/page-data.php", "inc/hero-data.php"):
        text = re.sub(r"/\*.*?\*/", "", read(THEME / rel), flags=re.S)
        assert not re.search(banned, text, re.I), rel


# ---- colour and type -------------------------------------------------------------------------------------------
def test_stylesheets_name_none_of_the_old_palette_or_fonts():
    for p in CSS.glob("*.css"):
        text = read(p)
        assert not re.search(r"var\(--(coral|butter|wine|blush|flag)\b", text), p.name
        assert not re.search(r"Anton|Montserrat|#EE3D50|#F8EDA0|#2A0A12", text, re.I), p.name


def test_only_one_font_family_is_used():
    text = read(CSS / "tokens.css")
    families = set(re.findall(r"@font-face\{font-family:'([^']+)'", text))
    assert families == {"Schibsted Grotesk", "Tinos"}, "Schibsted Grotesk for everything, Tinos for the FinanceOS wordmark only"


# ---- structure -------------------------------------------------------------------------------------------------
def test_sections_navigator_has_home_first_and_is_printed_above_the_footer_on_every_page():
    sections = php_json("require '" + (THEME / "inc/content-data.php").as_posix() + "'; echo json_encode(weam_sections());")
    assert sections[0][0] == "Home" and sections[0][1] == "/", "the Home card comes first"
    assert len(sections) >= 7 and len({s[1] for s in sections}) == len(sections)
    footer = read(THEME / "footer.php")
    assert footer.index('class="sections-nav"') < footer.index('<footer class="site-footer">') and footer.index("</main>") < footer.index('class="sections-nav"')
    assert "sections-nav__card--home" in footer and "$i === 0" in footer, "only the first card is the Home card"
    assert "/solutions/up-to-100-locations/" in footer and "/solutions/over-100-locations/" in footer
    first_link = footer.index("<strong>Services</strong>")
    assert footer.index(">Home</a>", first_link) < footer.index("All services"), "Home is also the first link in the footer column"


def test_the_back_to_top_button_is_a_plain_link_to_the_top_with_an_enhancement_script():
    header, footer, js = read(THEME / "header.php"), read(THEME / "footer.php"), read(THEME / "assets/js/motion.js")
    assert '<body id="top"' in header and "data-top-sentinel" in header
    assert re.search(r'<a class="to-top" href="#top" data-to-top aria-label="Back to top">', footer)
    assert "data-to-top" in js and "scrollTo" in js and "prefers-reduced-motion" in js and "is-hidden" in js
    css = read(CSS / "base.css")
    assert re.search(r"\.to-top\{position:fixed;right:", css), "the button sits on the right side"


def test_each_plan_page_is_a_funnel_with_a_hook_two_ctas_and_a_close():
    tpl = read(THEME / "page-templates/template-audience.php")
    assert tpl.count("weam_ctas(") == 2, "the hook band and the closing band each carry the two calls to action"
    order = [tpl.index(k) for k in ("<h1>", "pain_h", "gets_h", "steps_h", "includes_h", "Questions at your size", "close_h")]
    assert order == sorted(order), "hook, problem, what you get, how it starts, what is included, questions, close"
    for slug in ("up-to-100-locations", "over-100-locations"):
        d = php_json("require '" + (THEME / "inc/page-data.php").as_posix() + f"'; echo json_encode(weam_page_data('{slug}'));")
        assert d["h1"] and len(d["h1"].split()) <= 9, f"{slug}: the hook is short"
        assert len(d["pain"]) >= 3 and len(d["gets"]) == 3 and len(d["steps"]) == 3 and len(d["faq"]) >= 4 and d["other"]
        assert 40 <= len(d["answer"].split()) <= 60, slug
    assert "template-audience.php" in read(ROOT / "infra/wordpress/bootstrap.sh")
    boot = read(ROOT / "infra/wordpress/bootstrap.sh")
    assert 'mkc "Up to 100 locations" "up-to-100-locations"' in boot and 'mkc "Over 100 locations" "over-100-locations"' in boot


def test_the_hero_hooks_are_short_and_the_home_page_has_one_h1():
    hero = read(THEME / "template-parts/hero-connect.php")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", hero, re.S).group(1)
    for cls in ("hl__b", "hl__a"):                                       # the before line and the after line: one is on screen at a time
        assert len(re.sub(r"<[^>]+>", "", re.search(rf'<span class="{cls}">(.*?)</span>', h1).group(1)).split()) <= 9, cls
    front = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", read(THEME / "front-page.php"))
    assert sum(read(THEME / "template-parts" / f"{f}.php").count("<h1") for f in front) == 1


def test_the_team_section_and_the_tools_wall_are_gone_from_the_home_page_and_the_team_from_the_site():
    """The owner asked for both to be removed entirely. The connector wall stays only on its own /integrations/ page, under a different heading."""
    assert not (THEME / "template-parts/section-team.php").exists()
    for p in site_files(".php", ".css", ".js"):
        text = read(p)
        assert "weam_team" not in text and "section-team" not in text, p.name
        assert not re.search(r"\.(team|person)\b", text) if p.suffix == ".css" else True, p.name
    assert "Works with the tools you already pay for" not in "".join(read(p) for p in site_files(".php"))
    assert "weam_catalogue" in read(THEME / "page-templates/template-integrations.php") or "section-integrations-wall" in read(THEME / "page-templates/template-integrations.php")


def test_every_image_space_is_listed_in_the_image_brief_with_its_motion():
    brief = read(ROOT / "docs/IMAGE_SLOTS.md")
    files = set()
    for p in THEME.rglob("*.php"):
        files |= set(re.findall(r"weam_slot\('([^'$]+)'", read(p)))
    files |= set(re.findall(r"'slot'\s*=>\s*'([^']+)'", read(THEME / "inc/page-data.php")))
    files -= {"team-style-guide.jpg", "how-style-guide.png"}                # the style-guide specimens
    assert len(files) >= 2
    for f in sorted(files):
        assert f"`{f}`" in brief, f"{f} is an image space but docs/IMAGE_SLOTS.md does not say what to put there"
    for must in ("Motion", "aspect", "alt text"):
        assert must.lower() in brief.lower()


def test_an_image_space_reserves_its_box_and_never_shows_a_broken_image():
    helper = read(THEME / "inc/template-tags.php")
    assert "is_readable($path)" in helper and "width=\"%d\" height=\"%d\"" in helper and 'loading="lazy"' in helper
    css = read(CSS / "sections.css")
    assert re.search(r"\.slot\{[^}]*aspect-ratio:var\(--ar,4/5\)", css), "the box has a ratio before any picture exists"


def test_every_class_a_template_prints_has_a_stylesheet_rule():
    css = "".join(re.sub(r"/\*.*?\*/", "", read(p), flags=re.S) for p in CSS.glob("*.css"))
    defined = set(re.findall(r"\.([a-z][a-z0-9_-]*)", css))
    js_only = {"is-in", "is-hidden", "is-match", "motion-ready", "is-recommended", "is-over", "is-error", "is-busy"}
    missing = {}
    for p in list(THEME.rglob("*.php")) + list((THEME / "assets/js").glob("*.js")):
        if "style-guide" in p.name:
            continue
        for attr in re.findall(r'class="([^"]*)"', read(p)):
            for tok in re.sub(r"<\?.*?\?>", " ", attr).split():
                if re.fullmatch(r"[a-z][a-z0-9_-]*[a-z0-9]", tok) and tok not in defined and tok not in js_only and not tok.startswith(("wp-", "page-id", "postid", "logged")):
                    missing.setdefault(tok, set()).add(p.name)
    assert not missing, f"classes used by templates with no CSS rule: { {k: sorted(v) for k, v in missing.items()} }"


def test_no_script_library_or_third_party_request_was_added_by_the_redesign():
    for p in (THEME / "assets/js").glob("*.js"):
        text = read(p)
        assert not re.search(r"gsap|ScrollTrigger|jquery|lottie|framer", text, re.I), p.name
        assert not re.search(r"https?://(?!www\.w3\.org)", re.sub(r"/\*.*?\*/", "", text, flags=re.S)) or p.name in {"analytics.js", "config.js"}, p.name
    enq = read(THEME / "inc/enqueue.php")
    assert "motion.js" in enq and "gsap" not in enq.lower()


def test_no_stylesheet_hides_content_without_script_and_reveals_are_motion_gated():
    base = read(CSS / "base.css")
    for m in re.finditer(r"\[data-reveal\]\s*\{[^}]*opacity:0", base):
        before = base[:m.start()]
        assert before.rstrip().endswith(".motion-ready") or ".motion-ready" in base[max(0, m.start() - 20):m.start() + 20], "reveal start state must need html.motion-ready"
    assert "@media (prefers-reduced-motion:no-preference){" in base and re.search(r"@media \(prefers-reduced-motion:reduce\)\{\*\{animation-duration:\.01ms!important", base)


@pytest.mark.parametrize("slug", ["home", "platform", "solutions", "up-to-100-locations", "over-100-locations", "security", "about"])
def test_page_data_has_no_money_amounts_or_percentages_outside_labelled_demo_figures(slug):
    d = php_json("require '" + (THEME / "inc/page-data.php").as_posix() + f"'; echo json_encode(weam_page_data('{slug}'));")
    assert not re.search(r"[$%]", json.dumps(d)), slug
