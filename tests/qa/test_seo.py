"""
FILE: tests/qa/test_seo.py
DOES: QA for Phase 10 Tasks 10.1 to 10.3: technical SEO, structured data and the files that help search and AI answer engines (robots.txt, sitemap, llms.txt).
HOLDS: Static checks (answer-first paragraphs are 40 to 60 words, nothing claims a rating or price in markup, the share picture is 1200x630 and small) and live checks through the gateway:
      one canonical link per page without query strings, social cards, noindex on 404 and search, robots.txt under all three AI policies, a sitemap that lists only public pages,
      llms.txt, 301 redirects without loops, the favicon, JSON-LD that parses and says only what the page shows, and the 404 page.
"""
import json
import os
import re
import struct
import uuid

import httpx
import pytest
from qa_helpers import ROOT, page_data, read, wp_cli

THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
PAGES = ["", "platform/", "solutions/", "integrations/", "security/", "request-a-pilot/", "book-a-call/", "case-studies/", "about/", "privacy/", "terms/"]
CARDS = ["royalty-and-fee-engine", "books-ledger-and-payables", "network-radar", "unbilled-work-and-job-margin", "brand-fund-vault", "ai-cfo-assistant"]
ANSWER_PAGES = ["platform", "solutions", "integrations", "security", "request-a-pilot", "book-a-call", "about"]


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", text))


# ---------------------------------------------------------------- static

def test_every_key_page_has_an_answer_first_paragraph_of_40_to_60_words():
    data = page_data()
    for slug in ANSWER_PAGES:
        n = words(data[slug].get("answer", ""))
        assert 40 <= n <= 60, f"{slug}: the answer paragraph is {n} words"


def test_the_what_is_the_service_faq_answer_is_40_to_60_words_and_first():
    content = read(THEME / "inc/content-data.php")
    m = re.search(r"function weam_default_faq\(\): array \{.*?return \[\s*\['What is weam\|FinanceOS\?', '((?:[^'\\]|\\.)*)', \$fit\]", content, re.S)
    assert m, "the first FAQ entry must be 'What is weam|FinanceOS?'"
    assert 40 <= words(m.group(1)) <= 60, words(m.group(1))


def test_the_share_picture_is_1200_by_630_and_small():
    png = (THEME / "assets/img/og-default.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1200, 630)
    assert len(png) < 400_000, "share pictures over a few hundred KB are dropped by some platforms"


def test_the_favicon_is_a_small_valid_svg_with_no_script():
    svg = read(THEME / "assets/img/favicon.svg")
    assert svg.startswith("<svg") and "<script" not in svg and "onload" not in svg and len(svg) < 2000


def test_no_template_prints_a_title_without_escaping_it():
    bad = [str(f.relative_to(THEME)) for f in THEME.rglob("*.php") if re.search(r"<\?php the_title\(\); \?>", read(f))]
    assert not bad, f"unescaped the_title() in {bad}: a title containing markup (WP-CLI, an import) would be printed as markup"


def test_no_markup_invents_a_price_a_rating_or_a_review():
    code = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-schema.php")
    for bad in ("'offers'", "aggregateRating", "'review'", "'price'", "ratingValue", "reviewCount"):
        assert bad not in code, f"structured data must not claim {bad}: nothing on the site shows it"


def test_the_redirect_map_keeps_the_query_string_and_cannot_loop():
    conf = read(ROOT / "infra/nginx/weam-http.conf")
    server = read(ROOT / "infra/nginx/weam-server.conf")
    assert "map $request_uri $weam_redirect" in conf, "must match the typed address ($request_uri); $uri changes inside PHP and would loop"
    assert "return 301 $weam_redirect$is_args$args" in server
    targets = set(re.findall(r"\s(/[a-z\-]*/?);\s*$", conf.split("map $request_uri $weam_redirect")[1], flags=re.M))
    assert targets <= {"/", "/book-a-call/", "/request-a-pilot/", "/about/", "/privacy/", "/terms/", "/integrations/", "/security/", "/case-studies/", "/platform/"}, targets
    for target in targets - {"/"}:
        sources = re.findall(r"\|?([a-z\-]+)\|?", " ".join(re.findall(r"\^/\(([^)]*)\)", conf)))
        assert target.strip("/") not in sources, f"{target} redirects to itself"


def test_the_policy_choice_exists_in_settings_and_defaults_to_allow():
    disc = read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-discovery.php")
    assert "'allow' => " in disc and "'search' => " in disc and "'block' => " in disc
    assert "Weam_Settings::get('ai_crawlers', 'allow')" in disc
    assert "ai_crawlers" in read(ROOT / "wordpress/wp-content/plugins/weam-core/includes/class-weam-settings.php")


# ---------------------------------------------------------------- live helpers

def get(path: str, nocache: bool = True, **kw) -> httpx.Response:
    sep = "&" if "?" in path else "?"
    return httpx.get(f"{BASE}/{path}{sep + 'nocache=1' if nocache else ''}", timeout=30, follow_redirects=False, **kw)


def head_of(html: str) -> str:
    return re.search(r"<head>.*?</head>", html, flags=re.S).group(0)


def meta(html: str, key: str, attr: str = "name") -> str | None:
    m = re.search(rf"<meta {attr}=\"{re.escape(key)}\" content=\"([^\"]*)\"", html)
    return m.group(1) if m else None


def jsonld(html: str) -> list[dict]:
    return [json.loads(x) for x in re.findall(r"<script type=\"application/ld\+json\">(.*?)</script>", html, flags=re.S)]


class option:
    """Set Settings > Weam values for the length of a test and put them back."""
    def __init__(self, **values):
        self.values = values

    def __enter__(self):
        self.before = wp_cli("option", "get", "weam_settings", "--format=json", check=False)
        wp_cli("option", "update", "weam_settings", json.dumps(self.values), "--format=json")

    def __exit__(self, *exc):
        if self.before:
            wp_cli("option", "update", "weam_settings", self.before, "--format=json")
        else:
            wp_cli("option", "delete", "weam_settings", check=False)


# ---------------------------------------------------------------- live: canonical, social cards, noindex

@live
@pytest.mark.parametrize("path", [*PAGES, *(f"platform/{c}/" for c in CARDS)])
def test_every_page_has_one_clean_canonical_and_complete_social_cards(path):
    r = get(path)
    assert r.status_code == 200
    head = head_of(r.text)
    canon = re.findall(r"<link rel=\"canonical\" href=\"([^\"]+)\"", head)
    assert len(canon) == 1, f"{len(canon)} canonical links on /{path}"
    assert canon[0].endswith("/" + path) and "?" not in canon[0], canon
    desc = meta(head, "description")
    assert desc and meta(head, "og:description", "property") == desc and meta(head, "twitter:description") == desc
    assert meta(head, "og:title", "property") and meta(head, "twitter:title") == meta(head, "og:title", "property")
    assert meta(head, "og:url", "property") == canon[0]
    assert meta(head, "og:type", "property") == "website" and meta(head, "twitter:card") == "summary_large_image"
    assert meta(head, "og:site_name", "property") == "weam|FinanceOS"
    image = meta(head, "og:image", "property")
    assert image and image.endswith("/assets/img/og-default.png") and meta(head, "twitter:image") == image
    assert meta(head, "og:image:width", "property") == "1200" and meta(head, "og:image:height", "property") == "630" and meta(head, "og:image:alt", "property")
    assert 'rel="icon"' in head and 'type="image/svg+xml"' in head
    assert meta(head, "robots") is None or "noindex" not in (meta(head, "robots") or "") or path == "case-studies/", f"/{path} must be indexable"


@live
def test_the_canonical_ignores_tracking_tags_and_other_query_strings():
    r = get("solutions/?utm_source=x&utm_campaign=y&size=large")
    canon = re.search(r"<link rel=\"canonical\" href=\"([^\"]+)\"", r.text).group(1)
    assert canon.endswith("/solutions/") and "?" not in canon


@live
def test_the_share_picture_and_the_icon_are_served():
    img = httpx.get(f"{BASE}/wp-content/themes/weam/assets/img/og-default.png", timeout=30)
    assert img.status_code == 200 and img.headers["content-type"] == "image/png" and struct.unpack(">II", img.content[16:24]) == (1200, 630)
    assert "max-age" in img.headers.get("cache-control", "")
    svg = httpx.get(f"{BASE}/wp-content/themes/weam/assets/img/favicon.svg", timeout=30)
    assert svg.status_code == 200 and "svg" in svg.headers["content-type"]
    assert httpx.get(f"{BASE}/favicon.ico", timeout=30).status_code == 204, "a request for the old icon address must not be a 404"


@live
def test_the_404_page_is_helpful_not_indexed_and_has_the_right_status():
    r = get("this-page-does-not-exist/")
    assert r.status_code == 404
    assert meta(r.text, "robots") == "noindex,follow"
    assert "<link rel=\"canonical\"" not in r.text and 'name="description"' not in r.text
    for label in ("Platform", "Solutions by scale", "Integrations", "Security and audit", "Home"):
        assert f">{label}</a>" in re.search(r"<main.*?</main>", r.text, flags=re.S).group(0), label
    assert 'data-cta="book"' in r.text and 'data-cta="pilot"' in r.text and len(re.findall(r"<h1\b", r.text)) == 1


@live
def test_search_results_are_not_indexed():
    r = get("?s=royalty", nocache=False)
    assert r.status_code in (200, 404) and meta(r.text, "robots") == "noindex,follow"


@live
def test_a_connector_page_that_is_not_public_is_404_and_noindex():
    r = get("integrations/quickbooks/")
    assert r.status_code == 404 and meta(r.text, "robots") == "noindex,follow"


# ---------------------------------------------------------------- live: robots.txt

def groups(txt: str) -> dict[str, list[str]]:
    out, agents, rules, in_rules = {}, [], [], False
    for line in txt.splitlines() + [""]:
        if line.lower().startswith("user-agent:"):
            if in_rules:
                for a in agents:
                    out[a] = rules
                agents, rules, in_rules = [], [], False
            agents.append(line.split(":", 1)[1].strip())
        elif line.startswith(("Disallow:", "Allow:")):
            in_rules = True
            rules.append(line)
        elif line == "" and agents and in_rules:
            for a in agents:
                out[a] = rules
            agents, rules, in_rules = [], [], False
    return out


ANSWER = ["OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User"]
TRAINING = ["GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended", "CCBot"]


@live
def test_robots_txt_closes_the_private_areas_and_names_the_sitemap():
    txt = get("robots.txt").text
    g = groups(txt)
    for rule in ("Disallow: /wp-admin/", "Allow: /wp-admin/admin-ajax.php", "Disallow: /api/", "Disallow: /wp-login.php", "Disallow: /wp-json/"):
        assert rule in g["*"], rule
    assert re.search(r"^Sitemap: https?://[^/]+/wp-sitemap\.xml$", txt, flags=re.M)
    assert "Disallow: /\n" not in txt.replace("Disallow: /wp", "")            # the default policy must not block everything


@live
@pytest.mark.parametrize("policy, answer_open, training_open", [("allow", True, True), ("search", True, False), ("block", False, False)])
def test_robots_txt_follows_the_ai_crawler_policy_and_keeps_private_areas_closed_for_every_bot(policy, answer_open, training_open):
    with option(ai_crawlers=policy):
        g = groups(get("robots.txt").text)
    for bots, is_open in ((ANSWER, answer_open), (TRAINING, training_open)):
        for bot in bots:
            assert bot in g, f"{bot} has no group under policy {policy}"
            if is_open:
                assert "Disallow: /" not in g[bot] and "Disallow: /wp-admin/" in g[bot] and "Disallow: /api/" in g[bot], (policy, bot, g[bot])
            else:
                assert g[bot] == ["Disallow: /"], (policy, bot, g[bot])
    assert "*" in g and "Disallow: /" not in g["*"], "ordinary search engines are never blocked by the AI policy"


@live
def test_an_unknown_policy_value_falls_back_to_allow():
    with option(ai_crawlers="everything-is-fine"):
        g = groups(get("robots.txt").text)
    assert "Disallow: /" not in g["GPTBot"]


# ---------------------------------------------------------------- live: sitemap

def sitemap_urls() -> list[str]:
    index = get("wp-sitemap.xml").text
    urls = []
    for sm in re.findall(r"<loc>([^<]+)</loc>", index):
        urls += re.findall(r"<loc>([^<]+)</loc>", httpx.get(sm + "?nocache=1", timeout=30).text)
    return urls


@live
def test_the_sitemap_lists_exactly_the_public_pages():
    index = get("wp-sitemap.xml").text
    assert "wp-sitemap-users" not in index and "wp-sitemap-taxonomies" not in index and "wp-sitemap-posts-post" not in index
    urls = sitemap_urls()
    expect = {f"{BASE}/{p}" for p in PAGES if p not in ("case-studies/",)} | {f"{BASE}/platform/{c}/" for c in CARDS}
    assert set(urls) == expect, (set(urls) ^ expect)
    assert len(urls) == len(set(urls))


@live
def test_every_sitemap_address_opens_is_indexable_and_names_itself_as_canonical():
    for url in sitemap_urls():
        r = httpx.get(url + "?nocache=1", timeout=30, follow_redirects=False)
        assert r.status_code == 200, url
        assert "noindex" not in (meta(r.text, "robots") or ""), url
        canon = re.search(r"<link rel=\"canonical\" href=\"([^\"]+)\"", r.text).group(1)
        assert canon == url, (url, canon)


def make_story(approved: str | None) -> tuple[str, str]:
    slug = f"seo-story-{uuid.uuid4().hex[:6]}"
    pid = wp_cli("post", "create", "--post_type=weam_case_study", "--post_status=publish", f"--post_title=SEO story {slug}", f"--post_name={slug}", "--post_content=Text.", "--porcelain").strip()
    wp_cli("post", "meta", "update", pid, "_weam_customer", "Example Customer")
    if approved:
        wp_cli("post", "meta", "update", pid, "_weam_approved_on", approved)
    return pid, slug


@live
def test_a_case_study_is_in_the_sitemap_and_llms_txt_only_when_approved():
    pid_h, slug_h = make_story(None)
    pid_a, slug_a = make_story("2026-01-02")
    try:
        urls = sitemap_urls()
        assert any(slug_a in u for u in urls) and not any(slug_h in u for u in urls)
        llms = get("llms.txt").text
        assert slug_a in llms and slug_h not in llms and "## Case studies" in llms
    finally:
        for pid in (pid_h, pid_a):
            wp_cli("post", "delete", pid, "--force", check=False)
    assert "## Case studies" not in get("llms.txt").text


# ---------------------------------------------------------------- live: llms.txt

@live
def test_llms_txt_describes_the_site_and_lists_only_pages_that_open():
    r = get("llms.txt")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    txt = r.text
    assert txt.startswith("# Weam\n\n> ") and "<" not in txt and ">" not in txt.replace("\n> ", "")
    assert "demo or example data" in txt and "no third-party security certification" in txt
    links = re.findall(r"\]\((https?://[^)]+)\)", txt)
    assert len(links) >= 15 and len(links) == len(set(links))
    for url in links:
        assert httpx.get(url + "?nocache=1", timeout=30).status_code == 200, url
    for card in CARDS:
        assert f"/platform/{card}/" in txt
    for hidden in ("style-guide", "privacy-policy", "wp-admin", "/api/"):
        assert hidden not in txt


@live
def test_llms_txt_uses_the_same_titles_as_the_pages():
    txt = get("llms.txt").text
    for slug in ("security", "solutions", "request-a-pilot"):
        seo_title = page_data()[slug]["seo_title"].removesuffix(" | weam|FinanceOS")
        assert f"[{seo_title}]" in txt, slug


# ---------------------------------------------------------------- live: redirects

OLD = {"book": "/book-a-call/", "book-call/": "/book-a-call/", "pilot": "/request-a-pilot/", "contact": "/about/", "contact-us/": "/about/", "privacy-policy": "/privacy/",
       "terms-of-service/": "/terms/", "integration/": "/integrations/", "trust": "/security/", "case-study/": "/case-studies/", "customers/": "/case-studies/", "home/": "/",
       "index.php": "/", "platform-page/": "/platform/", "integrations-page/": "/integrations/"}


@live
@pytest.mark.parametrize("old, new", sorted(OLD.items()))
def test_old_addresses_redirect_once_with_301(old, new):
    r = httpx.get(f"{BASE}/{old}", timeout=30, follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"] == f"{BASE}{new}", (old, r.status_code, r.headers.get("location"))
    final = httpx.get(f"{BASE}{new}?nocache=1", timeout=30, follow_redirects=False)
    assert final.status_code == 200, "the target must open directly: no chain, no loop"


@live
def test_a_redirect_keeps_the_campaign_tags():
    r = httpx.get(f"{BASE}/pilot?utm_source=mail&utm_campaign=q4", timeout=30, follow_redirects=False)
    assert r.status_code == 301 and r.headers["location"] == f"{BASE}/request-a-pilot/?utm_source=mail&utm_campaign=q4"


@live
def test_real_pages_and_wordpress_internals_are_never_redirected():
    for p in PAGES:
        assert httpx.get(f"{BASE}/{p}?nocache=1", timeout=30, follow_redirects=False).status_code == 200, p
    assert httpx.get(f"{BASE}/wp-login.php", timeout=30, follow_redirects=False).status_code == 200
    assert httpx.get(f"{BASE}/wp-sitemap.xml", timeout=30, follow_redirects=False).status_code == 200


# ---------------------------------------------------------------- live: structured data

def types(html: str) -> list[str]:
    return [d.get("@type") for d in jsonld(html)]


@live
def test_every_json_ld_block_parses_and_claims_no_price_or_rating():
    for path in [*PAGES, *(f"platform/{c}/" for c in CARDS)]:
        html = get(path).text
        blocks = jsonld(html)
        assert blocks, path
        flat = json.dumps(blocks)
        for bad in ("aggregateRating", "\"offers\"", "\"review\"", "\"price\""):
            assert bad not in flat, f"{path} marks up {bad}"
        for b in blocks:
            assert b["@context"] == "https://schema.org"


@live
def test_the_home_page_has_organization_website_and_the_faq():
    html = get("").text
    t = types(html)
    assert t.count("Organization") == 1 and t.count("WebSite") == 1 and "FAQPage" in t
    faq = next(d for d in jsonld(html) if d["@type"] == "FAQPage")
    first = faq["mainEntity"][0]
    assert first["name"] == "What is weam|FinanceOS?" and 40 <= words(first["acceptedAnswer"]["text"]) <= 60


@live
def test_inner_pages_have_a_breadcrumb_trail_that_matches_the_page():
    for path, name in (("security/", "Security and audit"), ("about/", "About and contact"), ("solutions/", "Plans by size"), ("case-studies/", "Case studies")):
        crumbs = next(d for d in jsonld(get(path).text) if d["@type"] == "BreadcrumbList")["itemListElement"]
        assert [c["position"] for c in crumbs] == [1, 2] and crumbs[0]["name"] == "Home" and crumbs[1]["name"] == name, path
        assert "item" in crumbs[0] and "item" not in crumbs[1], "the last crumb is the current page: no link"


@live
def test_the_platform_page_and_each_card_describe_the_software_without_a_price():
    html = get("platform/").text
    app = next(d for d in jsonld(html) if d["@type"] == "Service")
    assert app["name"] == "weam|FinanceOS" and app["serviceType"] and len(app["hasOfferCatalog"]["itemListElement"]) == 6 and app["provider"]["name"] == "Weam"
    for card in CARDS:
        blocks = jsonld(get(f"platform/{card}/").text)
        kinds = [b["@type"] for b in blocks]
        assert "Service" in kinds and "BreadcrumbList" in kinds, card
        crumbs = next(b for b in blocks if b["@type"] == "BreadcrumbList")["itemListElement"]
        assert [c["name"] for c in crumbs][:2] == ["Home", "Platform"]


@live
def test_a_contact_point_appears_only_when_a_contact_email_is_set():
    assert "contactPoint" not in json.dumps(jsonld(get("").text))
    with option(contact_email="hello@example.test"):
        org = next(d for d in jsonld(get("").text) if d["@type"] == "Organization")
    assert org["contactPoint"] == {"@type": "ContactPoint", "email": "hello@example.test", "contactType": "sales"}


@live
def test_markup_in_an_editors_text_cannot_break_out_of_a_json_ld_block():
    pid = wp_cli("post", "list", "--post_type=page", "--name=terms", "--field=ID").splitlines()[0]
    try:
        wp_cli("post", "update", pid, "--post_title=Terms </script><script>alert(1)</script>")
        html = get("terms/").text
        assert "<script>alert(1)" not in html
        crumbs = next(d for d in jsonld(html) if d["@type"] == "BreadcrumbList")
        assert "alert(1)" in json.dumps(crumbs), "the text is kept, only escaped"
    finally:
        wp_cli("post", "update", pid, "--post_title=Terms of use")


# ---------------------------------------------------------------- live: answer-first intros

@live
def test_each_key_page_shows_its_answer_first_paragraph_before_any_other_section():
    for slug in ANSWER_PAGES:
        html = get(f"{slug}/").text
        m = re.search(r"<p class=\"answer\">(.*?)</p>", html, flags=re.S)
        assert m, slug
        assert words(re.sub(r"<[^>]+>", "", m.group(1))) in range(40, 61), slug
        main = re.search(r"<main.*?</main>", html, flags=re.S).group(0)
        first_h2 = main.find("<h2")
        assert first_h2 == -1 or main.find('class="answer"') < first_h2, f"{slug}: the answer must come before the first section heading"
