"""
FILE: scripts/check_logos.py
DOES: Reports which logo files from logos/tools.txt are still missing.
HOLDS: Parses tools.txt, looks for each file (svg, png, webp) in logos/tools, checks
      logos/company/weam.*, prints a summary, exits 1 when anything is missing.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "logos"


def have(folder: Path, stem: str) -> bool:
    return any((folder / f"{stem}.{ext}").exists() for ext in ("svg", "png", "webp"))


def main() -> int:
    wanted = []
    for line in (LOGOS / "tools.txt").read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 4 and parts[0].endswith(".svg"):
            wanted.append((parts[0][:-4], parts[1], parts[3].endswith("YES")))
    missing = [w for w in wanted if not have(LOGOS / "tools", w[0])]
    print(f"tools: {len(wanted) - len(missing)}/{len(wanted)} present")
    for stem, name, hero in missing:
        print(f"  missing {stem}.svg  ({name}){'  [hero tile]' if hero else ''}")
    company_ok = have(LOGOS / "company", "weam")
    print("company: weam logo " + ("present" if company_ok else "MISSING (logos/company/weam.svg)"))
    return 0 if not missing and company_ok else 1


if __name__ == "__main__":
    sys.exit(main())
