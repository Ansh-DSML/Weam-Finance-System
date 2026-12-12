"""
FILE: scripts/gen_env.py
DOES: Creates a working .env from .env.example by replacing every "change-me" with a strong random secret.
HOLDS: generate() (pure, testable) and a CLI. Keeps HMAC_SECRET equal to WEAM_HMAC_SECRET and the password
      inside LEAD_DATABASE_URL equal to POSTGRES_PASSWORD. Never prints secret values, never overwrites an
      existing .env unless --force is given.
"""
import argparse
import re
import secrets
import sys
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER = "change-me"
SAME_AS = {"WEAM_HMAC_SECRET": "HMAC_SECRET"}          # plugin secret must equal the services' secret
PASSWORD_IN_URL = {"LEAD_DATABASE_URL": "POSTGRES_PASSWORD"}
LINE = re.compile(r"^([A-Z][A-Z0-9_]*)=(.*)$")


def generate(example: str, token: Callable[[int], str] = secrets.token_urlsafe) -> tuple[str, list[str]]:
    """Return (new .env text, names of variables that received a generated value)."""
    values: dict[str, str] = {}
    generated: list[str] = []
    for line in example.splitlines():
        m = LINE.match(line)
        if m and m.group(2) == PLACEHOLDER:
            values[m.group(1)] = token(32)
            generated.append(m.group(1))
    for name, source in SAME_AS.items():
        if name in values and source in values:
            values[name] = values[source]
    out = []
    for line in example.splitlines():
        m = LINE.match(line)
        if m and m.group(1) in values:
            line = f"{m.group(1)}={values[m.group(1)]}"
        elif m and PLACEHOLDER in m.group(2) and m.group(1) in PASSWORD_IN_URL and PASSWORD_IN_URL[m.group(1)] in values:
            line = f"{m.group(1)}={m.group(2).replace(PLACEHOLDER, values[PASSWORD_IN_URL[m.group(1)]])}"
            generated.append(m.group(1))
        out.append(line)
    return "\n".join(out) + "\n", generated


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--example", type=Path, default=ROOT / ".env.example")
    ap.add_argument("--output", type=Path, default=ROOT / ".env")
    ap.add_argument("--force", action="store_true", help="overwrite an existing .env")
    a = ap.parse_args(argv)
    if a.output.exists() and not a.force:
        print(f"{a.output} already exists; not touching it (use --force to regenerate).")
        return 0
    text, names = generate(a.example.read_text(encoding="utf-8"))
    a.output.write_text(text, encoding="utf-8")
    print(f"wrote {a.output}; generated {len(names)} secret(s): {', '.join(names)}")
    print("Values are in the file only. Never commit it (it is git-ignored).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
