"""
FILE: scripts/check_logos.py
DOES: Audits the logo folder: which files are still missing, whether each present logo has a recorded permission, whether each SVG is safe,
      and whether the theme copy matches the source.
HOLDS: wanted(), missing(), permission_problems() against docs/LOGO_PERMISSIONS.csv, svg_problems() (script, event handlers, external links,
      entities), sync_problems() (logos/ versus the theme's assets/logos), main() with exit 1 on any problem. A logo may only ship when its row
      says status=approved with a source URL, a date and an approver.
"""
import csv
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTS = ("svg", "png", "webp", "avif")
OWNER_SUPPLIED = "owner_supplied"      # the owner put the file in on their own decision; vendor permission was NOT verified. It may ship, and it is reported as such.
REQUIRED_WHEN_OWNER_SUPPLIED = ("date_checked", "approved_by")
THEME_LOGOS = Path("wordpress/wp-content/themes/weam/assets/logos")
PERMISSIONS = Path("docs/LOGO_PERMISSIONS.csv")
REQUIRED_WHEN_APPROVED = ("source_url", "licence_or_rule", "date_checked", "approved_by")

UNSAFE_SVG = [
    (r"<\s*script", "contains <script>"),
    (r"\bon[a-z]+\s*=", "contains an event-handler attribute"),
    (r"javascript\s*:", "contains a javascript: URL"),
    (r"<\s*(foreignObject|iframe|embed|object|audio|video)\b", "contains an embedded-content element"),
    (r"<!\s*(ENTITY|DOCTYPE[^>]*\[)", "declares entities (XML entity expansion)"),
    (r"data\s*:\s*text/html", "contains an embedded HTML document"),
    (r"(?:xlink:)?href\s*=\s*[\"'](?!#)[^\"']+", "links to something outside the file"),
    (r"@import|url\(\s*[\"']?https?:", "loads an external stylesheet or resource"),
]


def have(folder: Path, stem: str) -> Path | None:
    return next((folder / f"{stem}.{e}" for e in EXTS if (folder / f"{stem}.{e}").exists()), None)


def wanted(root: Path = ROOT) -> list[tuple[str, str, bool]]:
    """(file stem, tool name, is a hero tile) for each line of logos/tools.txt."""
    out = []
    for line in (root / "logos/tools.txt").read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 4 and parts[0].endswith(".svg"):
            out.append((parts[0][:-4], parts[1], parts[3].endswith("YES")))
    return out


def missing(root: Path = ROOT) -> list[tuple[str, str, bool]]:
    return [w for w in wanted(root) if not have(root / "logos/tools", w[0])]


def present_files(root: Path = ROOT) -> list[Path]:
    files: list[Path] = []
    for group in ("tools", "company"):
        folder = root / "logos" / group
        if folder.exists():
            files += sorted(p for p in folder.iterdir() if p.suffix[1:].lower() in EXTS)
    return files


def permissions(root: Path = ROOT) -> dict[str, dict[str, str]]:
    path = root / PERMISSIONS
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {Path(r["file"]).stem: r for r in csv.DictReader(fh)}


def permission_problems(root: Path = ROOT) -> list[str]:
    """A logo file without a complete, approved permission row must not ship."""
    rows = permissions(root)
    problems = []
    for f in present_files(root):
        row = rows.get(f.stem)
        if row is None:
            problems.append(f"{f.name}: no row in {PERMISSIONS.as_posix()}")
        elif row["status"].strip().lower() == OWNER_SUPPLIED:
            blank = [k for k in REQUIRED_WHEN_OWNER_SUPPLIED if not row.get(k, "").strip()]
            if blank:
                problems.append(f"{f.name}: owner_supplied but {', '.join(blank)} not filled in")
        elif row["status"].strip().lower() != "approved":
            problems.append(f"{f.name}: permission status is '{row['status'] or 'empty'}', not 'approved'")
        else:
            blank = [k for k in REQUIRED_WHEN_APPROVED if not row.get(k, "").strip()]
            if blank:
                problems.append(f"{f.name}: approved but {', '.join(blank)} not filled in")
    return problems


def owner_supplied(root: Path = ROOT) -> list[str]:
    """Files that ship on the owner's say-so only. Not a failure: a reminder that no vendor permission has been checked for them."""
    rows = permissions(root)
    return [f.name for f in present_files(root) if rows.get(f.stem, {}).get("status", "").strip().lower() == OWNER_SUPPLIED]


def svg_problems(root: Path = ROOT) -> list[str]:
    problems = []
    for f in present_files(root):
        if f.suffix.lower() != ".svg":
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"<\s*svg\b", text):
            problems.append(f"{f.name}: not an SVG document")
        for pattern, why in UNSAFE_SVG:
            if re.search(pattern, text, re.IGNORECASE):
                problems.append(f"{f.name}: {why}")
    return problems


def _digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sync_problems(root: Path = ROOT) -> list[str]:
    """The theme serves its own copy (scripts/sync-logos.ps1). Report files that are absent, stale or orphaned there."""
    problems = []
    for f in present_files(root):
        copy = root / THEME_LOGOS / f.parent.name / f.name
        if not copy.exists():
            problems.append(f"{f.parent.name}/{f.name}: not copied to the theme (run scripts/sync-logos.ps1)")
        elif _digest(copy) != _digest(f):
            problems.append(f"{f.parent.name}/{f.name}: theme copy differs from logos/ (run scripts/sync-logos.ps1)")
    source = {(f.parent.name, f.name) for f in present_files(root)}
    for group in ("tools", "company"):
        folder = root / THEME_LOGOS / group
        for p in sorted(folder.iterdir()) if folder.exists() else []:
            if p.suffix[1:].lower() in EXTS and (group, p.name) not in source:
                problems.append(f"{group}/{p.name}: in the theme but not in logos/ (orphan, may lack permission)")
    return problems


def main() -> int:
    miss = missing()
    total = len(wanted())
    print(f"tools: {total - len(miss)}/{total} present")
    for stem, name, hero in miss:
        print(f"  missing {stem}.svg  ({name}){'  [hero tile]' if hero else ''}")
    company_ok = have(ROOT / "logos/company", "weam") is not None
    print("company: weam logo " + ("present" if company_ok else "MISSING (logos/company/weam.svg)"))
    bad = 0
    ships_unverified = owner_supplied()
    if ships_unverified:
        print(f"note: {len(ships_unverified)} logo(s) ship on the owner's say-so, vendor permission not verified: {', '.join(ships_unverified)}")
    for title, fn in (("permission", permission_problems), ("safety", svg_problems), ("theme sync", sync_problems)):
        problems = fn()
        print(f"{title}: " + ("ok" if not problems else f"{len(problems)} problem(s)"))
        for line in problems:
            print("  " + line)
        bad += len(problems)
    return 0 if not miss and company_ok and not bad else 1


if __name__ == "__main__":
    sys.exit(main())
