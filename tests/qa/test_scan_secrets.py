"""
FILE: tests/qa/test_scan_secrets.py
DOES: Tests the secrets scanner (Task 11.2): it must catch real-looking credentials, ignore placeholders, and never print what it found.
HOLDS: One fake credential per rule (built from pieces at run time so this file does not trip the scanner itself), placeholder and marker allowances, the relaxed generic rules in
      test folders, the .env leak check on a temporary repository, and a full scan of this repository that must pass.
"""
import subprocess
import sys

import pytest
from qa_helpers import ROOT, load_script

scan = load_script("scan_secrets")


def fake(*parts: str) -> str:
    return "".join(parts)


CASES = {
    "private key block": fake("-----BEGIN RSA ", "PRIVATE KEY-----"),
    "AWS access key id": fake("AKIA", "ABCDEFGHIJKLMNOP"),
    "Slack token": fake("xox", "b-123456789012-abcdefghijkl"),
    "Slack webhook URL": fake("https://hooks.slack", ".com/services/T01234567/B01234567/", "abcdefghijklmnopqrstuvwx"),
    "GitHub token": fake("gh", "p_", "a" * 36),
    "Anthropic API key": fake("sk-", "ant-", "api03-", "A" * 40),
    "OpenAI-style API key": fake("sk-", "B" * 40),
    "Stripe live key": fake("sk_", "live_", "C" * 24),
    "HubSpot private app token": fake("pat-", "na1-", "12345678-1234-1234-1234-123456789abc"),
    "Google API key": fake("AI", "za", "D" * 35),
    "JSON web token": fake("ey", "J", "a" * 12, ".", "ey", "J", "b" * 12, ".", "c" * 12),
    "password in a connection URL": fake("postgresql://app:", "Sup3rS3cretPw", "@db.internal:5432/app"),
    "secret assigned a literal value": fake("client_", "secret", " = '", "Zx9Qw8Er7Ty6Ui5", "'"),
}


@pytest.mark.parametrize("rule", sorted(CASES))
def test_each_kind_of_credential_is_found(rule):
    found = scan.scan_text(f"x = 1\n{CASES[rule]}\n", "app/config.py")
    assert [f.rule for f in found] == [rule], found
    assert found[0].line == 2


@pytest.mark.parametrize("line", [
    "NOTIFY_SMTP_PASSWORD=",
    "password = 'change-me-please-now'",
    "HMAC_SECRET = 'dev-hmac-secret-value'",
    "token = os.environ['SLACK_TOKEN_VALUE']",
    "api_key: '${API_KEY_FROM_VAULT}'",
    "url = 'postgresql://app:${POSTGRES_PASSWORD}@db:5432/app'",
    "url = 'postgresql://app:<password>@db:5432/app'",
    "secret = 'example-value-for-docs-only'",
    "short = 'abc'",
])
def test_placeholders_and_references_are_not_credentials(line):
    assert scan.scan_text(line + "\n", "docs/x.md") == []


def test_a_line_can_be_marked_as_only_an_example():
    line = fake("client_", "secret", " = '", "Zx9Qw8Er7Ty6Ui5", "'  # secret-scan: allow")
    assert scan.scan_text(line, "app/config.py") == []


def test_test_folders_may_hold_fake_passwords_but_not_real_shaped_keys():
    generic = fake("client_", "secret", " = '", "Zx9Qw8Er7Ty6Ui5", "'")
    assert scan.scan_text(generic, "services/lead/tests/test_x.py") == []
    assert scan.scan_text(generic, "tests/qa/test_x.py") == []
    assert [f.rule for f in scan.scan_text(CASES["AWS access key id"], "tests/qa/test_x.py")] == ["AWS access key id"]
    assert [f.rule for f in scan.scan_text(CASES["Anthropic API key"], "services/assistant/tests/test_x.py")] == ["Anthropic API key"]


def test_findings_never_contain_the_secret():
    for rule, text in CASES.items():
        for f in scan.scan_text(text, "app/x.py"):
            assert text not in str(f) and rule in str(f)


def test_a_value_from_the_real_env_found_in_another_file_is_reported(tmp_path):
    (tmp_path / ".env").write_text("INTERNAL_API_KEY=k9Qw8Er7Ty6Ui5Op4As\nNOTIFY_TEAM_EMAIL=someone@example.org\nHMAC_SECRET=dev-hmac\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("key = 'k9Qw8Er7Ty6Ui5Op4As'\nmail = 'someone@example.org'\n", encoding="utf-8")
    (tmp_path / "other.py").write_text("print('clean')\n", encoding="utf-8")
    found = scan.leaked_env_values(tmp_path)
    assert [(f.path, f.line) for f in found] == [("app.py", 1)]
    assert "INTERNAL_API_KEY" in found[0].rule and "k9Qw" not in str(found[0]), "the name may be shown, the value never"
    assert "someone@example.org" not in str(found), "an email address is not a secret"


def test_an_env_file_that_git_would_commit_is_a_problem(tmp_path):
    (tmp_path / ".env").write_text("A=b\n", encoding="utf-8")
    assert scan.env_file_problems(tmp_path), "no .gitignore entry"
    (tmp_path / ".gitignore").write_text(".venv/\n.env\n", encoding="utf-8")
    assert scan.env_file_problems(tmp_path) == []


def test_this_repository_has_no_secrets():
    assert scan.scan_repo() == [], "\n".join(str(f) for f in scan.scan_repo())
    assert scan.leaked_env_values() == []
    assert scan.env_file_problems() == []


def test_the_command_line_passes_and_exits_zero():
    r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/scan_secrets.py")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0 and r.stdout.startswith("PASS"), r.stdout[-400:]
