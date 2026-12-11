# assistant service

`POST /api/v1/assistant/ask` `{ "question": "..." }` -> `{ answer, citations[], mode }`

* **demo mode** (no key): answers come from `demo_data.py` using simple intent rules, always with citations to unit rows. Safe for the public site.
* **live mode** (`ASSISTANT_ANTHROPIC_API_KEY` set): the question plus the demo dataset go to the model named in `ASSISTANT_MODEL`.
* **Guardrails** (`guardrails.py`): 3-500 characters, control characters stripped, off-topic or instruction-override attempts get a polite refusal,
  the system prompt forbids inventing numbers outside the supplied data.

The public widget must only ever show demo data. Real customer data goes behind authentication in the product phase.
