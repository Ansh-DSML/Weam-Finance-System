"""
FILE: scripts/make_og_image.py
DOES: Draws the 1200x630 picture shown when a page of the site is shared (Open Graph and Twitter card), using the theme's own font and the owner's white and yellow palette (Task 10.1).
HOLDS: A small HTML card, rendered to PNG by a throw-away headless Chrome (its own temporary profile: your Chrome windows are never touched), and a size check.
      The picture states only the tagline: no number, customer, logo or certificate, so it can never contradict docs/CLAIMS_REGISTER.md.
Run:  python scripts/make_og_image.py   (needs Chrome or Edge; writes wordpress/wp-content/themes/weam/assets/img/og-default.png)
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
@font-face{font-family:"Schibsted Grotesk";src:url("%(sans)s");font-weight:400 900}
@font-face{font-family:"Tinos";src:url("%(serif)s");font-weight:400}
html,body{margin:0;width:1200px;height:630px;background:#FFC90C;overflow:hidden}
.card{box-sizing:border-box;position:relative;width:1200px;height:630px;padding:72px 80px;display:flex;flex-direction:column;justify-content:space-between;color:#362C14;font-family:"Schibsted Grotesk"}
.sun{position:absolute;right:-260px;bottom:-330px;width:560px;height:560px;border-radius:50%%;background:#FEDE65}
.brand,h1,p{position:relative}
.brand{font:700 46px "Schibsted Grotesk";letter-spacing:-.01em}
.brand i{font-style:normal;color:#362C14;margin:0 14px;font-weight:300;opacity:.55}
.brand b{font:400 50px "Tinos";letter-spacing:0}
h1{font:700 96px/1.02 "Schibsted Grotesk";letter-spacing:-.025em;margin:0;max-width:900px}
p{font:500 32px/1.3 "Schibsted Grotesk";margin:0;color:#362C14;max-width:700px}
</style><div class="card"><div class="sun"></div><div class="brand">weam<i>|</i><b>FinanceOS</b></div><h1>Stop losing royalty you never see.</h1>
<p>Finance operations and intelligence for multi-location brands.</p></div>"""


def main() -> int:
    chrome = find_chrome()
    if not chrome:
        print("Chrome or Edge is needed to draw the picture.")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "card.html"
        page.write_text(CARD % {"sans": (THEME / "assets/fonts/schibsted-grotesk-wght.woff2").as_uri(), "serif": (THEME / "assets/fonts/tinos-400.woff2").as_uri()}, encoding="utf-8")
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
