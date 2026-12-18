"""
FILE: tests/qa/test_content.py
DOES: Tests the home-page content layer (Tasks 3.1-3.3): claims discipline, copy rules, calculator-to-copy consistency, tabs, FAQ structured data,
      editable content in wp-admin with array fallbacks, and that every internal link on the main pages works.
HOLDS: Static scans of site text for forbidden claims and buzzwords, register-vs-site number checks, tests of scripts/check_claims.py, live Chrome tests of the
      tier tabs (keyboard, ?size=, calculator follow), FAQ JSON-LD against visible text, WP-CLI edits that must change the home page, a link crawler.
"""
import asyncio
import json
import os
import re
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import httpx
import pytest
from qa_helpers import ROOT, find_php, load_script, read, wp_cli

probe = load_script("browser_probe")
claims = load_script("check_claims")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")


def site_sources():
    """Every file whose text a visitor can see: templates, content arrays, scripts, catalogue data."""
    files = [p for p in THEME.rglob("*") if p.suffix in {".php", ".js"} and "assets/logos" not in p.as_posix()]
    files += [ROOT / "services/integrations/data/integrations.json"]
    return files


# ---- 3.1 claims discipline -------------------------------------------------------------------------------------
FORBIDDEN = [
    (r"\b70\s*\+", "'70+' connectors (the register says it is NOT used)"), (r"\b324\b", "324 capabilities (the site says '300+', as a floor)"),
    (r"SOC ?[12]|SOC-aligned", "SOC claim"), (r"ISO ?27001", "ISO 27001"), (r"\bHIPAA\b", "HIPAA"), (r"\bPCI\b", "PCI"),
    (r"GDPR[- ]compliant|fully compliant", "compliance claim"), (r"\bcertified\b", "certified"), (r"\bguarantee[sd]?\b", "guarantee"),
    (r"24-36 months", "backfill promise"), (r"in 14 days|14-day", "14-day promise"), (r"110 hours", "110 hours"),
    (r"bank-grade|military-grade|enterprise-grade", "grade claim"), (r"#1\b|number one|best-in-class|world-class|industry-leading", "superlative"),
    (r"\b(award|patent)[- ]?(winning|pending)\b", "award/patent claim"), (r"trusted by|loved by|\d[\d,]*\+? (customers|brands|franchisors)", "customer-count claim"),
    (r"\b99\.\d+% uptime|SLA\b", "uptime claim"),
]


@pytest.mark.parametrize("pattern,why", FORBIDDEN)
def test_site_text_never_makes_an_unevidenced_claim(pattern, why):
    hits = []
    for f in site_sources():
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if line.lstrip().startswith(("//", "*", "/*", "#")):
                continue
            if re.search(pattern, line, re.I):
                hits.append(f"{f.relative_to(ROOT).as_posix()}:{n}")
    assert not hits, f"{why} appears in {hits}; see docs/CLAIMS_REGISTER.md"


BUZZ = r"\b(leverag\w+|synerg\w+|seamless\w*|cutting-edge|revolutionary|robust|holistic|game-chang\w+|unlock\w*|empower\w*|next-gen\w*|turnkey|paradigm|disrupt\w*)\b"


def test_copy_uses_plain_words():
    """Voice rule: plain words, numbers, no jargon (docs/CONVERSION_STRATEGY.md)."""
    bad = []
    for f in [THEME / "inc/content-data.php", THEME / "inc/hero-data.php"] + list((THEME / "template-parts").glob("*.php")) + list((THEME / "page-templates").glob("*.php")):
        for m in re.finditer(BUZZ, read(f), re.I):
            bad.append(f"{f.name}: {m.group(0)}")
    assert not bad, bad


def _money_and_units(text: str) -> set[str]:
    found = set(re.findall(r"\$[\d][\d,.]*[KMB]?", text))
    found |= set(re.findall(r"\b\d+%\s*(?:commingling)?", text))
    found |= set(re.findall(r"\b\d+-(?:way|day|week)\b", text))
    found |= set(re.findall(r"\b\d[\d,]* units\b", text))
    return {f.strip() for f in found}


def test_every_figure_in_the_copy_is_in_the_claims_register():
    register = read(ROOT / "docs/CLAIMS_REGISTER.md")
    missing = []
    for f in (THEME / "inc/content-data.php", THEME / "inc/hero-data.php"):
        text = re.sub(r"/\*.*?\*/", "", read(f), flags=re.S)
        for fig in sorted(_money_and_units(text)):
            if fig not in register:
                missing.append(f"{f.name}: {fig}")
    assert not missing, f"figures with no row in docs/CLAIMS_REGISTER.md: {missing}"


def test_hero_screen_and_cards_are_labelled_as_demo_or_example():
    assert "Demo data" in read(THEME / "template-parts/hero-connect.php")
    assert "examples on demo data" in read(THEME / "footer.php"), "the one disclaimer lives in the footer, not in small print beside each figure"
    assert "Illustrative" in read(THEME / "template-parts/section-calculator.php")


def test_the_calculator_default_view_equals_what_the_service_computes():
    from calculator_service.config import Settings
    from calculator_service.logic import estimate
    from calculator_service.schemas import EstimateIn
    calc = read(THEME / "template-parts/section-calculator.php")
    rows = re.findall(r"\['(locations|avg_unit_revenue|royalty_rate_pct|close_days)', '[^']+', [\d.]+, [\d.]+, [\d.]+, ([\d.]+), '([^']+)'", calc)
    assert len(rows) == 4, "the four slider rows in section-calculator.php must be readable"
    defaults = {k: float(v) for k, v, _ in rows}
    shown = {k: s for k, _, s in rows}
    assert shown == {"locations": "120", "avg_unit_revenue": "$900,000", "royalty_rate_pct": "6%", "close_days": "20"}, "the printed default labels must match the slider values"
    result = estimate(EstimateIn(locations=int(defaults["locations"]), avg_unit_revenue=defaults["avg_unit_revenue"],
                                 royalty_rate_pct=defaults["royalty_rate_pct"], close_days=int(defaults["close_days"])), Settings())
    assert result["annual_leakage_usd"] == 64800, "the default scenario is 120 units x $900K x 6% x 1%"
    big = re.search(r'data-out="leak">(\$[\d,]+)<', calc).group(1)
    assert big == f"${result['annual_leakage_usd']:,}", "the figure printed before any script runs must equal the service's answer"
    rng = re.search(r'data-out="range">Likely range (\$[\d,]+) to (\$[\d,]+)<', calc).groups()
    assert rng == (f"${result['annual_leakage_low_usd']:,}", f"${result['annual_leakage_high_usd']:,}")
    note = re.search(r'data-out="note">([^<]+)<', calc).group(1)
    assert note.strip().rstrip(".") == result["disclaimer"].rstrip("."), "the printed note must be the service's own disclaimer"


def test_the_leak_strip_quotes_no_figure_and_asks_three_questions():
    strip = read(THEME / "template-parts/section-leak-strip.php")
    data = read(THEME / "inc/content-data.php")
    qs = re.search(r"function weam_leak_questions\(\): array\s*\{\s*return \[(.*?)\];", data, re.S).group(1)
    assert len(re.findall(r"'[^']+\?'", qs)) == 3
    words = re.sub(r"<\?php.*?\?>|<[^>]*>", " ", strip.split("?>", 1)[1], flags=re.S)
    assert not re.search(r"[$%]|\d", qs + words), "the leak strip must not quote any figure (the owner asked for none)"
    assert "weam_leak_stats" not in strip + data


# ---- the launch gate ---------------------------------------------------------------------------------------------
REGISTER_SAMPLE = """| # | Claim | Where used | Status now | Evidence | Safe wording |
|---|---|---|---|---|---|
| 1 | A | hero | verified 2026-01-02 (report.pdf) | done | x |
| 2 | B | cards | demo data | n/a | label |
| 3 | C | pricing | target, not measured | study | x |
| 4 | D | not used | unverified | study | x |
| 5 | E | Do not use anywhere | unverified | study | x |
"""


def test_claims_gate_parses_classifies_and_blocks_only_site_claims_without_evidence():
    rows = claims.parse(REGISTER_SAMPLE)
    assert [r.state for r in rows] == ["verified", "labelled", "unverified", "unverified", "unverified"]
    assert [r.used for r in rows] == [True, True, True, False, False]
    assert [r.num for r in claims.blockers(rows)] == [3]


def test_claims_register_is_well_formed_and_the_gate_reports_the_open_items(capsys):
    rows = claims.parse(read(ROOT / "docs/CLAIMS_REGISTER.md"))
    assert [r.num for r in rows] == list(range(1, len(rows) + 1)), "rows must be numbered 1..n without gaps"
    assert all(r.claim and r.status and r.evidence and r.safe for r in rows)
    assert claims.main([]) == 0
    assert "unverified" in capsys.readouterr().out
    assert claims.main(["--launch"]) == (1 if claims.blockers(rows) else 0), "--launch must fail while any site claim lacks evidence"


# ---- 3.2 the two plan cards ------------------------------------------------------------------------------------
def test_catalogue_counts_are_a_floor_and_always_called_a_catalogue():
    """The capability catalogue is a working draft. The site may say "300+" and "23 modules" only as a catalogue figure, never as a count of live features."""
    for f in site_sources():
        text = f.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"\b23 modules\b", text.replace("\n", " ")) and "content-data.php" not in f.as_posix():
            assert re.search(r"catalogue", text, re.I), f"{f.name} says '23 modules' without naming the catalogue"
    data = read(THEME / "inc/content-data.php")
    assert re.search(r"function weam_catalogue_floor\(\): int \{\s*return 300;", data), "the floor must stay below the catalogue's real count (324 in the December 2026 draft)"
    assert "working draft" in read(THEME / "footer.php"), "the catalogue is described as a working draft once, in the footer"


def test_two_plan_cards_sit_right_after_the_hero_and_are_never_tabs_or_a_table():
    php = read(THEME / "template-parts/section-paths.php")
    assert "<script" not in php, "no inline script: a strict Content-Security-Policy must be possible"
    assert php.count('data-path="small"') == 1 and php.count('data-path="large"') == 1
    assert "role=\"tab\"" not in php and "<table" not in php
    assert "/solutions/up-to-100-locations/" in php and "/solutions/over-100-locations/" in php
    assert php.count('class="go"') == 2, "each card carries exactly one link, to its own plan page: no second action, nothing nested"
    front = read(THEME / "front-page.php")
    parts = re.findall(r"'((?:hero-connect|section-[a-z-]+))'", front)
    assert parts[:2] == ["hero-connect", "section-paths"], parts
    assert parts == ["hero-connect", "section-paths", "section-leak-strip", "section-how", "section-command-cards",
                     "section-calculator", "section-pilot-path", "section-trust", "section-faq", "section-marquee", "section-final-cta"], "the funnel order is part of the design"
    footer = read(THEME / "footer.php")
    assert "section-final-cta" not in footer and "site-footer__stage" not in footer, "the footer is its picture on its own: nothing is printed on top of it"
    assert "section-team" not in front and "section-integrations-wall" not in front, "the owner removed the team and the tools wall from the home page"
    js = read(THEME / "assets/js/tiers.js")
    for key in ("data-path", "size", "weam:calc-input", "is-match"):
        assert key in js


@live
@pytest.mark.parametrize("path", ["/", "/solutions/"])
def test_both_plan_cards_are_in_the_page_and_each_links_to_its_own_plan(path):
    html = httpx.get(f"{BASE}{path}?nocache=1").text
    assert html.count('data-path="small"') == 1 and html.count('data-path="large"') == 1 and 'role="tab"' not in html
    assert "/solutions/up-to-100-locations/" in html and "/solutions/over-100-locations/" in html


@live_browser
def test_calculator_picks_the_tab_until_the_visitor_chooses_one():
    async def go():
        out = {}
        async with probe.Browser() as b:
            page = await b.new_page(1280, 900)
            await page.goto(f"{BASE}/?nocache=1", settle_ms=800)
            sel = "document.getElementById('tab-large').getAttribute('aria-selected')"
            slide = "(v) => { const i = document.querySelector('[name=locations]'); i.value = v; i.dispatchEvent(new Event('input', {bubbles: true})); }"
            out["initial"] = await page.evaluate(sel)
            await page.evaluate(f"({slide})(300)")
            out["after_300"] = await page.evaluate(sel)
            await page.evaluate(f"({slide})(60)")
            out["after_60"] = await page.evaluate(sel)
            await page.evaluate("document.getElementById('tab-large').click()")
            await page.evaluate(f"({slide})(40)")
            out["after_user_choice"] = await page.evaluate(sel)
        return out

    assert asyncio.run(go()) == {"initial": "false", "after_300": "true", "after_60": "false", "after_user_choice": "true"}


# ---- FAQ structured data ---------------------------------------------------------------------------------------
class _Faq(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pairs, self.ld, self._mode, self._q, self._a, self._in_faq = [], [], None, "", "", False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section" and a.get("id") == "faq":
            self._in_faq = True                                 # other disclosures on the page (the calculator's "how this is calculated") are not FAQ items
        if tag == "script" and a.get("type") == "application/ld+json":
            self._mode = "ld"
            self.ld.append("")
        elif tag == "summary" and self._in_faq:
            self._mode, self._q = "q", ""
        elif tag == "p" and self._mode == "after_q":
            self._mode, self._a = "a", ""

    def handle_endtag(self, tag):
        if tag == "section":
            self._in_faq = False
        if tag == "summary" and self._mode == "q":
            self._mode = "after_q"
        elif tag == "p" and self._mode == "a":
            self.pairs.append((" ".join(self._q.split()), " ".join(self._a.split())))
            self._mode = None
        elif tag == "script" and self._mode == "ld":
            self._mode = None

    def handle_data(self, data):
        if self._mode == "ld":
            self.ld[-1] += data
        elif self._mode == "q":
            self._q += data
        elif self._mode == "a":
            self._a += data


def faq_section(html: str) -> str:
    start = html.index('id="faq"')
    return html[start:html.index("</section>", start)]


def faq_page():
    p = _Faq()
    p.feed(httpx.get(f"{BASE}/?nocache=1").text)
    return p


@live
def test_faq_json_ld_matches_the_visible_questions_and_answers_exactly():
    p = faq_page()
    docs = [json.loads(x) for x in p.ld]
    faq = next(d for d in docs if d.get("@type") == "FAQPage")
    ld_pairs = [(" ".join(e["name"].split()), " ".join(e["acceptedAnswer"]["text"].split())) for e in faq["mainEntity"]]
    assert p.pairs and ld_pairs == p.pairs, "structured data must say exactly what the page says"
    assert all(e["@type"] == "Question" and e["acceptedAnswer"]["@type"] == "Answer" for e in faq["mainEntity"])
    assert faq["@context"] == "https://schema.org"


# ---- 3.3 content lives in wp-admin -----------------------------------------------------------------------------
def default_faq() -> list[list[str]]:
    """The built-in FAQ as [question, answer, group], read by PHP itself so the test sees exactly what the site sees (skips where PHP is not installed)."""
    import json
    import subprocess

    php = find_php()
    if not php:
        pytest.skip("PHP not installed")
    code = "define('ABSPATH','x'); require " + json.dumps((THEME / "inc/content-data.php").as_posix()) + "; echo json_encode(weam_default_faq());"
    r = subprocess.run([php, "-r", code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def default_faq_count() -> int:
    return len(default_faq())


def test_the_faq_has_at_least_thirty_questions_in_named_groups_and_each_answer_is_direct():
    faq = default_faq()
    assert len(faq) >= 30, len(faq)
    assert len({g for _, _, g in faq}) == 7, "seven topical groups"
    for q, a, _g in faq:
        assert q.endswith("?"), q
        assert 8 <= len(a.split()) <= 75, f"answer is {len(a.split())} words: {q}"
        assert "\u2014" not in a and "\u2013" not in a, f"dash in {q}"
    questions = [q for q, _, _ in faq]
    assert len(set(questions)) == len(questions), "no repeated question"
    for must in ("What does it cost?", "Do you hold a security certification?", "Who approves money movement?", "Do you move money or file our taxes?"):
        assert must in questions, must
    flat = " ".join(a for _, a, _ in faq).lower()
    for limit in ("licensed partners", "cpa", "near real time", "per client need", "not yet"):
        assert limit in flat, f"the honest limit '{limit}' must be stated in the FAQ"
    assert "guarantee" not in flat and "will lower" not in flat


def home_html():
    return httpx.get(f"{BASE}/?nocache=1").text


@live
def test_home_shows_six_cards_and_every_default_question_from_posts():      # the first, "What is weam|FinanceOS?", is the answer-first one (Task 10.3)
    assert wp_cli("post", "list", "--post_type=weam_module", "--post_status=publish", "--format=count") == "6"
    assert wp_cli("post", "list", "--post_type=weam_faq", "--post_status=publish", "--format=count") == str(default_faq_count())
    page = home_html()
    assert page.count("data-dcard") == 7 and faq_section(page).count("<details") == default_faq_count(), "six service postcards and the catalogue card"


@live
def test_editing_a_card_and_a_question_in_wordpress_changes_the_home_page_and_the_json_ld():
    card = wp_cli("post", "list", "--post_type=weam_module", "--name=network-radar", "--field=ID")
    faq = wp_cli("post", "list", "--post_type=weam_faq", "--name=who-approves-money-movement", "--field=ID")
    old_kpi = wp_cli("post", "meta", "get", card, "_weam_kpi")
    old_answer = wp_cli("post", "get", faq, "--field=post_content")
    try:
        wp_cli("post", "meta", "update", card, "_weam_kpi", "QA edit 777 units ranked")
        wp_cli("post", "meta", "update", card, "_weam_points", "Point one from QA\nPoint two from QA")
        wp_cli("post", "update", faq, "--post_content=Always your team. QA edited this answer.")
        page = home_html()
        assert "QA edit 777 units ranked" in page and "Point two from QA" in page
        p = faq_page()
        assert ("Who approves money movement?", "Always your team. QA edited this answer.") in p.pairs
        ld = json.loads(next(x for x in p.ld if "FAQPage" in x))
        assert any("QA edited this answer" in e["acceptedAnswer"]["text"] for e in ld["mainEntity"])
    finally:
        wp_cli("post", "meta", "update", card, "_weam_kpi", old_kpi)
        wp_cli("post", "meta", "update", card, "_weam_points", "Chart-of-accounts mapping across QuickBooks, Xero, Sage\nItem 19 data-pack builder with audit trail\nPeer percentile benchmarks for franchisees\nEarly-warning triggers: margin, returned drafts, expiries")
        wp_cli("post", "update", faq, f"--post_content={old_answer}")
    assert "QA edit 777" not in home_html()


@live
def test_card_text_is_escaped_and_unpublished_cards_do_not_show():
    card = wp_cli("post", "list", "--post_type=weam_module", "--name=brand-fund-vault", "--field=ID")
    old = wp_cli("post", "meta", "get", card, "_weam_kpi")
    try:
        wp_cli("post", "meta", "update", card, "_weam_kpi", '<script>alert("x")</script>')
        page = home_html()
        assert '<script>alert("x")</script>' not in page and "&lt;script&gt;" in page
        wp_cli("post", "update", card, "--post_status=draft")
        assert page.count("Brand fund vault") >= 1 and "Brand fund vault" not in re.sub(r"<footer.*", "", home_html(), flags=re.S).split('id="platform"')[1].split("</section>")[0]
    finally:
        wp_cli("post", "update", card, "--post_status=publish")
        wp_cli("post", "meta", "update", card, "_weam_kpi", old)


@live
def test_when_no_posts_exist_the_built_in_defaults_are_used_and_the_seed_restores_them():
    ids = wp_cli("post", "list", "--post_type=weam_module,weam_faq", "--post_status=any", "--field=ID").split()
    try:
        wp_cli("post", "delete", *ids, "--force")
        page = home_html()
        assert faq_section(page).count("<details") == default_faq_count() and "Royalty and fee engine" in page and "Brand fund vault" in page, "fallback arrays must keep the page whole"
    finally:
        wp_cli("eval", "echo weam_seed_content();")
    assert wp_cli("post", "list", "--post_type=weam_module", "--post_status=publish", "--format=count") == "6"
    assert wp_cli("eval", "echo weam_seed_content();") == "0", "seeding is idempotent"


def test_post_types_have_clean_urls_and_no_thin_public_pages():
    cpt = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-cpt.php")
    assert re.search(r"'weam_module'\s*=> \['Command cards', 'platform', 'screenoptions', false, true\]", cpt), "no archive: /platform/ is a page"
    assert re.search(r"'weam_integration'\s*=> \['Integrations', 'integrations', 'admin-plugins', false, true\]", cpt)
    assert re.search(r"'weam_faq'\s*=> \['FAQs', 'faq', 'editor-help', false, false\]", cpt), "FAQ entries must not get public URLs"
    assert "wp_verify_nonce" in cpt and "current_user_can('edit_post'" in cpt and "DOING_AUTOSAVE" in cpt


# ---- links -----------------------------------------------------------------------------------------------------
class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        if a.get("id"):
            self.ids.add(a["id"])


PAGES = ["/", "/platform/", "/integrations/", "/solutions/", "/security/", "/privacy/", "/book-a-call/", "/request-a-pilot/"]


@live
def test_every_internal_link_on_the_main_pages_answers_200_without_a_redirect():
    seen: dict[str, str] = {}
    pages: dict[str, _Links] = {}
    with httpx.Client(base_url=BASE, follow_redirects=False, timeout=30) as c:
        for path in PAGES:
            r = c.get(path + "?nocache=1" if "?" not in path else path)
            assert r.status_code == 200, f"{path} -> {r.status_code}"
            parser = _Links()
            parser.feed(r.text)
            pages[path] = parser
            for h in parser.hrefs:
                u = urlparse(urljoin(BASE + path, h))
                if u.netloc == urlparse(BASE).netloc and not u.path.startswith(("/wp-admin", "/wp-login", "/wp-json")):
                    seen.setdefault(u.path + (f"?{u.query}" if u.query else ""), path)
        broken = []
        for url, where in sorted(seen.items()):
            r = c.get(url)
            if r.status_code != 200:
                broken.append(f"{url} -> {r.status_code} (linked from {where})")
        assert not broken, broken
        for path, parser in pages.items():
            for h in parser.hrefs:
                if h.startswith("#") and len(h) > 1:
                    assert h[1:] in parser.ids, f"{path}: anchor {h} has no target"


@live
def test_old_page_addresses_redirect_permanently_to_the_clean_ones():
    with httpx.Client(base_url=BASE, follow_redirects=False) as c:
        for old, new in (("/integrations-page/", "/integrations/"), ("/platform-page/", "/platform/")):
            r = c.get(old + "?nocache=1")
            assert r.status_code == 301 and urlparse(r.headers["location"]).path == new, (old, r.status_code, r.headers.get("location"))


def test_unescaped_output_never_appears_in_the_content_templates():
    """Every echo of editor-supplied text goes through esc_*."""
    for f in (THEME / "template-parts").glob("*.php"):
        for n, line in enumerate(read(f).splitlines(), 1):
            for m in re.finditer(r"<\?php echo (.+?);? \?>", line):
                expr = m.group(1)
                assert expr.startswith(("esc_", "(int)", "weam_", "wp_json_encode", "$side")) or "esc_" in expr or re.fullmatch(r"\$[\w\[\]']+( === '[^']*')? \? '[^']*' : '[^']*'", expr), f"{f.name}:{n}: {expr}"
