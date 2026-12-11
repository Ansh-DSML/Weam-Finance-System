"""
FILE: services/assistant/assistant_service/llm.py
DOES: Optional live-model call. Imported lazily so the service runs without the SDK key.
HOLDS: answer_live(question, settings) using the Anthropic SDK with a strict system prompt and
      the demo dataset as context.
"""
import json

from .demo_data import ROYALTY_PCT, UNITS

SYSTEM = (
    "You are Ask Weam, a finance assistant on a public marketing demo. Answer ONLY from the JSON dataset provided. "
    "Never invent numbers. If the data cannot answer, say so. Cite unit names. Keep answers under 90 words."
)


def answer_live(question: str, settings) -> str:
    import anthropic  # lazy: not needed in demo mode

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    msg = client.messages.create(
        model=settings.model,
        max_tokens=settings.max_tokens,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Dataset (royalty {ROYALTY_PCT}%): {json.dumps(UNITS)}\n\nQuestion: {question}"}],
    )
    return "".join(str(getattr(b, "text", "")) for b in msg.content if getattr(b, "type", "") == "text").strip()
