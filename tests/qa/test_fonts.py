"""
FILE: tests/qa/test_fonts.py
DOES: Tests that fonts are self-hosted, licensed, preloaded and really used by the browser (Task 1.1).
HOLDS: Static checks on the woff2 files and @font-face rules, a ban on any Google font host, weight coverage against the CSS, and live Chrome checks
      (no third-party requests, fonts loaded, immutable cache, no console errors). Live tests need GATEWAY_URL and Chrome.
"""
import asyncio
import os
import re

import httpx
import pytest
from qa_helpers import ROOT, load_script, read

THEME = ROOT / "wordpress/wp-content/themes/weam"
FONTS = THEME / "assets/fonts"
WANTED = {"schibsted-grotesk-wght.woff2": ("Schibsted Grotesk", "400 900"),           # one variable file: every weight from 400 to 900
          "tinos-400.woff2": ("Tinos", "400")}                                         # the FinanceOS wordmark only: a Times-style serif, regular weight, never bold
WANTED_HOME = {"newsreader-display-400.woff2": ("Newsreader Display", "400", "normal"),   # the home page's marquee only (declared in home.css): a serif made for headlines, at its display size,
               "newsreader-display-italic-400.woff2": ("Newsreader Display", "400", "italic")}   # upright and italic, chosen for a finance audience of executives (SIL Open Font License)
BASE = os.getenv("GATEWAY_URL")
probe = load_script("browser_probe")
live = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")


def _known_gap(text: str) -> bool:
    """Missing files owned by a later task: only the favicon (Task 10.1). Logo requests are no longer made while no logo file exists."""
    return "favicon.ico" in text


@pytest.mark.parametrize("name", sorted(WANTED) + sorted(WANTED_HOME))
def test_font_file_is_a_small_valid_woff2(name):
    data = (FONTS / name).read_bytes()
    assert data[:4] == b"wOF2", "not a WOFF2 file"
    assert 5_000 < len(data) < 60_000, f"{len(data)} bytes: wrong subset?"


@pytest.mark.parametrize("licence", ["OFL-Schibsted-Grotesk.txt", "OFL-Tinos.txt", "OFL-Newsreader.txt"])
def test_licences_ship_with_the_fonts(licence):
    text = read(FONTS / licence)
    assert "SIL OPEN FONT LICENSE" in text.upper() and "VERSION 1.1" in text.upper(), "the licence text must ship with the font"


def test_no_font_file_or_licence_is_left_behind():
    """Every file in assets/fonts is either a font declared in tokens.css (or, for the marquee's serif, in home.css) or the licence of one."""
    css = read(THEME / "assets/css/tokens.css") + read(THEME / "assets/css/home.css")
    for f in FONTS.iterdir():
        assert f.name in WANTED or f.name in WANTED_HOME or f.name.startswith(("OFL-Schibsted", "OFL-Tinos", "OFL-Newsreader")), f"{f.name} is not used any more"
        if f.suffix == ".woff2":
            assert f.name in css, f"{f.name} has no @font-face rule"


def test_every_file_has_a_font_face_rule_with_swap():
    css = read(THEME / "assets/css/tokens.css")
    faces = re.findall(r"@font-face\{([^}]*)\}", css)
    assert len(faces) == len(WANTED)
    seen = set()
    for f in faces:
        family = re.search(r"font-family:'([^']+)'", f).group(1)
        weight = re.search(r"font-weight:([\d ]+);", f).group(1).strip()
        src = re.search(r"url\('\.\./fonts/([^'?]+)\?v=\d+'\)", f).group(1)    # the address carries ?v=N (see test_font_addresses_carry_one_version_in_css_and_preload)
        assert "font-display:swap" in f, f"{src}: text must stay visible while the font loads"
        assert (FONTS / src).exists() and WANTED[src] == (family, weight)
        seen.add(src)
    assert seen == set(WANTED)


def test_the_marquees_serif_is_declared_with_swap_self_hosted_and_used_by_the_marquee_alone():
    css = read(THEME / "assets/css/home.css")
    faces = re.findall(r"@font-face\{([^}]*)\}", css)
    assert len(faces) == len(WANTED_HOME)
    for f in faces:
        family = re.search(r"font-family:'([^']+)'", f).group(1)
        style = re.search(r"font-style:(\w+);", f).group(1)
        weight = re.search(r"font-weight:(\d+);", f).group(1)
        src = re.search(r"url\('\.\./fonts/([^'?]+)\?v=\d+'\)", f).group(1)
        assert "font-display:swap" in f and WANTED_HOME[src] == (family, weight, style), src
    users = [(n, m) for n, c in {p.name: read(p) for p in (THEME / "assets/css").glob("*.css")}.items() for m in re.findall(r"[^{}]*\{[^{}]*var\(--font-editorial\)[^{}]*\}", c)]
    assert users and all(n == "home.css" and ".marquee__item" in m for n, m in users), f"the editorial serif belongs to the marquee alone: {users}"
    assert not re.search(r"font-weight:\s*[5-9]00[^;]*;[^}]*font-editorial", css), "regular weight only: it is a display face, not a bold one"


def test_the_serif_is_used_for_the_wordmark_alone_and_never_in_bold():
    css = {p.name: read(p) for p in (THEME / "assets/css").glob("*.css")}
    assert re.search(r"--font-serif:'Tinos','Times New Roman',Times,serif", css["tokens.css"]), "Times New Roman is the fallback if the file ever fails"
    users = [(n, m) for n, c in css.items() for m in re.findall(r"[^{}]*\{[^{}]*var\(--font-serif\)[^{}]*\}", c)]
    assert len(users) == 1 and users[0][0] == "base.css" and ".brand__os" in users[0][1], f"the serif belongs to the FinanceOS wordmark only: {users}"
    assert re.search(r"font:400 \d+px/1 var\(--font-serif\)", users[0][1]), "regular weight: the owner asked for no heavy bold on the wordmark"


def test_the_font_stack_names_the_licensed_face_first_and_the_free_one_second():
    """Founders Grotesk (Klim Type Foundry) is a paid licence and is not shipped. The stack is ready for it: if the owner buys it and declares it, it takes over."""
    css = read(THEME / "assets/css/tokens.css")
    stack = re.search(r"--font:([^;]+);", css).group(1)
    assert stack.startswith("'Founders Grotesk','Schibsted Grotesk'"), stack
    assert not re.search(r"font-family:'Founders Grotesk'", css), "do not declare a font that is not licensed and not in the repository"
    for p in (THEME / "assets/css").glob("*.css"):
        assert not re.search(r"var\(--font-(display|body)\)", read(p)), f"{p.name} uses a font token that no longer exists"


def test_no_google_font_hosts_anywhere():
    bad = []
    for p in list(THEME.rglob("*")) + list((ROOT / "wordpress/wp-content/plugins").rglob("*")) + list((ROOT / "wordpress/wp-content/mu-plugins").rglob("*")):
        if p.is_file() and p.suffix in {".php", ".css", ".js", ".html"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"fonts\.(googleapis|gstatic)\.com|use\.typekit|fonts\.bunny", text):
                bad.append(p.relative_to(ROOT).as_posix())
    assert not bad, f"third-party font hosts found in: {bad}"


def test_every_weight_used_in_css_is_inside_the_variable_range():
    used = set()
    for css in (THEME / "assets/css").glob("*.css"):
        used |= {int(w) for w in re.findall(r"font-weight:\s*(\d{3})", read(css))}
        used |= {int(w) for w in re.findall(r"font:\s*(\d{3})\s", read(css))}
    assert used and all(400 <= w <= 900 for w in used), f"weights outside the variable file's range: {sorted(used)}"


def test_font_addresses_carry_one_version_in_css_and_preload():
    """Fonts are cached for 30 days as immutable, so their address carries ?v=N. The preload must use exactly the @font-face address, or the browser downloads the font twice."""
    php = read(THEME / "inc/enqueue.php")
    ver = re.search(r"const WEAM_FONT_VER = '(\d+)';", php).group(1)
    assert "'?v=' . WEAM_FONT_VER" in php, "the preload must add the version"
    for css_name in ("tokens.css", "home.css"):
        urls = re.findall(r"url\('\.\./fonts/([^'?]+)(\?v=\d+)?'\)", read(THEME / "assets/css" / css_name))
        assert urls, css_name
        for name, q in urls:
            assert q == f"?v={ver}", f"{css_name}: {name} must end in ?v={ver} (raise WEAM_FONT_VER and every ?v= together)"


def test_enqueue_preloads_the_font_and_versions_assets_by_mtime():
    php = read(THEME / "inc/enqueue.php")
    assert 'rel="preload"' in php and "schibsted-grotesk-wght.woff2" in php and "tinos-400.woff2" in php and "crossorigin" in php
    assert not re.search(r"source-serif|libre-franklin|ibm-plex|anton|montserrat", php, re.I)
    assert "filemtime" in php and "fonts.googleapis" not in php


@live
def test_font_is_served_immutable_with_the_right_type():
    r = httpx.get(f"{BASE}/wp-content/themes/weam/assets/fonts/schibsted-grotesk-wght.woff2")
    assert r.status_code == 200 and r.headers["content-type"].startswith("font/woff2")
    assert "immutable" in r.headers["cache-control"] and r.content[:4] == b"wOF2"


@live
def test_home_html_preloads_the_font():
    html = httpx.get(f"{BASE}/").text
    for font in ("schibsted-grotesk-wght.woff2", "tinos-400.woff2"):
        assert re.search(rf'<link rel="preload" href="[^"]*{re.escape(font)}\?v=\d+"[^>]+as="font"', html), font


@live
def test_browser_loads_fonts_only_from_our_origin():
    async def go():
        return await probe.probe_url(f"{BASE}/")

    p = asyncio.run(go())
    from urllib.parse import urlparse
    assert p.hosts == {urlparse(BASE).netloc}, f"third-party hosts contacted: {p.hosts}"
    loaded = {(f["family"], int(str(f["weight"]).split()[0])) for f in p.fonts if f["status"] == "loaded"}      # a variable face reports its range ("400 900"): the first number is enough here
    assert any(fam == "Schibsted Grotesk" for fam, _ in loaded) and any(fam == "Tinos" for fam, _ in loaded), loaded
    assert any(fam == "Newsreader Display" for fam, _ in loaded), "the home page's marquee serif loads from our own origin too"
    failed = [r["url"] for r in p.requests if (r["status"] >= 400 or r["status"] == 0) and not _known_gap(r["url"])]
    assert not failed, failed
    assert not [e for e in p.console_errors if not _known_gap(e)], p.console_errors
    assert not p.horizontal_overflow
