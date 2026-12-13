"""
FILE: tests/qa/test_inner_pages.py
DOES: QA for Phase 9 (Tasks 9.1 and 9.2): the full sitemap, a unique title and description on every page, the menus, no orphan pages, the case-study permission gate, and the phone menu.
HOLDS: Static checks on the page text (lengths, no unverified claim, no duration or price, links), on the templates (no inline style, menus come from one helper) and on the plugin
      (permission gate, settings documented); live checks that crawl every page through the gateway; and live Chrome journeys for the phone menu at three widths.
"""
import asyncio
import re
import uuid

import httpx
import pytest
from qa_helpers import ROOT, load_script, page_data, read, wp_cli

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
PLUGIN = ROOT / "wordpress/wp-content/plugins/weam-core"
import os  # noqa: E402

BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")

PAGES = ["", "platform/", "solutions/", "solutions/up-to-100-locations/", "solutions/over-100-locations/", "integrations/", "security/", "request-a-pilot/", "book-a-call/", "case-studies/", "about/", "privacy/", "terms/"]
CARDS = ["royalty-and-fee-engine", "books-ledger-and-payables", "network-radar", "unbilled-work-and-job-margin", "brand-fund-vault", "ai-cfo-assistant"]
PAGE_DATA = read(THEME / "inc/page-data.php")


php_data = page_data


# ---------------------------------------------------------------- static: the words

def test_every_page_has_its_own_search_title_and_description():
    data = php_data()
    assert set(data) == {p.strip("/").split("/")[-1] or "home" for p in PAGES}
    titles, descs = {}, {}
    for slug, d in data.items():
        t, s = d["seo_title"], d["seo_desc"]
        assert len(t) <= 65, f"{slug}: title is {len(t)} characters, search results cut it at about 60"
        assert 70 <= len(s) <= 165, f"{slug}: description is {len(s)} characters (aim for 120 to 160)"
        assert slug == "home" or t.endswith(" | weam|FinanceOS"), f"{slug}: title should end with | weam|FinanceOS"
        assert t not in titles and s not in descs, f"{slug} repeats the title or description of {titles.get(t) or descs.get(s)}"
        titles[t], descs[s] = slug, slug


def test_the_page_text_makes_no_claim_that_is_not_backed():
    flat = repr(php_data())
    # no durations, prices, percentages or money: the timeline is "confirmed on the call"
    consent_days = re.search(r"DAYS = (\d+)", read(THEME / "assets/js/consent.js")).group(1)       # the choice cookie lasts exactly what consent.js sets
    allowed = rf"\b24 months\b|\b90 days\b|\b{consent_days} days\b"
    assert not re.search(r"\b\d+\s*(day|week|month|minute|hour)s?\b", re.sub(allowed, "", flat)), "a duration is promised"
    assert not re.search(r"[$%]|\bfree\b", flat), "a price or percentage appears"
    # no named standard, no "certified", no guarantee: the only certificate sentence is the one saying we hold none
    for cert in ("SOC", "ISO", "HIPAA", "PCI", "GDPR", "certified", "guarantee", "bank-level", "military"):
        assert not re.search(rf"\b{cert}\b", flat, flags=re.I if cert.islower() else 0), f"'{cert}' appears in the page text"
    assert "does not yet hold a third-party security certification" in flat
    # every other mention (the answer-first intro of /security/) must also be a plain denial, never a claim
    assert flat.count("certification") == flat.count("holds no third-party security certification yet") + flat.count("does not yet hold a third-party security certification")
    assert "customers" not in flat.lower().replace("customer data is not used", "").replace("customer's", "").replace("customer stories", "").replace("customer story", ""), "a customer claim"


def test_pages_that_need_legal_or_a_human_say_so_in_the_claims_register():
    register = read(ROOT / "docs/CLAIMS_REGISTER.md")
    for needle in ("Security and audit page", "Privacy notice and terms", "About and contact", "Case studies"):
        assert needle in register, f"docs/CLAIMS_REGISTER.md has no row for: {needle}"


def test_the_privacy_text_states_the_real_retention_periods():
    env = read(ROOT / "docs/ENV_VARIABLES.md")
    months = re.search(r"`LEAD_RETENTION_MONTHS` \| (\d+)", env).group(1)
    days = re.search(r"`LEAD_EVENTS_RETENTION_DAYS` \| (\d+)", env).group(1)
    assert f"{months} months" in PAGE_DATA and f"{days} days" in PAGE_DATA, "the privacy and security text must match the retention settings"


def test_inline_links_only_point_at_pages_of_this_site():
    paths = set(re.findall(r"\]\((/[a-z0-9/\-]*)\)", PAGE_DATA))
    assert {"/privacy/", "/about/", "/security/", "/case-studies/", "/integrations/", "/platform/"} <= paths
    known = {"/" + p for p in PAGES if p}
    assert paths <= known, paths - known


# ---------------------------------------------------------------- static: templates and plugin

def test_no_template_uses_an_inline_style_except_the_two_known_ones():
    # the Content-Security-Policy (Phase 11) allows style attributes only through style-src-attr, kept for the hero's generated positions and the style guide; new templates use classes
    allowed = {"hero-connect.php", "template-style-guide.php"}
    bad = [str(f.relative_to(THEME)) for f in THEME.rglob("*.php") if f.name not in allowed and re.search(r"\sstyle=\"", read(f))]
    assert not bad, f"inline style in: {bad}"
    # JSON blocks (JSON-LD and the page config) are data the browser never runs, so a script-src policy does not apply to them
    scripts = [str(f.relative_to(THEME)) for f in THEME.rglob("*.php") if re.search(r"<script(?![^>]*\bsrc=)(?![^>]*ld\+json)(?![^>]*application/json)[^>]*>(?!\s*</script>)", read(f))]
    assert not scripts, f"inline script in: {scripts}"


def test_the_header_and_footer_menus_come_from_one_helper_with_two_registered_locations():
    assert "weam_render_menu('primary')" in read(THEME / "header.php")
    assert "weam_render_menu('footer'" in read(THEME / "footer.php")
    assert re.search(r"register_nav_menus\(\['primary'.*'footer'", PAGE_DATA)
    assert "wp_get_nav_menu_items" in PAGE_DATA, "an editor-built menu must win over the defaults"
    primary = re.search(r"'primary' => \[(.*?)\],\n", PAGE_DATA, flags=re.S).group(1)
    assert re.findall(r"\['([^']+)', '/[a-z0-9\-/]+'\]", primary) == ["Up to 100 locations", "Over 100 locations", "Services", "Integrations", "Security"], "the plan fixes the primary menu: flat, five links, the two plans first"


def test_the_phone_menu_is_a_details_element_so_it_needs_no_script_and_no_cta_is_added():
    header = read(THEME / "header.php")
    assert "<details class=\"mnav\">" in header and "<summary>Menu</summary>" in header
    assert header.count('data-cta="pilot"') == 2 and header.count('data-cta="book"') == 1, "the menu adds no third CTA: the pilot link is the same CTA the header hides on phones"
    css = read(THEME / "assets/css/base.css")
    assert ".mnav{display:none}" in css and "@media(max-width:1120px)" in css, "the menu button shows only below the nav breakpoint"


def test_the_case_study_gate_is_in_the_plugin_and_the_template_never_bypasses_it():
    cpt = read(PLUGIN / "includes/class-weam-cpt.php")
    for needle in ("public static function approved_on", "only_approved_stories", "hide_unapproved_story", "set_404", "'_weam_approved_on'"):
        assert needle in cpt, needle
    archive = read(THEME / "archive-weam_case_study.php")
    assert "WP_Query" not in archive and "get_posts" not in archive, "the list must use the main query, which the plugin filters"
    assert "No stories yet" in archive and "will not publish an anonymous or invented one" in archive
    seo = read(PLUGIN / "includes/class-weam-seo.php")
    assert "noindex,follow" in seo and "is_post_type_archive('weam_case_study')" in seo


def test_contact_details_are_never_invented():
    page = read(THEME / "page.php")
    assert "weam_contact()" in page and "mailto:" in page and page.count("@") == 0, "no address is written into the template"
    emails = re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", PAGE_DATA)
    assert not emails, f"an email address is written into the page text: {emails}"
    env = read(ROOT / "docs/ENV_VARIABLES.md")
    assert "WEAM_CONTACT_EMAIL" in env and "WEAM_POSTAL_ADDRESS" in env


# ---------------------------------------------------------------- live: every page

def fetch(path: str, nocache: bool = True) -> httpx.Response:
    return httpx.get(f"{BASE}/{path}{'?nocache=1' if nocache else ''}", timeout=30, follow_redirects=False)


def region(html: str, tag: str) -> str:
    m = re.search(rf"<{tag}\b.*?</{tag}>", html, flags=re.S)
    return m.group(0) if m else ""


def links(html_part: str) -> set[str]:
    out = set()
    for href in re.findall(r"<a\b[^>]*\shref=\"([^\"]+)\"", html_part):
        href = re.sub(r"^https?://[^/]+", "", href) if href.startswith(("http://localhost", "https://localhost")) else href
        if href.startswith("/") and not href.startswith("//"):
            out.add(href.split("#")[0].split("?")[0] or "/")
    return out


@live
def test_every_page_in_the_sitemap_is_published_with_a_unique_title_and_description():
    seen_t, seen_d = {}, {}
    for path in PAGES:
        r = fetch(path)
        assert r.status_code == 200, f"/{path}: {r.status_code}"
        html = r.text
        title = re.search(r"<title>(.*?)</title>", html, flags=re.S).group(1).strip()
        desc = re.search(r"<meta name=\"description\" content=\"([^\"]*)\"", html)
        assert desc, f"/{path} has no meta description"
        assert " – Weam" not in title and "&#8211;" not in title, f"/{path} still has the WordPress default title: {title}"
        assert title not in seen_t and desc.group(1) not in seen_d, f"/{path} repeats a title or description of /{seen_t.get(title) or seen_d.get(desc.group(1))}"
        seen_t[title], seen_d[desc.group(1)] = path, path
        assert len(re.findall(r"<h1\b", html)) == 1, f"/{path} must have exactly one h1"
        assert re.search(r"<html[^>]*\blang=\"[a-z]", html) and '<main id="main">' in html


@live
def test_cards_and_the_style_guide_have_the_right_titles_and_visibility():
    titles = set()
    for slug in CARDS:
        r = fetch(f"platform/{slug}/")
        t = re.search(r"<title>(.*?)</title>", r.text, flags=re.S).group(1)
        assert r.status_code == 200 and t.endswith("| Weam") and "&#8211;" not in t, (slug, t)
        assert re.search(r"<meta name=\"description\" content=\"[^\"]{60,}\"", r.text), f"{slug}: description missing or short"
        titles.add(t)
    assert len(titles) == len(CARDS)
    assert fetch("style-guide/").status_code == 404, "the internal style guide is a draft"


@live
def test_titles_are_never_cut_off_by_the_page_cache_and_survive_a_cached_request():
    fetch("terms/", nocache=False)
    cached = fetch("terms/", nocache=False)
    assert "Terms of use | weam|FinanceOS" in cached.text and 'name="description"' in cached.text


@live
def test_the_primary_menu_and_footer_have_the_planned_links_in_order():
    html = fetch("solutions/").text
    nav = region(html, "header")
    primary = re.search(r"<nav class=\"nav\".*?</nav>", nav, flags=re.S).group(0)
    assert re.findall(r">([^<]+)</a>", primary) == ["Platform", "Solutions by scale", "Integrations", "Security and audit"]
    footer = region(html, "footer")
    for label in ("Security and audit", "Case studies", "About and contact", "Privacy", "Terms", "Command cards", "Integrations"):
        assert f">{label}</a>" in footer, f"footer lacks {label}"
    assert "weam-core" not in footer


@live
def test_no_page_is_an_orphan_and_no_internal_link_is_broken():
    where: dict[str, set[str]] = {}          # path -> the kinds of place it is linked from: header, content, footer
    every: set[str] = set()
    for path in [*PAGES, *(f"platform/{c}/" for c in CARDS)]:
        html = fetch(path).text
        for kind, part in (("header", region(html, "header")), ("content", region(html, "main")), ("footer", region(html, "footer"))):
            for target in links(part):
                where.setdefault(target, set()).add(kind)
                every.add(target)
    for path in PAGES:
        target = "/" + path
        assert len(where.get(target, set())) >= 2 or path == "", f"/{path} is linked from only {where.get(target)}"
    for card in CARDS:
        assert len(where.get(f"/platform/{card}/", set())) >= 1, f"card page {card} is not linked from anywhere"
    broken = []
    for target in sorted(every):
        if target.startswith(("/wp-", "/api/")) or "." in target.rsplit("/", 1)[-1]:
            continue
        code = httpx.get(f"{BASE}{target}?nocache=1", timeout=30, follow_redirects=True).status_code
        if code != 200:
            broken.append((target, code))
    assert not broken, f"links that do not open: {broken}"


@live
def test_security_page_has_the_four_blocks_the_plan_asks_for_and_no_certificate_claim():
    html = fetch("security/").text
    for h in ("Approval flow", "Controls", "What your CPA gets", "What this website does with your data", "Certifications"):
        assert f">{h}</h2>" in html, h
    assert "does not yet hold a third-party security certification" in html


@live
def test_privacy_and_terms_say_what_the_site_really_does():
    p = fetch("privacy/").text
    for needle in ("24 months", "90 days", "name, work email, company", "We do not store the assistant", "Last updated"):
        assert needle in p, needle
    t = fetch("terms/").text
    assert "made-up or assumed numbers" in t and "not affiliated with or endorsed" in t


@live
def test_pilot_and_book_pages_keep_their_form_and_promise_no_duration():
    for path in ("request-a-pilot/", "book-a-call/"):
        html = fetch(path).text
        assert "data-weam-form" in html or "<form" in html, path
        assert re.search(r"<h2 id=\"(pilot|call)-form\"", html)
        assert not re.search(r"\b\d+[- ](minute|day|week|hour)s?\b", region(html, "main")), f"{path} promises a duration"
    assert "We do not quote a duration or a price before that." in fetch("request-a-pilot/").text


@live
def test_solutions_shows_two_separate_plan_cards_and_no_comparison_table():
    html = fetch("solutions/").text
    assert "<table" not in html and html.count('data-path="') == 2, "two cards, never a side-by-side table"
    assert "/solutions/up-to-100-locations/" in html and "/solutions/over-100-locations/" in html


@live
def test_about_shows_contact_details_only_when_they_are_set_and_never_invents_them():
    html = fetch("about/").text
    assert ">Contact</h2>" not in html and "mailto:" not in html, "no contact details are configured, so none may appear"
    wp_cli("option", "update", "weam_settings", '{"contact_email":"hello@example.test","postal_address":"1 Example Street\\nTestville"}', "--format=json")
    try:
        html = fetch("about/").text
        assert 'href="mailto:hello@example.test"' in html and "1 Example Street<br />" in html
        assert ">Report a security problem</h2>" in fetch("security/").text
    finally:
        wp_cli("option", "delete", "weam_settings", check=False)
    assert "mailto:" not in fetch("about/").text


@live
def test_an_editor_can_override_a_pages_title_and_description_and_it_is_escaped():
    page_id = wp_cli("post", "list", "--post_type=page", "--name=terms", "--field=ID").strip().splitlines()[0]
    try:
        wp_cli("post", "meta", "update", page_id, "_weam_seo_title", 'Own "title" <b>x</b> | weam|FinanceOS')
        wp_cli("post", "meta", "update", page_id, "_weam_seo_desc", 'Own description with "quotes" and <script>')
        html = fetch("terms/").text
        title = re.search(r"<title>(.*?)</title>", html, flags=re.S).group(1)
        assert title.startswith("Own") and title.endswith("| weam|FinanceOS") and "<b>" not in title and "&lt;b" not in title, "markup in a title must be stripped, never shown or run"
        assert "<script>" not in re.search(r"<meta name=\"description\" content=\"([^\"]*)\"", html).group(1)
    finally:
        wp_cli("post", "meta", "delete", page_id, "_weam_seo_title", check=False)
        wp_cli("post", "meta", "delete", page_id, "_weam_seo_desc", check=False)
    assert "Terms of use | weam|FinanceOS" in fetch("terms/").text


# ---------------------------------------------------------------- live: case studies need written permission

def make_story(approved: str | None) -> str:
    slug = f"qa-story-{uuid.uuid4().hex[:6]}"
    pid = wp_cli("post", "create", "--post_type=weam_case_study", "--post_status=publish", f"--post_title=QA story {slug}", f"--post_name={slug}",
                 "--post_content=The story text.", "--porcelain").strip()
    wp_cli("post", "meta", "update", pid, "_weam_customer", "Example Customer")
    wp_cli("post", "meta", "update", pid, "_weam_result", "A result the customer confirmed")
    if approved:
        wp_cli("post", "meta", "update", pid, "_weam_approved_on", approved)
    return pid + ":" + slug


@live
def test_the_empty_case_study_list_is_honest_and_kept_out_of_search():
    r = fetch("case-studies/")
    assert r.status_code == 200
    assert "No stories yet" in r.text and "will not publish an anonymous or invented one" in r.text
    assert '<meta name="robots" content="noindex,follow">' in r.text
    assert not re.search(r"\d[\d,]*\s*%|\$\s?\d", region(r.text, "main")), "the empty state must show no number"


@live
def test_a_story_without_permission_is_hidden_and_with_permission_is_shown():
    pid_h, slug_h = make_story(None).split(":")
    pid_f, slug_f = make_story("2999-01-01").split(":")        # a permission date in the future is not permission yet
    pid_a, slug_a = make_story("2026-01-02").split(":")
    try:
        assert fetch(f"case-studies/{slug_h}/").status_code == 404, "published but no permission date"
        assert fetch(f"case-studies/{slug_f}/").status_code == 404, "permission date in the future"
        ok = fetch(f"case-studies/{slug_a}/")
        assert ok.status_code == 200 and "A result the customer confirmed" in ok.text and "Example Customer" in ok.text
        listing = fetch("case-studies/").text
        assert slug_a in listing and slug_h not in listing and slug_f not in listing
        assert "No stories yet" not in listing and 'content="noindex' not in listing, "a list with a story may be indexed"
        title = re.search(r"<title>(.*?)</title>", ok.text).group(1)
        assert title.endswith("| weam|FinanceOS") and "QA story" in title
    finally:
        for pid in (pid_h, pid_f, pid_a):
            wp_cli("post", "delete", pid, "--force", check=False)
    assert "No stories yet" in fetch("case-studies/").text


@live
def test_an_invalid_permission_date_is_the_same_as_none():
    pid, slug = make_story("2026-02-31").split(":")      # not a real day
    try:
        assert fetch(f"case-studies/{slug}/").status_code == 404
    finally:
        wp_cli("post", "delete", pid, "--force", check=False)


# ---------------------------------------------------------------- live browser: the phone menu and the pages on a phone

def run(coro):
    return asyncio.run(coro)


async def box(p, selector):
    return await p.evaluate(f"(() => {{ const e = document.querySelector({selector!r}); if (!e) return null; const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return {{w: r.width, h: r.height, shown: s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0}}; }})()")


@live_browser
def test_on_a_phone_the_menu_button_opens_the_same_links_and_everything_can_be_tapped():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(390, 800, mobile=True)
            await p.goto(f"{BASE}/solutions/?nocache=1", settle_ms=600)
            nav, summary = await box(p, ".nav"), await box(p, ".mnav summary")
            closed = await p.evaluate("document.querySelector('.mnav').open")
            await p.click(".mnav summary")
            await p.wait(200)
            opened = await p.evaluate("""(() => { const m = document.querySelector('.mnav'); return {open: m.open, links: [...m.querySelectorAll('nav a')].map(a => ({t: a.textContent.trim(), h: a.getBoundingClientRect().height, cta: a.dataset.cta || ''}))}; })()""")
            overflow = await p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            return nav, summary, closed, opened, overflow
    nav, summary, closed, opened, overflow = run(go())
    assert not nav["shown"], "the inline nav is hidden on phones"
    assert summary["shown"] and summary["h"] >= 44, summary
    assert closed is False and opened["open"] is True
    assert [a["t"] for a in opened["links"]] == ["Platform", "Solutions by scale", "Integrations", "Security and audit", "Request a pilot"]
    assert all(a["h"] >= 44 for a in opened["links"]), opened
    assert [a["cta"] for a in opened["links"]][-1] == "pilot"
    assert overflow <= 0, f"page is {overflow}px wider than the screen"


@live_browser
def test_the_menu_button_works_from_the_keyboard():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(390, 800, mobile=True)
            await p.goto(f"{BASE}/about/?nocache=1", settle_ms=600)
            await p.evaluate("document.querySelector('.mnav summary').focus()")
            before = await p.evaluate("document.querySelector('.mnav').open")
            await p.press("Enter")
            await p.wait(200)
            after = await p.evaluate("document.querySelector('.mnav').open")
            focus = await p.evaluate("document.activeElement.tagName + ':' + document.activeElement.textContent.trim()")
            return before, after, focus
    before, after, focus = run(go())
    assert before is False and after is True and focus == "SUMMARY:Menu"


@live_browser
def test_on_a_desktop_there_is_no_menu_button_and_on_the_landing_page_none_on_a_phone():
    async def go():
        async with probe.Browser() as b:
            d = await b.new_page(1280, 800)
            await d.goto(f"{BASE}/about/?nocache=1", settle_ms=500)
            desktop = await box(d, ".mnav"), await box(d, ".nav")
        async with probe.Browser() as b:
            m = await b.new_page(390, 800, mobile=True)
            await m.goto(f"{BASE}/?nocache=1", settle_ms=800)
            return desktop, await box(m, ".mnav")
    (mnav_d, nav_d), mnav_home = run(go())
    assert not mnav_d["shown"] and nav_d["shown"]
    assert not mnav_home["shown"], "the landing hero stays minimal"


@live_browser
@pytest.mark.parametrize("width", [320, 390, 1280])
def test_inner_pages_have_no_sideways_scroll_small_tap_targets_or_low_contrast(width):
    async def go():
        problems = []
        async with probe.Browser() as b:
            for path in ("solutions/", "security/", "about/", "privacy/", "terms/", "case-studies/", "request-a-pilot/", "book-a-call/"):
                p = await b.new_page(width, 900, mobile=width < 500)
                await p.goto(f"{BASE}/{path}?nocache=1", settle_ms=500)
                over = await p.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                if over > 0:
                    problems.append((path, "sideways scroll", over))
                small = [x for x in await p.tap_targets("main") if x["h"] < 44 and not x["sel"].startswith("input")]
                if small:
                    problems.append((path, "small tap targets", small[:3]))
                low = [f for f in await p.contrast_failures("main") if not f.get("unknown")]
                if low:
                    problems.append((path, "contrast", low[:3]))
        return problems
    assert not run(go())


@live_browser
def test_the_comparison_table_scrolls_inside_its_own_box_on_a_phone_and_can_be_reached_by_keyboard():
    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(320, 800, mobile=True)
            await p.goto(f"{BASE}/solutions/?nocache=1", settle_ms=600)
            info = await p.evaluate("""(() => { const s = document.querySelector('.scroll'); return {scrolls: s.scrollWidth > s.clientWidth, page: document.documentElement.scrollWidth - document.documentElement.clientWidth, tab: s.tabIndex, role: s.getAttribute('role'), label: s.getAttribute('aria-label')}; })()""")
            return info
    info = run(go())
    assert info["scrolls"] and info["page"] <= 0 and info["tab"] == 0 and info["role"] == "region" and info["label"]
