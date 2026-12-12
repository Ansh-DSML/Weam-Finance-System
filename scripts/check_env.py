"""
FILE: scripts/check_env.py
DOES: Audits a .env file before you start the stack or deploy (Task 0.3 'done when' gate).
HOLDS: problems() (pure, testable) and a CLI. Flags change-me left behind, short or default secrets, a
      WEAM_HMAC_SECRET that differs from HMAC_SECRET, a database password that differs from POSTGRES_PASSWORD,
      missing variables versus .env.example and, with --production, dev-only settings. Never prints values.
"""
import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
LINE = re.compile(r"^([A-Z][A-Z0-9_]*)=(.*)$")
SECRETS = ["HMAC_SECRET", "WEAM_HMAC_SECRET", "INTERNAL_API_KEY", "WP_DB_PASSWORD", "WP_DB_ROOT_PASSWORD",
           "WP_ADMIN_PASSWORD", "POSTGRES_PASSWORD"]
MIN_LEN = 24
DEV_HOSTS = {"mailhog", "localhost", "127.0.0.1"}


def parse(text: str) -> dict[str, str]:
    return {m.group(1): m.group(2).strip() for line in text.splitlines() if (m := LINE.match(line))}


def problems(env_text: str, example_text: str, production: bool = False) -> list[str]:
    env, example = parse(env_text), parse(example_text)
    out: list[str] = []
    for name in sorted(set(example) - set(env)):
        out.append(f"{name} is in .env.example but missing from .env")
    for name, value in env.items():
        if "change-me" in value:
            out.append(f"{name} still contains the placeholder 'change-me'")
    for name in SECRETS:
        v = env.get(name, "")
        if name in env and "change-me" not in v and (len(v) < MIN_LEN or v.startswith("dev-")):
            out.append(f"{name} is too short or a dev default (need {MIN_LEN}+ random characters)")
    if env.get("HMAC_SECRET") and env.get("WEAM_HMAC_SECRET") and env["HMAC_SECRET"] != env["WEAM_HMAC_SECRET"]:
        out.append("WEAM_HMAC_SECRET must equal HMAC_SECRET (the plugin signs, the services verify)")
    url = env.get("LEAD_DATABASE_URL", "")
    if url.startswith("postgres") and env.get("POSTGRES_PASSWORD"):
        if unquote(urlparse(url).password or "") != env["POSTGRES_PASSWORD"]:
            out.append("the password inside LEAD_DATABASE_URL must equal POSTGRES_PASSWORD")
    if production:
        if env.get("ENV", "").lower() not in {"prod", "production", "staging"}:
            out.append("ENV must be prod, production or staging")
        if env.get("NOTIFY_SMTP_HOST", "") in DEV_HOSTS or not env.get("NOTIFY_SMTP_USER"):
            out.append("production needs a real SMTP host and user (not mailhog/localhost)")
        if not env.get("WP_SITE_URL", "").startswith("https://"):
            out.append("WP_SITE_URL must be https:// in production")
        if not env.get("LEAD_DATABASE_URL", "").startswith("postgresql"):
            out.append("LEAD_DATABASE_URL must point at Postgres in production")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--env", type=Path, default=ROOT / ".env")
    ap.add_argument("--example", type=Path, default=ROOT / ".env.example")
    ap.add_argument("--production", action="store_true")
    a = ap.parse_args(argv)
    if not a.env.exists():
        print(f"{a.env} not found. Run: python scripts/gen_env.py")
        return 1
    found = problems(a.env.read_text(encoding="utf-8"), a.example.read_text(encoding="utf-8"), a.production)
    for p in found:
        print("PROBLEM:", p)
    print("env OK" if not found else f"{len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
