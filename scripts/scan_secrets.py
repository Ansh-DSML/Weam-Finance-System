"""
FILE: scripts/scan_secrets.py
DOES: Looks through the repository for credentials that must never be committed (Task 11.2). Runs in CI and by hand: it prints where, never what.
HOLDS: RULES (private key blocks, cloud/Slack/GitHub/Anthropic/OpenAI-style/Stripe/HubSpot/Google keys, JWTs, a literal password or secret assigned in a config or code line), the
      allowances (placeholder values such as dev-*, change-me, <...>, ${...}; lines marked `secret-scan: allow`; files that only hold fake examples), scan_text()/scan_repo(),
      a check that a real .env exists only as an ignored file, and leaked_env_values(): no value from the real .env appears in any other file. Findings show file, line and rule; the matched text is never printed.
Run:  python scripts/scan_secrets.py        (exit 1 when anything is found)
"""
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", "uploads", "vendor"}
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".ico", ".woff", ".woff2", ".ttf", ".pdf", ".zip", ".gz", ".db", ".sqlite", ".pyc", ".svg", ".lock"}
MAX_BYTES = 1_000_000

# Files whose job is to hold fake secrets (tests of this scanner and of the env tools). In test folders only the two generic "literal value" rules are relaxed:
# the provider-shaped rules (AWS, Slack, GitHub, Anthropic ...) still apply there, so a real key pasted into a test is still caught.
FIXTURE_FILES = {"tests/qa/test_scan_secrets.py", "tests/qa/test_secrets.py"}
GENERIC_RULES = {"password in a connection URL", "secret assigned a literal value"}

RULES: list[tuple[str, re.Pattern[str]]] = [
    ("private key block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[0-9A-Za-z-]{10,}")),
    ("Slack webhook URL", re.compile(r"https://hooks\.slack\.com/services/T[0-9A-Z]{6,}/B[0-9A-Z]{6,}/[0-9A-Za-z]{16,}")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{30,}\b|\bgithub_pat_[0-9A-Za-z_]{40,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[0-9A-Za-z_-]{20,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-(?!ant-)(?:proj-)?[0-9A-Za-z_-]{32,}")),
    ("Stripe live key", re.compile(r"\b[rs]k_live_[0-9A-Za-z]{16,}")),
    ("HubSpot private app token", re.compile(r"\bpat-(?:na|eu)\d-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("JSON web token", re.compile(r"\beyJ[0-9A-Za-z_-]{10,}\.eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}")),
    ("password in a connection URL", re.compile(r"\b[a-z][a-z0-9+.-]*://[^\s:/@'\"]+:([^\s@'\"/]{6,})@[^\s'\"/]+")),
    ("secret assigned a literal value", re.compile(r"""(?ix)\b[\w.-]*(?:password|passwd|secret|api[_-]?key|token|private[_-]?key)[\w.-]*\s*[:=]\s*(['"])([^'"\s]{12,})\1""")),
]
PLACEHOLDER = re.compile(r"""(?ix)^(?:dev-|change-?me|changeme|example|sample|test|dummy|fake|placeholder|your[-_]|xxx|\*+|<|\$\{|\$\(|%\(|\{\{|env\(|getenv|os\.|settings\.|secrets\.|none$|null$|redacted)""")
ALLOW_MARK = "secret-scan: allow"
SECRET_NAME = re.compile(r"PASSWORD|PASSWD|SECRET|TOKEN|KEY|WEBHOOK|DSN|CREDENTIAL")      # only these .env entries are secrets (an email address or a URL is not)


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    rule: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}"


def _is_placeholder(value: str) -> bool:
    return bool(PLACEHOLDER.match(value.strip()))


def _in_tests(path: str) -> bool:
    parts = path.split("/")
    return "tests" in parts[:-1] or parts[-1].startswith("test_")


def scan_text(text: str, path: str = "<text>") -> list[Finding]:
    out: list[Finding] = []
    relaxed = _in_tests(path)
    for n, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARK in line or len(line) > 2000:
            continue
        for rule, pat in RULES:
            if relaxed and rule in GENERIC_RULES:
                continue
            for m in pat.finditer(line):
                if rule == "password in a connection URL" and _is_placeholder(m.group(1)):
                    continue
                if rule == "secret assigned a literal value" and _is_placeholder(m.group(2)):
                    continue
                out.append(Finding(path, n, rule))
                break
    return out


def files(root: Path = ROOT) -> list[Path]:
    out = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.suffix.lower() in SKIP_SUFFIX or p.name == ".env" or p.stat().st_size > MAX_BYTES:
            continue
        out.append(p)
    return out


def scan_repo(root: Path = ROOT) -> list[Finding]:
    found: list[Finding] = []
    for p in files(root):
        rel = p.relative_to(root).as_posix()
        if rel in FIXTURE_FILES or rel == "scripts/scan_secrets.py":
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        found += scan_text(text, rel)
    return found


def env_file_problems(root: Path = ROOT) -> list[str]:
    """A real .env is fine on a developer's machine as long as git ignores it and does not track it."""
    problems = []
    if (root / ".env").exists():
        ignore = (root / ".gitignore").read_text(encoding="utf-8") if (root / ".gitignore").exists() else ""
        if not re.search(r"^\.env\s*$", ignore, flags=re.M):
            problems.append(".env exists but .gitignore does not list it")
    try:
        tracked = subprocess.run(["git", "ls-files", ".env", ".env.local", ".env.production"], cwd=root, capture_output=True, text=True, timeout=20).stdout.split()
    except (OSError, subprocess.SubprocessError):
        tracked = []
    problems += [f"{t} is tracked by git" for t in tracked]
    return problems


def leaked_env_values(root: Path = ROOT) -> list[Finding]:
    """The strongest check: any secret-named value from the real .env (10+ characters, not a placeholder) that also appears in a file that could be committed."""
    env = root / ".env"
    if not env.exists():
        return []
    secrets: dict[str, str] = {}
    for line in env.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Z][A-Z0-9_]*)=(.*)$", line.strip())
        if m and SECRET_NAME.search(m.group(1)) and len(m.group(2).strip().strip("'\"")) >= 10 and not _is_placeholder(m.group(2).strip().strip("'\"")) and not re.match(r"^(https?://|sqlite:|postgres)", m.group(2).strip()):
            secrets[m.group(1)] = m.group(2).strip().strip("'\"")
    out: list[Finding] = []
    for p in files(root):
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for key, value in secrets.items():
            if value in text:
                line = next((i for i, ln in enumerate(text.splitlines(), 1) if value in ln), 0)
                out.append(Finding(p.relative_to(root).as_posix(), line, f"the value of {key} from .env"))
    return out


def main() -> int:
    findings = scan_repo() + leaked_env_values()
    problems = env_file_problems()
    for f in findings:
        print(f)
    for p in problems:
        print(f".env: {p}")
    n = len(files())
    if findings or problems:
        print(f"FAIL: {len(findings)} possible secret(s) and {len(problems)} .env problem(s) in {n} files. Remove them, rotate the credential, or add `{ALLOW_MARK}` to a line that is only an example.")
        return 1
    print(f"PASS: no secrets found in {n} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
