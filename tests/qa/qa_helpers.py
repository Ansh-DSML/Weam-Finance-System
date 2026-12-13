"""
FILE: tests/qa/qa_helpers.py
DOES: Shared helpers for the cross-cutting QA tests (importable as `qa_helpers`).
HOLDS: ROOT path, repo file walker that skips caches and the virtualenv, small text helpers, a signed-in WordPress session for live tests of draft pages,
      WP-CLI, find_php() (the one place that knows where PHP is, so a test never hard-codes a Windows-only path), and page_data() (the site's page text as
      PHP itself reads it).
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", "node_modules", ".claude"}
SKIP_SUFFIX = {".db", ".pyc", ".woff2", ".woff", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".ico"}


# The lead service's admin routes are a 404 at the public gateway (Phase 11): tests that read them go to the service on its own loopback port.
LEAD_DIRECT = os.getenv("LEAD_DIRECT_URL", "http://127.0.0.1:8001")


def walk_repo() -> list[Path]:
    """Every tracked-looking file in the repo (no virtualenv, caches or secrets)."""
    out: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if p.name in {".env"} or p.suffix in SKIP_SUFFIX or p.name.endswith(".db-journal"):
            continue
        out.append(p)
    ignored = _git_ignored([p for p in out if len(p.relative_to(ROOT).parts) == 1])
    return sorted(p for p in out if p not in ignored)


def _git_ignored(paths: list[Path]) -> set[Path]:
    """Root files a .gitignore rule covers (private inputs such as the capability catalogue PDF). They are never committed, so they need no entry in docs/FILE_GUIDE.md."""
    import subprocess
    if not paths:
        return set()
    try:
        r = subprocess.run(["git", "check-ignore", "-z", "--stdin"], input="\0".join(p.name for p in paths), capture_output=True, text=True, cwd=ROOT, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return set()
    return {ROOT / name for name in r.stdout.split("\0") if name}


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def read(path: str | Path) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    return p.read_text(encoding="utf-8")


def load_script(name: str):
    """Import scripts/<name>.py as a module (scripts/ is not a package)."""
    import importlib.util

    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"weam_script_{name}", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def wp_admin_cookies(base: str) -> dict[str, str] | None:
    """Sign in to WordPress with the local .env admin account and return the session cookies (None when no .env or login fails)."""
    import httpx
    env: dict[str, str] = {}
    envfile = ROOT / ".env"
    if envfile.exists():
        for line in envfile.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    user, pw = env.get("WP_ADMIN_USER"), env.get("WP_ADMIN_PASSWORD")
    if not user or not pw:
        return None
    with httpx.Client(base_url=base, follow_redirects=False, timeout=30) as c:
        c.cookies.set("wordpress_test_cookie", "WP Cookie check")
        c.get("/wp-login.php")
        r = c.post("/wp-login.php", data={"log": user, "pwd": pw, "wp-submit": "Log In", "redirect_to": "/wp-admin/", "testcookie": "1"})
        cookies = {ck.name: ck.value for ck in c.cookies.jar if ck.name.startswith("wordpress_logged_in")}
        return cookies if cookies and r.status_code in (302, 303) else None


def wp_cli(*args: str, check: bool = True) -> str:
    """Run WP-CLI against the local no-Docker WordPress (skips the calling test when the toolchain is not installed)."""
    import shutil
    import subprocess

    import pytest
    home = Path.home() / "weam-tools"
    php, phar = home / "php/php.exe", home / "wp-cli.phar"
    if php.exists() and phar.exists():       # call PHP directly: going through wp.cmd would let cmd.exe mangle <, >, & and newlines in arguments
        cmd = [str(php), "-d", "memory_limit=512M", str(phar), f"--path={home / 'wp'}", *args]
    elif shutil.which("wp"):
        cmd = ["wp", *args]
    else:
        pytest.skip("WP-CLI not installed")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if check and r.returncode != 0:
        raise AssertionError(f"wp {' '.join(args)} failed: {r.stderr[-500:]}")
    return r.stdout.strip()


def find_php() -> str | None:
    """The PHP command line, or None. `php` on PATH first (a CI runner, Linux, macOS), then the portable copy the no-Docker Windows stack installs.

    This is the only place a test may look for PHP. The portable path exists on the developer's laptop and nowhere else, so a test that used it
    directly passed on Windows and crashed on the Linux CI runner (the first GitHub Actions run)."""
    found = shutil.which("php")
    if found:
        return found
    portable = Path.home() / "weam-tools/php/php.exe"
    return str(portable) if portable.exists() else None


def page_data() -> dict[str, dict]:
    """The words of every inner page from inc/page-data.php, read by PHP itself so a test sees exactly what the site sees (skips where PHP is not installed)."""
    import json
    import subprocess

    import pytest
    php = find_php()
    if not php:
        pytest.skip("PHP not installed (needed to read the page words exactly as WordPress does)")
    theme = ROOT / "wordpress/wp-content/themes/weam"
    code = ("define('ABSPATH','x'); function esc_html($s){return $s;} function esc_attr($s){return $s;} function esc_url($s){return $s;} function home_url($p=''){return $p;} "
            "function sanitize_title($s){return $s;} function sanitize_email($s){return $s;} function is_email($s){return true;} function wp_strip_all_tags($s){return $s;} "
            "function add_action(){} function add_filter(){} function register_nav_menus(){} function get_nav_menu_locations(){return [];} "
            "require " + json.dumps((theme / "inc/page-data.php").as_posix()) + "; $o=[]; foreach (['home','platform','solutions','up-to-100-locations','over-100-locations','integrations','security','request-a-pilot','book-a-call','case-studies','about','privacy','terms'] as $s) { $o[$s]=weam_page_data($s); } echo json_encode($o);")
    r = subprocess.run([php, "-r", code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)
