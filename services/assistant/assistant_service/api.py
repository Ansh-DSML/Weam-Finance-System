"""
FILE: services/assistant/assistant_service/api.py
DOES: The ask endpoint and the demo answer rules.
HOLDS: Intent rules (below deposits, exceptions, biggest shortfall, region) with citations,
      live-mode switch, guardrails.
"""
from fastapi import APIRouter

from . import guardrails
from .demo_data import ROYALTY_PCT, UNITS, variance_pct
from .llm import answer_live
from .schemas import AskIn, AskOut, Citation


def _demo(q: str) -> tuple[str, list[Citation]]:
    ql = q.lower()
    rows = sorted(UNITS, key=variance_pct, reverse=True)
    if "region" in ql:
        regions: dict[str, float] = {}
        for u in UNITS:
            ev = max(u["system"], u["deposits"])
            regions[u["region"]] = regions.get(u["region"], 0.0) + (ev - u["reported"]) * ROYALTY_PCT / 100
        top = max(regions, key=lambda k: regions[k])
        return (f"{top} has the largest royalty gap in the demo data: ${regions[top]:,.0f} at {ROYALTY_PCT:g}%.",
                [Citation(label=f"{top} units", ref="demo_data.UNITS")])
    if "shortfall" in ql or "biggest" in ql or "most" in ql:
        u = rows[0]
        ev = max(u["system"], u["deposits"])
        return (f"{u['unit']} has the biggest gap: reported ${u['reported']:,} against ${ev:,} in the job system and deposits, "
                f"about ${(ev - u['reported']) * ROYALTY_PCT / 100:,.0f} of royalty.", [Citation(label=u["unit"], ref="demo_data.UNITS")])
    below = [u for u in rows if variance_pct(u) > 1.0]
    names = ", ".join(f"{u['unit']} ({variance_pct(u):.1f}%)" for u in below)
    return (f"{len(below)} of {len(UNITS)} demo units reported more than 1% below their evidence: {names}.",
            [Citation(label=u["unit"], ref="demo_data.UNITS") for u in below])


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/assistant", tags=["assistant"])

    @router.post("/ask", response_model=AskOut)
    def ask(body: AskIn):
        q = guardrails.clean(body.question)
        refusal = guardrails.check(q)
        if refusal:
            return AskOut(answer=refusal, citations=[], mode="guarded")
        if settings.anthropic_api_key:
            try:
                return AskOut(answer=answer_live(q, settings), citations=[Citation(label="Demo dataset", ref="demo_data.UNITS")], mode="live")
            except Exception:
                pass  # fall back to demo answers rather than failing the widget
        text, cites = _demo(q)
        return AskOut(answer=text, citations=cites, mode="demo")

    return router
