"""
FILE: tests/qa/conftest.py
DOES: Pytest fixtures for the cross-cutting QA tests.
HOLDS: `root` and `repo_files` session fixtures built on qa_helpers.
"""
from pathlib import Path

import pytest
from qa_helpers import ROOT, walk_repo


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def repo_files() -> list[Path]:
    return walk_repo()
