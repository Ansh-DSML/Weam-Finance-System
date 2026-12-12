"""
FILE: services/assistant/assistant_service/intents.py
DOES: Answers questions about the demo dataset with plain rules: no model, no guessing, every answer computed from the six demo units and cited.
HOLDS: answer(question) -> Answer | None (None = no rule fits). About thirty intents, tried most specific first: explanations, help, "is this real data", counts, regions, totals,
      biggest / smallest shortfall, ranking, needs-review, matched, sales questions, rates, and one unit by number. Every sentence is built from analysis.rows() so a
      changed dataset changes the answers, and every number printed is in grounding.allowed_numbers() (a test checks it for each rule).
"""
import re
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal

from . import analysis
from .analysis import Row, money, pct
from .demo_data import ROYALTY_PCT, TOLERANCE_PCT
from .guardrails import normalise
from .schemas import Citation

REGIONS = ("south", "east", "west", "north")
STATUS_WORDS = {"matched": "matched", "variance": "has a variance", "needs_review": "needs review (the job system and the bank disagree)"}


@dataclass(frozen=True)
class Answer:
    text: str
    rows: list[Row]
    intent: str
    note: str = ""              # citation text for answers that cite the rules rather than rows


def cite(a: Answer) -> list[Citation]:
    if a.rows:
        return [Citation(label=r.unit, ref=f"{r.unit}, {r.region}: reported {money(r.reported)}, system {money(r.system)}, deposits {money(r.deposits)}") for r in a.rows]
    return [Citation(label="Demo dataset", ref=a.note or f"Six fictional units, royalty {ROYALTY_PCT:g}%, tolerance {TOLERANCE_PCT:g}%")]


def _names(rs: list[Row], with_pct: bool = False) -> str:
    parts = [f"{r.unit} ({pct(r.variance_pct)})" if with_pct else r.unit for r in rs]
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


# ---- one function per intent: (normalised question, matched unit numbers, regions) -> Answer ------------------------------------------------------------------------------

def _below(rs, **_):
    low = sorted((r for r in rs if r.status == "variance" and r.variance > 0), key=lambda r: r.variance_pct, reverse=True)
    review = [r for r in rs if r.status == "needs_review"]
    if not low and not review:
        return Answer(f"No demo unit reported more than {TOLERANCE_PCT:g}% below its evidence.", rs, "below_evidence")
    text = f"{len(low)} of {len(rs)} demo units reported more than {TOLERANCE_PCT:g}% below what the job system and the bank show: {_names(low, True)}." if low else "No demo unit has a clear variance."
    if review:
        text += f" {_names(review)} needs review because the system and the bank disagree."
    return Answer(text, low + review, "below_evidence")


def _biggest(rs, **_):
    r = max(rs, key=lambda x: x.shortfall)
    return Answer(f"{r.unit} has the biggest royalty shortfall: reported {money(r.reported)} against {money(r.evidence)} in the job system and deposits, "
                  f"so {money(r.shortfall, True)} of royalty at {ROYALTY_PCT:g}%.", [r], "biggest_shortfall")


def _smallest(rs, **_):
    cand = [r for r in rs if r.shortfall > 0]
    low = min(r.shortfall for r in cand)
    ties = [r for r in cand if r.shortfall == low]
    if len(ties) > 1:
        return Answer(f"{_names(ties)} tie for the smallest shortfall above zero: {money(low, True)} each.", ties, "smallest_shortfall")
    r = ties[0]
    return Answer(f"{r.unit} has the smallest shortfall above zero: {money(r.shortfall, True)} ({pct(r.variance_pct)} below its evidence).", [r], "smallest_shortfall")


def _total(rs, **_):
    t = analysis.totals(rs)
    n = sum(1 for r in rs if r.shortfall > 0)
    return Answer(f"The demo units together owe {money(t['shortfall'], True)} of royalty at {ROYALTY_PCT:g}%, across {n} of {len(rs)} units.", [r for r in rs if r.shortfall > 0], "total_shortfall")


def _rank(rs, **_):
    order = sorted(rs, key=lambda r: r.variance_pct, reverse=True)
    return Answer("Units from the largest to the smallest variance: " + ", ".join(f"{r.unit} ({pct(r.variance_pct)})" for r in order) + ".", order, "rank_variance")


def _review(rs, **_):
    r = [x for x in rs if x.status == "needs_review"]
    if not r:
        return Answer("No demo unit needs review: the job system and the bank agree everywhere.", rs, "needs_review")
    return Answer(f"{_names(r)} needs review: the job system says {money(r[0].system)} but the bank deposits are {money(r[0].deposits)}, so Weam uses the deposits as evidence and asks a person to look."
                  if len(r) == 1 else f"{_names(r)} need review because the job system and the bank disagree.", r, "needs_review")


def _matched(rs, **_):
    m = [r for r in rs if r.status == "matched"]
    return Answer(f"{_plural(len(m), 'demo unit')} matched within the {TOLERANCE_PCT:g}% tolerance: {_names(m)}.", m, "matched_units")


def _over(rs, **_):
    o = [r for r in rs if r.variance < 0 and abs(r.variance_pct) > TOLERANCE_PCT]
    return Answer("No demo unit reported more than its evidence." if not o else f"{_names(o, True)} reported more than the evidence.", o or rs, "over_reported")


def _flagged(rs, **_):
    f = [r for r in rs if r.status != "matched"]
    return Answer(f"{len(f)} of {len(rs)} demo units are flagged: {_names(f)}.", f, "flagged_count")


def _count(rs, **_):
    return Answer(f"The demo data has {len(rs)} units in {len(analysis.by_region(rs))} regions.", rs, "count_units")


def _list(rs, **_):
    return Answer("The demo units are " + _names(rs) + ".", rs, "list_units")


def _regions_list(rs, **_):
    g = analysis.by_region(rs)
    return Answer("The demo units are in " + ", ".join(f"{k} ({_plural(len(v), 'unit')})" for k, v in g.items()) + ".", rs, "list_regions")


def _region_gap(rs, **_):
    g = analysis.by_region(rs)
    top = max(g, key=lambda k: sum((r.shortfall for r in g[k]), Decimal(0)))
    s = sum((r.shortfall for r in g[top]), Decimal(0))
    return Answer(f"{top} has the largest royalty gap in the demo data: {money(s, True)} across {_plural(len(g[top]), 'unit')} ({_names(g[top])}).", g[top], "region_gap")


def _region_total(rs, regions, **_):
    out, cites = [], []
    for name in regions:
        g = [r for r in rs if r.region.lower() == name]
        if not g:
            out.append(f"The demo data has no {name.title()} region.")
            continue
        out.append(f"{name.title()}: {money(sum((r.shortfall for r in g), Decimal(0)), True)} of royalty shortfall across {_plural(len(g), 'unit')} ({_names(g)}).")
        cites += g
    return Answer(" ".join(out), cites, "region_total", note="Six fictional units grouped by region")


def _region_units(rs, regions, **_):
    out, cites = [], []
    for name in regions:
        g = [r for r in rs if r.region.lower() == name]
        out.append(f"{name.title()} has {_names(g)}." if g else f"The demo data has no {name.title()} region.")
        cites += g
    return Answer(" ".join(out), cites, "region_units", note="Six fictional units grouped by region")


def _highest(rs, **_):
    r = max(rs, key=lambda x: x.reported)
    return Answer(f"{r.unit} reported the highest sales: {money(r.reported)}.", [r], "highest_sales")


def _lowest(rs, **_):
    r = min(rs, key=lambda x: x.reported)
    return Answer(f"{r.unit} reported the lowest sales: {money(r.reported)}.", [r], "lowest_sales")


def _average(rs, **_):
    t = analysis.totals(rs)
    return Answer(f"Demo units reported {money(t['reported'] / len(rs))} on average, {money(t['reported'])} in total across {len(rs)} units.", rs, "average_sales")


def _total_sales(rs, **_):
    t = analysis.totals(rs)
    return Answer(f"Demo units reported {money(t['reported'])} in total; the evidence (job system and deposits) adds up to {money(t['evidence'])}.", rs, "total_sales")


def _rate(rs, **_):
    return Answer(f"The demo uses a {ROYALTY_PCT:g}% royalty on gross sales.", [], "royalty_rate", note=f"Demo rule: royalty {ROYALTY_PCT:g}% of sales")


def _tolerance(rs, **_):
    return Answer(f"The demo accepts a difference of up to {TOLERANCE_PCT:g}% between sources before it flags a unit.", [], "tolerance", note=f"Demo rule: tolerance {TOLERANCE_PCT:g}%")


def _explain(rs, **_):
    return Answer(f"Weam takes the job-system and bank figures as evidence (if they agree within {TOLERANCE_PCT:g}%), subtracts what the franchisee reported to get the variance, "
                  f"and multiplies by the {ROYALTY_PCT:g}% royalty rate for the shortfall.", [], "explain_variance", note="How the demo works out a variance")


def _explain_review(rs, **_):
    return Answer(f"Needs review means the job system and the bank deposits differ by more than {TOLERANCE_PCT:g}%. Weam uses the deposits as the evidence and asks a person to look.",
                  [], "explain_review", note="How the demo treats disagreeing sources")


def _help(rs, **_):
    return Answer("I answer questions about six demo units: which reported below their deposits, who has the biggest shortfall, which region has the largest gap, or ask about a unit such as Unit 042.",
                  [], "help", note="What the demo covers")


def _real(rs, **_):
    return Answer("This is demo data, not your numbers. In a pilot, the same questions run on your own system, bank and franchisee reports.", [], "real_data", note="Demo data. Not your numbers.")


def _unit(rs, units, **_):
    found = [r for n in units for r in rs if r.number == n]
    missing = [n for n in units if not any(r.number == n for r in rs)]
    out = []
    for r in found:
        out.append(f"{r.unit} ({r.region}) {STATUS_WORDS[r.status]}: reported {money(r.reported)}, system {money(r.system)}, deposits {money(r.deposits)}; "
                   f"variance {money(r.variance, True)} ({pct(r.variance_pct)}), royalty shortfall {money(r.shortfall, True)}.")
    for n in missing:
        out.append(f"The demo data has no Unit {n:03d}. It has {_names(rs)}.")
    return Answer(" ".join(out), found or rs, "unit_detail")


Rule = tuple[str, re.Pattern[str], Callable[..., Answer]]


def _p(s: str) -> re.Pattern[str]:
    return re.compile(s)


_SUPER = r"(biggest|largest|highest|greatest|most|worst|top|maximum|bigger|larger)"
_SMALL = r"(smallest|lowest|least|minimum|tiniest)"
_GAPW = r"(shortfall|gap|variance|royalt|leak|under ?report|missing|short|owed|owes|loses|misses)"

# order matters: the first rule whose pattern fits wins
RULES: list[Rule] = [
    ("explain_review", _p(r"(what|meaning).{0,25}needs? review|needs? review (mean|is)"), _explain_review),
    ("real_data", _p(r"(is|are) (this|that|these|it).{0,15}(real|live|actual|my|our|true)|(real|actual|live|customer) (data|numbers|figures)|whose (data|numbers)|(my|our) (own )?(data|numbers|figures|units|franchise)"), _real),
    ("explain_variance", _p(r"\b(how|what).{0,30}(variance|shortfall|royalty).{0,20}(calculat|work|comput|determin|mean|is defined)|how (is|are|do|does|did).{0,30}(calculat|work out|compute|determin|match)|how does (this|it|weam) work|what is (a |the )?(variance|evidence)"), _explain),
    ("help", _p(r"what can you|who are you|what is this|what can i ask|what do you (do|know)|^help$|\bhelp me\b|what (questions|kinds)"), _help),
    ("region_gap", _p(rf"\bregion\b.{{0,40}}{_SUPER}|{_SUPER}.{{0,30}}\bregion\b|\bregion\b.{{0,30}}{_GAPW}|{_GAPW}.{{0,20}}\bby region\b"), _region_gap),
    ("region_total", _p(rf"\b({'|'.join(REGIONS)})\b.{{0,40}}{_GAPW}|{_GAPW}.{{0,40}}\b({'|'.join(REGIONS)})\b"), _region_total),
    ("region_units", _p(rf"(units?|locations|stores|franchisees).{{0,30}}\b({'|'.join(REGIONS)})\b|\b({'|'.join(REGIONS)})\b.{{0,20}}(units?|locations|stores|franchisees)|^({'|'.join(REGIONS)})( region)?$"), _region_units),
    ("regions_list", _p(r"(which|what|how many|list).{0,15}regions"), _regions_list),
    ("flagged_count", _p(r"how many.{0,30}(flagged|variance|issues?|exceptions?|problems?|short|under|need)"), _flagged),
    ("count_units", _p(r"how many.{0,20}(demo )?(units|locations|franchisees|stores|rows)"), _count),
    ("total_shortfall", _p(rf"(total|overall|combined|altogether|all together|sum|aggregate|together).{{0,40}}{_GAPW}|{_GAPW}.{{0,30}}(total|overall|altogether|in all|combined)|how much.{{0,30}}(recover|collect|miss|lose|short|owed|leak)"), _total),
    ("smallest_shortfall", _p(rf"{_SMALL}.{{0,30}}{_GAPW}|{_GAPW}.{{0,20}}{_SMALL}"), _smallest),
    ("biggest_shortfall", _p(rf"{_SUPER}.{{0,30}}{_GAPW}|{_GAPW}.{{0,25}}{_SUPER}|which unit.{{0,25}}(owes|misses|loses|owed).{{0,10}}(most|more)"), _biggest),
    ("rank_variance", _p(r"\b(rank|ranking|order|sort)\b|\bby (variance|shortfall|gap)\b|(worst|best) to (best|worst)"), _rank),
    ("needs_review", _p(r"needs? review|disagree|mismatch|conflict|(do|does) not match|don t match|system.{0,25}(bank|deposits?).{0,25}(differ|disagree)|(differ|disagree).{0,25}(bank|deposits?)"), _review),
    ("over_reported", _p(r"over ?report|report(ed)? more than|reported above|above (their |the )?(deposits?|evidence|system)|exceed"), _over),
    ("matched_units", _p(r"(which|what|list|show|name).{0,25}units?.{0,30}(matched|match|\b(fine|clean|okay|ok|good)\b|compliant|in line|correct|accurate|no issues?|no variance|within)|\bmatched units\b"), _matched),
    ("below_evidence", _p(r"(below|under|less than|lower than|short of|short|beneath).{0,30}(deposits?|evidence|system|job|bank|cash|sales)|under ?report|reported (less|lower|too little)|(which|what).{0,25}units?.{0,30}(variance|flagged|exceptions?|issues?|problems?|\boff\b|wrong|short|worry|concern|trouble|\brisk(y|s)?\b|suspect|suspicious|\bbad\b)|\bexceptions?\b|\bvariances?\b"), _below),
    ("highest_sales", _p(rf"{_SUPER}.{{0,25}}(sales|revenue|reported|earn|sell|sold|sells)|(sold|sells|earned|reported) the most"), _highest),
    ("lowest_sales", _p(rf"{_SMALL}.{{0,25}}(sales|revenue|reported|earn|sell|sold)|(sold|sells|earned|reported) the least"), _lowest),
    ("average_sales", _p(r"\b(average|mean|typical)\b"), _average),
    ("total_sales", _p(r"total.{0,25}(sales|revenue|reported|deposits?|evidence)|(sales|revenue|deposits?).{0,25}(in total|altogether|overall|combined)"), _total_sales),
    ("royalty_rate", _p(r"royalty (rate|percent|percentage|%)|(what|which).{0,15}(rate|percent)|how much royalty (do|is|are)|\brate\b"), _rate),
    ("tolerance", _p(r"toleranc|threshold|margin of error|(how much|how big).{0,25}(difference|gap).{0,25}(allowed|acceptable|ok|okay)"), _tolerance),
    ("list_units", _p(r"(list|show|name|what are|which are).{0,15}(all )?(the )?(demo )?(units|locations)|\bunits\b.{0,15}(in the (data|demo)|do you have)"), _list),
]
UNIT_RE = re.compile(r"\bunit\s*#?\s*0*(\d{1,3})\b")


def answer(question: str) -> Answer | None:
    """The rule-based answer, or None when no rule fits (the caller refuses or, in live mode, asks the model)."""
    n = normalise(question)
    rs = analysis.rows()
    units = [int(u) for u in UNIT_RE.findall(n)]
    regions = [r for r in REGIONS if re.search(rf"\b{r}\b", n)]
    # a what-if is not a question about the data as it is: the rules must not answer it as if it were ("if the royalty rate were 8%" is not "what rate do you use")
    if re.search(r"\b(what if|if the|if we|if it|if a|if an|if our|if they|suppose|assuming|assume|hypothetical|imagine|were to)\b", n) and not units:
        return None
    # a named unit is the subject unless the question is a list question ("which units ...")
    if units and not re.search(r"\b(which|what|list|show|rank|how many)\b.{0,12}\bunits\b", n):
        return _unit(rs, units=units)
    for _name, pattern, fn in RULES:
        if pattern.search(n):
            return fn(rs, units=units, regions=regions)
    return None
