"""
FILE: services/assistant/assistant_service/api.py
DOES: The ask endpoint: refuse what is unsafe or off topic, answer from rules when one fits, otherwise (live mode only) ask the model and check what it says.
HOLDS: build_router(settings, live=None): guardrails -> intents -> (cache, gate, model call, grounding check) -> answer. Anything that goes wrong in live mode (no key, cap reached,
      busy, breaker open, timeout, provider error, an answer the data cannot back up) ends in the same short "I can't answer that from the demo data". Counters per outcome are kept in
      router.stats and logged without the question text.
"""
import logging
from collections import Counter
from collections.abc import Callable

from fastapi import APIRouter

from . import grounding, guardrails, intents
from .live import LiveGate
from .llm import answer_live
from .schemas import AskIn, AskOut, Citation

log = logging.getLogger("assistant")


def build_router(settings, live: Callable[[str, object], str] | None = None) -> APIRouter:
    """`live` is the model call; tests pass a fake. Default: the Anthropic SDK when a key is set, otherwise no live mode."""
    router = APIRouter(prefix="/api/v1/assistant", tags=["assistant"])
    gate = LiveGate(settings)
    model_call = live or (answer_live if settings.anthropic_api_key else None)
    stats: Counter[str] = Counter()
    router.stats = stats  # type: ignore[attr-defined]
    router.gate = gate  # type: ignore[attr-defined]

    def guarded(intent: str, text: str) -> AskOut:
        stats[f"guarded:{intent}"] += 1
        return AskOut(answer=text, citations=[], mode="guarded", intent=intent)

    def ask_model(q: str) -> AskOut | None:
        key = guardrails.normalise(q)
        hit = gate.cached(key)
        if hit is not None:
            stats["live_cache_hit"] += 1
            return hit
        why = gate.enter()
        if why:
            stats[f"live_skipped:{why}"] += 1
            log.warning("assistant live call skipped: %s", why)
            return None
        provider_ok = False
        try:
            text = model_call(q, settings)  # type: ignore[misc]
            provider_ok = True
        except Exception as exc:  # timeout, network, quota, SDK error: all the same to the visitor
            stats["live_error"] += 1
            log.warning("assistant live call failed: %s", type(exc).__name__)
            return None
        finally:
            gate.leave(provider_ok)
        problem = grounding.validate(text)
        if problem:
            stats[f"live_rejected:{problem}"] += 1
            log.warning("assistant live answer rejected: %s", problem)
            return None
        cites = [Citation(label=r.unit, ref=f"{r.unit}, {r.region}: reported ${r.reported:,.0f}, system ${r.system:,.0f}, deposits ${r.deposits:,.0f}") for r in grounding.units_in(text)]
        out = AskOut(answer=text, citations=cites or [Citation(label="Demo dataset", ref="Six fictional units")], mode="live", intent="live")
        gate.store(key, out)
        stats["live_ok"] += 1
        return out

    @router.post("/ask", response_model=AskOut)
    def ask(body: AskIn):
        q = guardrails.clean(body.question)
        kind = guardrails.classify(q) if len(q) >= 3 else "off_topic"
        if kind != "in_scope":
            return guarded(kind, guardrails.refusal(kind))
        found = intents.answer(q)
        if found:
            stats["demo"] += 1
            return AskOut(answer=found.text, citations=intents.cite(found), mode="demo", intent=found.intent)
        if model_call:
            out = ask_model(q)
            if out:
                return out
        return guarded("no_data", guardrails.NO_DATA)

    return router
