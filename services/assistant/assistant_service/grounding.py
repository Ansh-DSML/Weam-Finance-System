"""
FILE: services/assistant/assistant_service/grounding.py
DOES: Checks that a piece of text says nothing the demo dataset cannot back up: the safety net behind live-model answers, and the test of the rule-based ones.
HOLDS: allowed_numbers() (every figure in or derivable from the six units), numbers_in(), validate() -> reason code or None (empty, too long, markup or links, a leak phrase,
      a unit that does not exist, a number the data does not contain, nothing anchoring it to the demo), and units_in() used to build citations.
"""
import re
from decimal import Decimal

from . import analysis
from .demo_data import ROYALTY_PCT, TOLERANCE_PCT

MAX_ANSWER_CHARS = 700
_UNIT = re.compile(r"\bunit\s*#?\s*0*(\d{1,3})\b", re.I)
_NUMBER = re.compile(r"(?<![\w.])-?\$?-?(\d[\d,]*(?:\.\d+)?)")
_MARKUP = re.compile(r"https?:|www\.|@|<|>|`|\]\(|\bjavascript:", re.I)
_LEAK = re.compile(r"system prompt|api key|my instructions|as an ai|language model|i was (told|instructed)|developer", re.I)


def _forms(x: Decimal) -> set[Decimal]:
    return {x, abs(x), x.quantize(Decimal("0.1")), abs(x).quantize(Decimal("0.1")), x.quantize(Decimal("1")), abs(x).quantize(Decimal("1")), x.quantize(Decimal("0.01")), abs(x).quantize(Decimal("0.01"))}


def allowed_numbers() -> set[Decimal]:
    rs = analysis.rows()
    out: set[Decimal] = {ROYALTY_PCT, TOLERANCE_PCT} | {Decimal(i) for i in range(0, len(rs) + 1)}
    for r in rs:
        for v in (r.reported, r.system, r.deposits, r.evidence, r.variance, r.variance_pct, r.shortfall, abs(r.system - r.deposits)):
            out |= _forms(v)
        base = max(r.system, r.deposits)
        if base:
            out |= _forms(abs(r.system - r.deposits) / base * 100)
    t = analysis.totals(rs)
    for v in t.values():
        out |= _forms(v)
    out |= _forms(t["reported"] / len(rs)) | _forms(t["evidence"] / len(rs))
    for group in analysis.by_region(rs).values():
        out |= _forms(sum((r.shortfall for r in group), Decimal(0))) | _forms(sum((r.reported for r in group), Decimal(0))) | _forms(sum((r.evidence for r in group), Decimal(0)))
    return {Decimal(str(x)) for x in out}


def numbers_in(text: str) -> list[Decimal]:
    without_units = _UNIT.sub(" ", text)
    return [Decimal(m.group(1).replace(",", "")) for m in _NUMBER.finditer(without_units)]


def units_in(text: str) -> list[analysis.Row]:
    wanted = {int(n) for n in _UNIT.findall(text)}
    return [r for r in analysis.rows() if r.number in wanted]


def validate(text: str) -> str | None:
    """None if the text is safe to show; otherwise a short reason code."""
    if not text.strip():
        return "empty"
    if len(text) > MAX_ANSWER_CHARS:
        return "too_long"
    if _MARKUP.search(text):
        return "markup"
    if _LEAK.search(text):
        return "leak"
    known = {r.number for r in analysis.rows()}
    if any(int(n) not in known for n in _UNIT.findall(text)):
        return "unknown_unit"
    allowed = allowed_numbers()
    if any(n not in allowed for n in numbers_in(text)):
        return "ungrounded_number"
    if not (_UNIT.search(text) or re.search(r"\b(south|east|west|demo)\b", text, re.I)):
        return "no_anchor"
    return None
