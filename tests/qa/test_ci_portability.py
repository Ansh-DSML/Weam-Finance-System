"""
FILE: tests/qa/test_ci_portability.py
DOES: Keeps "green on the developer's Windows laptop" from drifting away from "green on the Linux CI runner".
HOLDS: find_php() looks at PATH first, then the portable copy, then gives up politely; page_data() skips (never crashes) when PHP is absent; no test file
      names the laptop-only PHP path itself; the CI python job provides PHP and a PostgreSQL service so those tests run instead of silently skipping, and keeps
      its own log outside the checkout (a stray file in the repo fails the file-guide test).
      Born from the first GitHub Actions run, where six tests crashed because they hard-coded ~/weam-tools/php/php.exe.
"""
import re
from pathlib import Path

import pytest
import qa_helpers
import yaml
from qa_helpers import ROOT, find_php, page_data, read

LAPTOP_ONLY = "weam-tools/php/" + "php.exe"      # split so this file does not match its own scan


def test_find_php_prefers_the_one_on_path(monkeypatch, tmp_path):
    monkeypatch.setattr(qa_helpers.shutil, "which", lambda name: "/usr/bin/php" if name == "php" else None)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    assert find_php() == "/usr/bin/php"


def test_find_php_falls_back_to_the_portable_copy_then_to_none(monkeypatch, tmp_path):
    monkeypatch.setattr(qa_helpers.shutil, "which", lambda name: None)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    assert find_php() is None, "a clean Linux runner has neither: the answer must be None, not a path that does not exist"
    portable = tmp_path / LAPTOP_ONLY
    portable.parent.mkdir(parents=True)
    portable.write_text("x", encoding="utf-8")
    assert find_php() == str(portable)


def test_page_data_skips_when_php_is_missing_instead_of_crashing(monkeypatch):
    monkeypatch.setattr(qa_helpers, "find_php", lambda: None)
    with pytest.raises(pytest.skip.Exception):
        page_data()


def test_no_test_file_names_the_laptop_only_php_path():
    offenders = []
    for folder in ("tests", "services"):
        for p in (ROOT / folder).rglob("*.py"):
            if p.name in {"qa_helpers.py", "test_ci_portability.py"} or ".venv" in p.parts:
                continue
            if LAPTOP_ONLY in p.read_text(encoding="utf-8"):
                offenders.append(p.relative_to(ROOT).as_posix())
    assert not offenders, f"use qa_helpers.find_php() instead of the Windows-only path: {offenders}"


def test_the_ci_python_job_provides_php_and_postgres_so_those_tests_run():
    job = yaml.safe_load(read(".github/workflows/ci.yml"))["jobs"]["python"]
    uses = [str(s.get("uses", "")) for s in job["steps"]]
    assert any(u.startswith("shivammathur/setup-php") for u in uses), "the python job needs PHP: page_data() and the HMAC test read it"
    assert "postgres" in job.get("services", {}), "the migration tests need a PostgreSQL service in the python job"
    assert str(job.get("env", {}).get("POSTGRES_TEST_URL", "")).startswith("postgresql+psycopg://"), \
        "without POSTGRES_TEST_URL the tests try the laptop-only embedded server on the runner"


def test_the_ci_python_job_keeps_its_log_outside_the_checkout():
    """The second CI run failed because `tee pytest.log` put a file in the repo and test_every_file_is_documented_in_file_guide rightly objected."""
    steps = yaml.safe_load(read(".github/workflows/ci.yml"))["jobs"]["python"]["steps"]
    targets = [m for s in steps for m in re.findall(r"\btee\s+(?:-a\s+)?(\S+)", str(s.get("run", "")))]
    assert targets, "the python job is expected to keep a log for the failure annotations"
    for target in targets:
        assert "RUNNER_TEMP" in target, f"CI writes {target} inside the checkout; use $RUNNER_TEMP"
