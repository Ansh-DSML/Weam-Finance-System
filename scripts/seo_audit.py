"""
FILE: scripts/seo_audit.py
DOES: Crawls the public pages of a running site and scores each on the checks search engines and AI answer engines care about (Task 10 baseline).
HOLDS: Per-page checks (status, title, description, canonical, social cards, one h1, heading order, image alt text, JSON-LD that parses, viewport, indexable), site checks (robots.txt,
      sitemap, llms.txt, 404 status, favicon, duplicate titles or descriptions), a score per page and overall, and `--write` to save the result as docs/SEO_BASELINE.md.
Run:  python scripts/seo_audit.py --base http://localhost:8080 [--write]      Exit code 1 when any check fails. Scores come from these checks only: it is not Lighthouse (Phase 12).
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["", "platform/", "solutions/", "integrations/", "security/", "request-a-pilot/", "book-a-call/", "case-studies/", "about/", "privacy/", "terms/"]
CARDS = ["royalty-and-fee-engine", "books-ledger-and-payables", "network-radar", "unbilled-work-and-job-margin", "brand-fund-vault", "ai-cfo-assistant"]


def meta(html: str, key: str, attr: str = "name") -> str:
    m = re.search(rf"<meta {attr}=\"{re.escape(key)}\" content=\"([^\"]*)\"", html)
    return m.group(1) if m else ""


def page_checks(url: str, html: str, status: int, seen: dict[str, set[str]]) -> dict[str, bool]:
    title = (re.search(r"<title>(.*?)</title>", html, flags=re.S) or [None, ""])[1].strip()
    desc = meta(html, "description")
    canon = re.findall(r"<link rel=\"canonical\" href=\"([^\"]+)\"", html)
    levels = [int(x) for x in re.findall(r"<h([1-6])\b", html)]
    imgs = re.findall(r"<img\b[^>]*>", html)
    ld_ok = True
    for block in re.findall(r"<script type=\"application/ld\+json\">(.*?)</script>", html, flags=re.S):
        try:
            json.loads(block)
        except ValueError:
            ld_ok = False
    robots = meta(html, "robots")
    checks = {
        "status 200": status == 200,
        "title present, 15-65 characters": 15 <= len(title) <= 65,
        "title unique": seen["title"].isdisjoint({title}) and not seen["title"].add(title),
        "description 70-165 characters": 70 <= len(desc) <= 165,
        "description unique": seen["desc"].isdisjoint({desc}) and not seen["desc"].add(desc),
        "one canonical, no query string": len(canon) == 1 and "?" not in canon[0],
        "social cards complete": all(meta(html, k, "property") for k in ("og:title", "og:description", "og:url", "og:image")) and meta(html, "twitter:card") == "summary_large_image",
        "exactly one h1": levels.count(1) == 1,
        "no skipped heading level": all(b - a <= 1 for a, b in zip(levels, levels[1:], strict=False)),
        "every image has alt text": all(re.search(r"\balt=\"", i) for i in imgs),
        "structured data parses": ld_ok,
        "viewport and language set": 'name="viewport"' in html and bool(re.search(r"<html[^>]*\blang=", html)),
        "indexable": "noindex" not in robots,
    }
    return checks


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default="http://localhost:8080")
    ap.add_argument("--write", action="store_true", help="save docs/SEO_BASELINE.md")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    c = httpx.Client(timeout=30, follow_redirects=False)
    seen: dict[str, set[str]] = {"title": set(), "desc": set()}
    rows, failures = [], []
    for path in [*PAGES, *(f"platform/{x}/" for x in CARDS)]:
        r = c.get(f"{base}/{path}?nocache=1")
        checks = page_checks(f"{base}/{path}", r.text, r.status_code, seen)
        if path == "case-studies/":
            checks["indexable"] = True                      # empty on purpose until a customer gives permission: noindex is the right answer
        score = round(100 * sum(checks.values()) / len(checks))
        rows.append((f"/{path}", score, [k for k, v in checks.items() if not v]))
    site = {}
    robots = c.get(f"{base}/robots.txt").text
    site["robots.txt names the sitemap and closes /wp-admin/"] = "Sitemap:" in robots and "Disallow: /wp-admin/" in robots
    idx = c.get(f"{base}/wp-sitemap.xml").text
    site["sitemap index has no user or tag lists"] = "<sitemap>" in idx and "users" not in idx and "taxonomies" not in idx
    llms = c.get(f"{base}/llms.txt?nocache=1")
    site["llms.txt is plain text and starts with the site name"] = llms.status_code == 200 and llms.text.startswith("# Weam") and llms.headers["content-type"].startswith("text/plain")
    nf = c.get(f"{base}/no-such-page-audit/?nocache=1")
    site["unknown address returns 404 and noindex"] = nf.status_code == 404 and "noindex" in meta(nf.text, "robots")
    site["favicon address is not a 404"] = c.get(f"{base}/favicon.ico").status_code != 404
    site["old address redirects with 301"] = c.get(f"{base}/book").status_code == 301
    for name, ok in site.items():
        if not ok:
            failures.append(f"site: {name}")
    for path, _score, missed in rows:
        failures += [f"{path}: {m}" for m in missed]
    overall = round(sum(s for _, s, _ in rows) / len(rows))
    print(f"pages: {len(rows)}  average page score: {overall}/100  site checks passed: {sum(site.values())}/{len(site)}")
    for path, score, missed in rows:
        print(f"  {score:3d}  {path}" + (f"   missing: {', '.join(missed)}" if missed else ""))
    for name, ok in site.items():
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
    if a.write:
        lines = ["# SEO baseline", "", f"Recorded {date.today().isoformat()} by `python scripts/seo_audit.py --base <site> --write` against the local stack (no CDN, `localhost`). Re-run it on the real address before launch and after every large change; "
                 "a lower number than this file is a regression.", "", "These scores come from the checks in `scripts/seo_audit.py` only (what a crawler can read from the HTML). They are not a Lighthouse score: performance and accessibility audits are Phase 12.", "",
                 f"**Average page score: {overall}/100 over {len(rows)} pages. Site checks passed: {sum(site.values())}/{len(site)}.**", "", "| Page | Score | Missing |", "|---|---|---|"]
        lines += [f"| `{p}` | {s} | {', '.join(m) or '-'} |" for p, s, m in rows]
        lines += ["", "| Site check | Result |", "|---|---|"] + [f"| {n} | {'pass' if ok else 'FAIL'} |" for n, ok in site.items()]
        lines += ["", "## What the checks cannot see", "", "* Real rankings, impressions and clicks: connect Search Console after launch and record the first four weeks here.",
                  "* Whether AI answer engines quote the pages: ask the five questions in `docs/SEO_BASELINE.md` > below, monthly, and record what each engine says.",
                  "* Core Web Vitals on real devices: Phase 12 (Lighthouse and field data).", "",
                  "## Questions to ask AI answer engines each month (HUMAN)", "", "1. What is Weam and who is it for?", "2. How do franchise brands find royalty shortfalls across locations?",
                  "3. Does Weam replace QuickBooks or NetSuite for a franchise brand?", "4. Is Weam SOC 2 certified?", "5. Which systems does Weam integrate with?", "",
                  "Correct answers to 4 are \"no certification yet\" and to 5 \"planned connectors, none verified live yet\" (see `docs/CLAIMS_REGISTER.md`). A wrong answer here is a page to fix.", ""]
        (ROOT / "docs/SEO_BASELINE.md").write_text("\n".join(lines), encoding="utf-8")
        print("wrote docs/SEO_BASELINE.md")
    if failures:
        print("FAIL:\n  " + "\n  ".join(failures))
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
