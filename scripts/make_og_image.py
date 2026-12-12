"""
FILE: scripts/make_og_image.py
DOES: Draws the 1200x630 picture shown when a page of the site is shared (Open Graph and Twitter card), using the theme's own fonts and colours (Task 10.1).
HOLDS: A small HTML card, rendered to PNG by a throw-away headless Chrome (its own temporary profile: your Chrome windows are never touched), and a size check.
      The picture states only the tagline: no number, customer, logo or certificate, so it can never contradict docs/CLAIMS_REGISTER.md.
Run:  python scripts/make_og_image.py   (writes wordpress/wp-content/themes/weam/assets/img/og-default.png)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "wordpress/wp-content/themes/weam"
OUT = THEME / "assets/img/og-default.png"
sys.path.insert(0, str(Path(__file__).parent))
from browser_probe import find_chrome  # noqa: E402

CARD = """<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:Anton;src:url("%(anton)s");font-weight:400}
@font-face{font-family:Montserrat;src:url("%(mont)s");font-weight:700}
html,body{margin:0;width:1200px;height:630px;background:#EE3D50;overflow:hidden}
.card{box-sizing:border-box;width:1200px;height:630px;padding:72px 80px;display:flex;flex-direction:column;justify-content:space-between;color:#F8EDA0}
.brand{font:400 64px Anton;letter-spacing:.06em;text-transform:uppercase}
h1{font:400 84px/1.06 Anton;text-transform:uppercase;margin:0;max-width:1060px}
p{font:700 34px/1.3 Montserrat;margin:0;color:#2A0A12}
.bar{height:14px;width:220px;background:#2A0A12;border-radius:8px;margin-bottom:28px}
</style><div class="card"><div class="brand">weam</div><div><div class="bar"></div><h1>Live financial intelligence for multi-location brands</h1></div>
<p>Every location's sales, deposits and royalties, side by side.</p></div>"""


def main() -> int:
    chrome = find_chrome()
    if not chrome:
        print("Chrome or Edge is needed to draw the picture.")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "card.html"
        page.write_text(CARD % {"anton": (THEME / "assets/fonts/anton-400.woff2").as_uri(), "mont": (THEME / "assets/fonts/montserrat-700.woff2").as_uri()}, encoding="utf-8")
        OUT.parent.mkdir(parents=True, exist_ok=True)
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={Path(tmp) / 'profile'}", "--window-size=1200,630",
               "--force-device-scale-factor=1", "--virtual-time-budget=3000", f"--screenshot={OUT}", page.as_uri()]
        subprocess.run(cmd, capture_output=True, timeout=90, check=False)
    if not OUT.exists():
        print("Chrome did not write the picture.")
        return 1
    size = OUT.stat().st_size
    print(f"wrote {OUT.relative_to(ROOT)} ({size // 1024} KB)")
    return 0 if size < 400_000 else 1            # a share picture should stay small: platforms drop large ones


if __name__ == "__main__":
    raise SystemExit(main())
