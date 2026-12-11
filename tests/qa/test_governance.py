"""
FILE: tests/qa/test_governance.py
DOES: Verifies the repository governance files exist and say the right things (Task 0.2).
HOLDS: CODEOWNERS coverage, CI workflow content, branch-naming doc, secret files never tracked by git.
"""
import shutil
import subprocess

import pytest
import yaml
from qa_helpers import ROOT, read

HAS_GIT = shutil.which("git") is not None and (ROOT / ".git").exists()


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)


def test_codeowners_covers_theme_services_and_infra():
    text = read(".github/CODEOWNERS")
    for area in ("/wordpress/", "/services/", "/infra/", "/.github/"):
        assert any(line.startswith(area) for line in text.splitlines()), f"CODEOWNERS has no rule for {area}"


def test_ci_workflow_runs_all_quality_gates():
    wf = yaml.safe_load(read(".github/workflows/ci.yml"))
    assert {"python", "php", "javascript"} <= set(wf["jobs"])
    py_steps = " ".join(str(s.get("run", "")) for s in wf["jobs"]["python"]["steps"])
    for gate in ("ruff check services scripts tests", "mypy services", "pytest"):
        assert gate in py_steps, f"CI python job lacks '{gate}'"
    php_steps = " ".join(str(s.get("run", "")) for s in wf["jobs"]["php"]["steps"])
    assert "php -l" in php_steps
    assert wf["permissions"]["contents"] == "read", "CI should run with least privilege"


def test_branch_naming_is_documented():
    doc = read("docs/CONTRIBUTING.md")
    for prefix in ("feat/", "fix/", "content/"):
        assert f"`{prefix}`" in doc


def test_pull_request_template_has_claims_and_cta_gates():
    t = read(".github/pull_request_template.md")
    assert "CLAIMS_REGISTER" in t and "CTA" in t


def test_gitignore_blocks_secrets_and_environments():
    ignore = read(".gitignore").splitlines()
    for pat in (".env", ".venv/", "node_modules/", "*.db"):
        assert pat in ignore, f".gitignore must contain {pat}"


@pytest.mark.skipif(not HAS_GIT, reason="not a git repository yet")
def test_env_file_is_git_ignored_and_example_is_not():
    assert _git("check-ignore", ".env").returncode == 0
    assert _git("check-ignore", ".env.example").returncode == 1


@pytest.mark.skipif(not HAS_GIT, reason="not a git repository yet")
def test_no_secret_or_environment_files_are_tracked():
    tracked = _git("ls-files").stdout.splitlines()
    bad = [f for f in tracked if f == ".env" or f.startswith(".venv/") or f.endswith(".db")]
    assert not bad, f"tracked files that must never be committed: {bad}"
