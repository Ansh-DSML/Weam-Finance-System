"""
FILE: scripts/check_claims.py
DOES: Reads docs/CLAIMS_REGISTER.md and reports which claims on the site still lack evidence; with --launch it fails until none do.
HOLDS: parse() of the register table into rows, classify() into verified / labelled-example / unverified, main() with a summary and the --launch gate.
      "Used on the site" means the Where used column is not "not used" / "do not use" / "n/a".
"""
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "docs/CLAIMS_REGISTER.md"
UNUSED = re.compile(r"^(not used|do not use|n/a|none)", re.I)
LABELLED = re.compile(r"^(demo|illustrative)", re.I)


@dataclass
class Claim:
    num: int
    claim: str
    where: str
    status: str
    evidence: str
    safe: str

    @property
    def used(self) -> bool:
        return not UNUSED.match(self.where.strip())

    @property
    def state(self) -> str:
        s = self.status.strip().lower()
        if s.startswith("verified"):
            return "verified"
        if LABELLED.match(s):
            return "labelled"           # shown, but labelled as example / demo data on the page itself
        return "unverified"


def parse(text: str) -> list[Claim]:
    rows = []
    for line in text.splitlines():
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]     # \| inside a cell is a literal pipe (the brand is weam|FinanceOS)
        if len(cells) >= 6 and cells[0].isdigit():
            rows.append(Claim(int(cells[0]), *cells[1:6]))
    return rows


def blockers(rows: list[Claim]) -> list[Claim]:
    """Claims that are on the site and are neither verified nor labelled as illustrative or demo."""
    return [r for r in rows if r.used and r.state == "unverified"]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    rows = parse(REGISTER.read_text(encoding="utf-8"))
    on_site = [r for r in rows if r.used]
    counts = {s: sum(1 for r in on_site if r.state == s) for s in ("verified", "labelled", "unverified")}
    print(f"{len(rows)} claims, {len(on_site)} used on the site: {counts['verified']} verified, {counts['labelled']} labelled example/demo, {counts['unverified']} unverified")
    bad = blockers(rows)
    for r in bad:
        print(f"  #{r.num} {r.claim[:60]}  [{r.status[:50]}]  needs: {r.evidence[:60]}")
    if "--launch" in argv and bad:
        print(f"LAUNCH BLOCKED: {len(bad)} claim(s) need evidence, wording changes or removal (docs/CLAIMS_REGISTER.md)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
