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
WANTED = {"anton-400.woff2": ("Anton", 400), **{f"montserrat-{w}.woff2": ("Montserrat", w) for w in (400, 500, 600, 700, 800)}}
BASE = os.getenv("GATEWAY_URL")
probe = load_script("browser_probe")
live = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")


def _known_gap(text: str) -> bool:
    """Missing files owned by a later task: only the favicon (Task 10.1). Logo requests are no longer made while no logo file exists."""
    return "favicon.ico" in text


@pytest.mark.parametrize("name", sorted(WANTED))
def test_font_file_is_a_small_valid_woff2(name):
    data = (FONTS / name).read_bytes()
    assert data[:4] == b"wOF2", "not a WOFF2 file"
    assert 5_000 < len(data) < 60_000, f"{len(data)} bytes: wrong subset?"


def test_licences_ship_with_the_fonts():
    for name in ("OFL-Anton.txt", "OFL-Montserrat.txt"):
        text = read(FONTS / name)
        assert "SIL OPEN FONT LICENSE Version 1.1" in text.upper() or "SIL Open Font License, Version 1.1" in text


def test_every_file_has_a_font_face_rule_with_swap():
    css = read(THEME / "assets/css/tokens.css")
    faces = re.findall(r"@font-face\{([^}]*)\}", css)
    assert len(faces) == len(WANTED)
    seen = set()
    for f in faces:
        family = re.search(r"font-family:'([^']+)'", f).group(1)
        weight = int(re.search(r"font-weight:(\d+)", f).group(1))
        src = re.search(r"url\('\.\./fonts/([^']+)'\)", f).group(1)
        assert "font-display:swap" in f, f"{src}: text must stay visible while the font loads"
        assert (FONTS / src).exists() and WANTED[src] == (family, weight)
        seen.add(src)
    assert seen == set(WANTED)


def test_no_google_font_hosts_anywhere():
    bad = []
    for p in list(THEME.rglob("*")) + list((ROOT / "wordpress/wp-content/plugins").rglob("*")) + list((ROOT / "wordpress/wp-content/mu-plugins").rglob("*")):
        if p.is_file() and p.suffix in {".php", ".css", ".js", ".html"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"fonts\.(googleapis|gstatic)\.com|use\.typekit|fonts\.bunny", text):
                bad.append(p.relative_to(ROOT).as_posix())
    assert not bad, f"third-party font hosts found in: {bad}"


def test_every_weight_used_in_css_is_declared():
    declared = {w for _, w in WANTED.values() if _ == "Montserrat"}
    used = set()
    for css in (THEME / "assets/css").glob("*.css"):
        used |= {int(w) for w in re.findall(r"font-weight:\s*(\d{3})", read(css))}
        used |= {int(w) for w in re.findall(r"font:\s*(\d{3})\s", read(css)) if int(w) != 400}
    body_weights = used - {400}
    assert body_weights <= declared, f"CSS asks for weights with no file: {body_weights - declared}"


def test_display_font_is_never_faux_bolded():
    """Anton has one weight. Any bold on it makes the browser smear a fake one."""
    for css in (THEME / "assets/css").glob("*.css"):
        for line in read(css).splitlines():
            if "var(--font-display)" in line:
                m = re.search(r"font:\s*(\d{3})", line) or re.search(r"font-weight:\s*(\d{3})", line)
                assert not m or m.group(1) == "400", f"{css.name}: {line.strip()[:90]}"


def test_enqueue_preloads_anton_and_versions_assets_by_mtime():
    php = read(THEME / "inc/enqueue.php")
    assert 'rel="preload"' in php and "anton-400.woff2" in php and "crossorigin" in php
    assert "filemtime" in php and "fonts.googleapis" not in php


@live
def test_font_is_served_immutable_with_the_right_type():
    r = httpx.get(f"{BASE}/wp-content/themes/weam/assets/fonts/anton-400.woff2")
    assert r.status_code == 200 and r.headers["content-type"].startswith("font/woff2")
    assert "immutable" in r.headers["cache-control"] and r.content[:4] == b"wOF2"


@live
def test_home_html_preloads_the_display_font():
    html = httpx.get(f"{BASE}/").text
    assert re.search(r'<link rel="preload"[^>]+anton-400\.woff2[^>]+as="font"', html) or re.search(r'<link rel="preload" href="[^"]*anton-400\.woff2"', html)


@live
def test_browser_loads_fonts_only_from_our_origin():
    async def go():
        return await probe.probe_url(f"{BASE}/")

    p = asyncio.run(go())
    from urllib.parse import urlparse
    assert p.hosts == {urlparse(BASE).netloc}, f"third-party hosts contacted: {p.hosts}"
    loaded = {(f["family"], int(f["weight"])) for f in p.fonts if f["status"] == "loaded"}
    assert ("Anton", 400) in loaded and ("Montserrat", 400) in loaded
    failed = [r["url"] for r in p.requests if (r["status"] >= 400 or r["status"] == 0) and not _known_gap(r["url"])]
    assert not failed, failed
    assert not [e for e in p.console_errors if not _known_gap(e)], p.console_errors
    assert not p.horizontal_overflow
