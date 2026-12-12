"""
FILE: scripts/analytics_report.py
DOES: Prints the funnel dashboards the team watches: hero completion, CTA split, form completion, calculator use (Task 10.4).
HOLDS: A call to the lead service's /admin/report (internal key from INTERNAL_API_KEY), a readable table, and --json for another tool. Only visitors who accepted usage counts appear.
Run:  python scripts/analytics_report.py [--days 7] [--lead-url http://127.0.0.1:8001]   (the admin routes are internal: never expose them through the public gateway)
"""
import argparse
import json
import os
import sys

import httpx


def pct(v) -> str:
    return "n/a (nobody could have)" if v is None else f"{v}%"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--lead-url", default=os.getenv("LEAD_URL", "http://127.0.0.1:8001"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    key = os.getenv("INTERNAL_API_KEY", "dev-internal-key")
    r = httpx.get(f"{a.lead_url}/api/v1/leads/admin/report", params={"days": a.days}, headers={"X-Internal-Key": key}, timeout=30)
    if r.status_code != 200:
        print(f"the lead service answered {r.status_code}: check --lead-url and INTERNAL_API_KEY")
        return 1
    d = r.json()
    if a.json:
        print(json.dumps(d, indent=2))
        return 0
    print(f"Last {d['days']} days{'  (row cap hit: numbers are a lower bound)' if d['truncated'] else ''}. Only visitors who accepted usage counts are included.\n")
    h, c, f, k = d["hero"], d["cta_split"], d["forms"], d["calculator"]
    print(f"Hero:        {h['viewed']} saw it, {h['completed']} finished the animation  ->  completion {pct(h['completion_rate_pct'])}")
    print(f"CTA split:   {c['total_clicks']} clicks")
    for name, e in c["by_cta"].items():
        places = ", ".join(f"{w} {n}" for w, n in e["top_places"].items())
        print(f"             {name:<8} {e['clicks']:>6} ({pct(e['share_pct'])})   mostly: {places}")
    print(f"Forms:       {f['sessions_with_cta_click']} clicked a CTA, {f['started']} started a form ({pct(f['cta_to_form_start_pct'])}), {f['submitted']} sent one  ->  completion {pct(f['completion_rate_pct'])}; error events: {f['error_events']}")
    print(f"Calculator:  {k['uses']} uses by {k['sessions']} visitors ({pct(k['of_hero_viewers_pct'])} of hero viewers); sandbox runs {k['sandbox_runs']}; assistant questions {k['assistant_questions']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
