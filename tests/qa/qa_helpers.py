"""
FILE: tests/qa/qa_helpers.py
DOES: Shared helpers for the cross-cutting QA tests (importable as `qa_helpers`).
HOLDS: ROOT path, repo file walker that skips caches and the virtualenv, small text helpers.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", ".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", "node_modules", ".claude"}
SKIP_SUFFIX = {".db", ".pyc", ".woff2", ".woff", ".png", ".jpg", ".jpeg", ".webp", ".ico"}


def walk_repo() -> list[Path]:
    """Every tracked-looking file in the repo (no virtualenv, caches or secrets)."""
    out: list[Path] = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if p.name in {".env"} or p.suffix in SKIP_SUFFIX or p.name.endswith(".db-journal"):
            continue
        out.append(p)
    return sorted(out)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def read(path: str | Path) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    return p.read_text(encoding="utf-8")
