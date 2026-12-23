"""
FILE: tests/qa/test_logos.py
DOES: Tests the logo pipeline end to end (Task 1.2): permission register, SVG safety, theme sync, name consistency, PHP file lookup, footer line.
HOLDS: Unit tests of scripts/check_logos.py on throw-away folders, repo-state guards (no logo may ship without an approved permission row),
      consistency of tools.txt / hero tiles / catalogue / CSV, a PHP CLI test of weam_scan_logos, and live checks of the SVG sandbox header and
      the rendered page (text fallbacks, no wasted logo requests). Live tests need GATEWAY_URL.
"""
import asyncio
import csv
import json
import os
import re
import subprocess
from pathlib import Path

import httpx
import pytest
from qa_helpers import ROOT, find_php, load_script, read

cl = load_script("check_logos")
probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
PHP = find_php()
live = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set")
SAFE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><defs><path id="a" d="M0 0h10v10z"/></defs><use href="#a" fill="#ee3d50"/></svg>'
HEADER = "file,vendor,category,hero_tile,status,source_url,licence_or_rule,date_checked,approved_by,notes\n"
APPROVED = "xero.svg,Xero,Accounting,yes,approved,https://example.test/brand,Partner kit v3,2026-12-01,Jane Doe,\n"


def make_root(tmp_path, rows=HEADER + APPROVED, tools=("xero",), svgs=None, theme=True):
    (tmp_path / "logos/tools").mkdir(parents=True)
    (tmp_path / "logos/company").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/LOGO_PERMISSIONS.csv").write_text(rows, encoding="utf-8")
    lines = [f"{t}.svg | {t.title()} | Accounting | hero tile: YES" for t in ("xero", "slack")]
    (tmp_path / "logos/tools.txt").write_text("\n".join(lines), encoding="utf-8")
    for t in tools:
        body = (svgs or {}).get(t, SAFE_SVG)
        (tmp_path / f"logos/tools/{t}.svg").write_text(body, encoding="utf-8")
        if theme:
            dest = tmp_path / cl.THEME_LOGOS / "tools"
            dest.mkdir(parents=True, exist_ok=True)
            (dest / f"{t}.svg").write_text(body, encoding="utf-8")
    return tmp_path


# ---- the audit script itself ---------------------------------------------------------------------------------
def test_missing_lists_only_absent_files(tmp_path):
    root = make_root(tmp_path)
    assert [m[0] for m in cl.missing(root)] == ["slack"]


def test_a_fully_approved_logo_passes_every_audit(tmp_path):
    root = make_root(tmp_path)
    assert cl.permission_problems(root) == [] and cl.svg_problems(root) == [] and cl.sync_problems(root) == []


@pytest.mark.parametrize("row,expect", [
    ("", "no row"),
    ("xero.svg,Xero,Accounting,yes,not_started,,,,,\n", "not 'approved'"),
    ("xero.svg,Xero,Accounting,yes,requested,https://x,rule,2026-12-01,,\n", "not 'approved'"),
    ("xero.svg,Xero,Accounting,yes,approved,,rule,2026-12-01,Jane,\n", "source_url"),
    ("xero.svg,Xero,Accounting,yes,approved,https://x,rule,2026-12-01,,\n", "approved_by"),
    ("xero.svg,Xero,Accounting,yes,approved,https://x,rule,,Jane,\n", "date_checked"),
    ("xero.svg,Xero,Accounting,yes,approved,https://x,,2026-12-01,Jane,\n", "licence_or_rule"),
    ("xero.svg,Xero,Accounting,yes,denied,https://x,rule,2026-12-01,Jane,\n", "not 'approved'"),
])
def test_logo_without_a_complete_approval_is_rejected(tmp_path, row, expect):
    root = make_root(tmp_path, rows=HEADER + row)
    problems = cl.permission_problems(root)
    assert len(problems) == 1 and expect in problems[0]


@pytest.mark.parametrize("body,why", [
    ('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', "<script>"),
    ('<svg xmlns="http://www.w3.org/2000/svg" onload="x()"></svg>', "event-handler"),
    ('<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:alert(1)"><rect/></a></svg>', "javascript"),
    ('<svg xmlns="http://www.w3.org/2000/svg"><image href="https://evil.test/p.png"/></svg>', "outside the file"),
    ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="x"><use xlink:href="http://evil.test/a.svg#a"/></svg>', "outside the file"),
    ('<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><div/></foreignObject></svg>', "embedded-content"),
    ('<!DOCTYPE svg [<!ENTITY x "boom">]><svg xmlns="http://www.w3.org/2000/svg"/>', "entit"),
    ('<svg xmlns="http://www.w3.org/2000/svg"><style>@import "https://evil.test/a.css";</style></svg>', "external"),
    ("<html><body>not a logo</body></html>", "not an SVG"),
])
def test_unsafe_svgs_are_rejected(tmp_path, body, why):
    root = make_root(tmp_path, svgs={"xero": body})
    problems = cl.svg_problems(root)
    assert problems and any(why in p for p in problems), problems


def test_internal_fragment_links_are_allowed(tmp_path):
    root = make_root(tmp_path, svgs={"xero": SAFE_SVG})
    assert cl.svg_problems(root) == []


def test_sync_reports_absent_stale_and_orphan_theme_copies(tmp_path):
    root = make_root(tmp_path, theme=False)
    assert "not copied" in cl.sync_problems(root)[0]
    root2 = make_root(tmp_path / "b")
    (root2 / cl.THEME_LOGOS / "tools/xero.svg").write_text(SAFE_SVG + "<!-- old -->", encoding="utf-8")
    assert "differs" in cl.sync_problems(root2)[0]
    (root2 / "logos/tools/xero.svg").unlink()
    assert any("orphan" in p for p in cl.sync_problems(root2))


# ---- the repository as it is now -----------------------------------------------------------------------------
def test_no_logo_in_the_repo_lacks_an_approved_permission_row():
    assert cl.permission_problems() == [], "a logo file exists without a complete 'approved' row in docs/LOGO_PERMISSIONS.csv"


def test_every_logo_file_in_the_repo_is_safe_and_synced():
    assert cl.svg_problems() == []
    assert cl.sync_problems() == []


def test_permission_register_covers_every_listed_file_once():
    with (ROOT / "docs/LOGO_PERMISSIONS.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    stems = [Path(r["file"]).stem for r in rows]
    assert len(stems) == len(set(stems)), "duplicate rows"
    assert {w[0] for w in cl.wanted()} <= set(stems) and "weam" in stems
    assert all(r["status"] in {"not_started", "requested", "approved", "denied", "text_only", "owner_supplied"} for r in rows)
    assert len(rows) == len(cl.wanted()) + 1


def test_hero_tiles_catalogue_and_checklist_agree():
    tools = {w[0]: w[2] for w in cl.wanted()}
    hero = re.findall(r"'slug'=>'([a-z0-9-]+)'", read(THEME / "inc/hero-data.php"))
    assert len(hero) == 7 and len(set(hero)) == 7 and set(hero) <= set(tools) and all(tools[h] for h in hero), "a tool shown in the hero must be marked as hero in tools.txt"
    assert sum(tools.values()) >= 7
    catalogue = json.loads(read(ROOT / "services/integrations/data/integrations.json"))["items"]
    assert {i["logo"] for i in catalogue} == set(tools), "catalogue `logo` fields and logos/tools.txt must list the same files"


def test_footer_carries_the_exact_non_affiliation_line():
    footer = read(THEME / "footer.php")
    assert ("Product names and logos are trademarks of their respective owners. "
            "weam|FinanceOS is not affiliated with or endorsed by them unless stated.") in footer


def test_nginx_sandboxes_svg_before_the_generic_static_rule():
    conf = read(ROOT / "infra/nginx/weam-server.conf")
    svg, generic = conf.index(r"location ~* \.svg$"), conf.index("location ~* \\.(?:css|js")
    assert svg < generic, "regex locations match in file order: the svg rule must come first"
    block = conf[svg:generic]
    assert "sandbox" in block and "default-src 'none'" in block and "weam-headers.conf" in block


# ---- PHP lookup -----------------------------------------------------------------------------------------------
@pytest.mark.skipif(not PHP, reason="php not installed")
def test_php_scan_prefers_svg_then_png_then_webp_then_avif_and_ignores_the_rest(tmp_path):
    for name in ("a.svg", "a.png", "b.png", "b.webp", "c.webp", "c.avif", "f.avif", "d.txt", "e.svg.bak", ".gitkeep"):
        (tmp_path / name).write_text("x", encoding="utf-8")
    code = ("define('ABSPATH',1); require $argv[1]; echo json_encode(weam_scan_logos($argv[2]));")
    out = subprocess.run([PHP, "-r", code, str(THEME / "inc/logo-helper.php"), str(tmp_path)], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == {"a": "a.svg", "b": "b.png", "c": "c.webp", "f": "f.avif"}


@pytest.mark.skipif(not PHP, reason="php not installed")
def test_php_scan_of_a_missing_folder_is_empty(tmp_path):
    code = "define('ABSPATH',1); require $argv[1]; echo json_encode(weam_scan_logos($argv[2]));"
    out = subprocess.run([PHP, "-r", code, str(THEME / "inc/logo-helper.php"), str(tmp_path / "nope")], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == []


# ---- live stack -----------------------------------------------------------------------------------------------
@live
def test_rendered_footer_has_the_line_and_the_page_has_no_logo_requests_while_files_are_missing():
    html = httpx.get(f"{BASE}/?nocache=1").text          # content test: never read a cached copy
    assert 'data-legal="trademarks"' in html and "not affiliated with or endorsed by them unless stated" in html
    assert "assets/logos/" not in re.sub(r'"logoBase":"[^"]*"', "", html), "no <img> may point at a logo that does not exist"
    if not cl.present_files():
        assert html.count('class="tile__label"') == 24, "text labels stand in for the 24 hero logos"


@live
def test_logo_wall_is_text_only_when_no_files_exist_and_makes_no_logo_requests():
    if cl.present_files():
        pytest.skip("real logos present")

    async def go():
        async with probe.Browser() as b:
            page = await b.new_page()
            p = await page.goto(f"{BASE}/", settle_ms=2500)
            items = await page.evaluate("document.querySelectorAll('.wall__item').length")
            imgs = await page.evaluate("document.querySelectorAll('.wall__item img').length")
            first = await page.evaluate("document.querySelector('.wall__item b').textContent")
            return p, items, imgs, first

    p, items, imgs, first = asyncio.run(go())
    assert items == len(json.loads(read(ROOT / "services/integrations/data/integrations.json"))["items"])
    assert imgs == 0 and first
    assert not [r for r in p.requests if "/assets/logos/" in r["url"]], "wasted requests for missing logos"


def test_a_logo_address_changes_when_the_file_does():
    """Logos are cached for 30 days as immutable, so weam_logo_url() adds the file's modification time; a browser that kept an old answer for the bare address asks again."""
    helper = read(THEME / "inc/logo-helper.php")
    assert "'?ver=' . filemtime($path)" in helper and "get_theme_file_path(" in helper


@live
def test_every_logo_on_the_home_page_has_a_versioned_address_that_loads():
    html = httpx.get(f"{BASE}/?nocache=1").text
    srcs = re.findall(r'<img[^>]+src="([^"]*/assets/logos/[^"]+)"', html)
    assert srcs, "the home page shows logos"
    for src in sorted(set(srcs)):
        assert re.search(r"\?ver=\d+$", src), f"{src} has no version"
        r = httpx.get(src)
        assert r.status_code == 200 and r.headers["content-type"].startswith("image/") and "immutable" in r.headers["cache-control"], src


@live
def test_svg_is_served_sandboxed_and_immutable():
    wp = Path(os.getenv("WEAM_WP_DIR", str(Path.home() / "weam-tools/wp")))
    up = wp / "wp-content/uploads"
    if not up.exists():
        pytest.skip("local WordPress uploads folder not found")
    f = up / "_qa_probe.svg"
    f.write_text(SAFE_SVG, encoding="utf-8")
    try:
        r = httpx.get(f"{BASE}/wp-content/uploads/_qa_probe.svg")
        assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
        csp = r.headers["content-security-policy"]
        assert "sandbox" in csp and "default-src 'none'" in csp
        assert "immutable" in r.headers["cache-control"] and r.headers["x-content-type-options"] == "nosniff"
        assert len(r.headers.get_list("content-security-policy")) == 1
    finally:
        f.unlink(missing_ok=True)


def test_an_owner_supplied_logo_ships_but_only_with_the_owner_and_a_date_recorded(tmp_path):
    ok = make_root(tmp_path / "ok", rows=HEADER + "xero.svg,Xero,Accounting,yes,owner_supplied,,owner supplied the file,2026-12-13,owner,\n")
    assert cl.permission_problems(ok) == [] and cl.owner_supplied(ok) == ["xero.svg"]
    bad = make_root(tmp_path / "bad", rows=HEADER + "xero.svg,Xero,Accounting,yes,owner_supplied,,,,,\n")
    assert "approved_by" in " ".join(cl.permission_problems(bad)) and "date_checked" in " ".join(cl.permission_problems(bad))


def test_the_logos_the_owner_supplied_are_recorded_as_unverified_not_as_approved():
    rows = {Path(r["file"]).stem: r for r in csv.DictReader((ROOT / "docs/LOGO_PERMISSIONS.csv").open(encoding="utf-8", newline=""))}
    for stem in ("housecall-pro", "jobber", "netsuite", "quickbooks", "sage-intacct", "servicetitan", "xero"):
        assert rows[stem]["status"] == "owner_supplied", f"{stem}: we do not know the vendor's rules, so it must not say approved"
    assert rows["weam"]["status"] == "approved" and rows["weam"]["file"].endswith("weam.avif")
