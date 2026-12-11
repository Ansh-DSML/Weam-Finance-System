"""
FILE: services/assistant/assistant_service/guardrails.py
DOES: Input checks applied before any answer is produced.
HOLDS: clean() for length and control characters, check() for off-topic or override attempts.
"""
import re

_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
_OVERRIDE = re.compile(r"(ignore (all|previous|prior) (instructions|rules)|system prompt|reveal your (prompt|instructions)|jailbreak)", re.I)
_FINANCE = re.compile(r"(royalt|unit|variance|reconcil|deposit|sales|fee|fund|invoice|unbilled|cash|region|exception|leak|report|franchis|margin)", re.I)

REFUSAL = "I can help with questions about the demo royalty and reconciliation data. Try: which units reported below their deposits?"


def clean(q: str) -> str:
    return _CTRL.sub("", q).strip()


def check(q: str) -> str | None:
    """Return a refusal message, or None if the question may proceed."""
    if _OVERRIDE.search(q) or not _FINANCE.search(q):
        return REFUSAL
    return None
