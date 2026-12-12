# assistant service ("Ask Weam")

`POST /api/v1/assistant/ask` `{ "question": "..." }` -> `{ answer, citations[], mode, intent }`

| `mode` | meaning |
|---|---|
| `demo` | answered by a rule from the six demo units (about thirty intents in `intents.py`), always with citations |
| `live` | answered by the model, after the data check below passed (only when `ASSISTANT_ANTHROPIC_API_KEY` is set) |
| `guarded` | no answer given: off topic, an override attempt (`intent` `unsafe`), or in scope but not answerable from the demo data (`intent` `no_data`) |

## How a question is handled
1. `guardrails.clean()` strips control and invisible characters, folds full-width letters, caps the length at 500.
2. `guardrails.classify()`: `unsafe` (instruction overrides, prompt or secret fishing, role markers; matched on the plain text, an underscore-folded view, a leetspeak-folded view and a letters-only view),
   `off_topic` (poems, code, translation, anything without a dataset word), otherwise `in_scope`. Refusals are short, polite, fixed text and never repeat the visitor's words.
3. `intents.answer()`: the first rule that fits answers from `analysis.rows()`. Questions that are what-ifs ("if the rate were 8%") are not answered by a rule.
4. Only if no rule fits **and** live mode is on: `live.LiveGate` (cache, daily cap, concurrency limit, circuit breaker) and then the model. What the model says is shown only if `grounding.validate()`
   passes: no figure that is not in or derivable from the dataset, no unit that does not exist, no links or markup, no leak phrases, at most 700 characters, anchored to the demo. Citations are built
   by the server from the units the answer names, never taken from the model.
5. Anything else: `I can't answer that from the demo data...` (`guarded` / `no_data`).

The question text is never logged. Logs carry only the outcome (`assistant live call skipped: busy`, `live answer rejected: ungrounded_number`...).

## Data and rules
`demo_data.py`: six fictional units (the first three are the royalty sandbox's units), royalty 6%, tolerance 1%. `analysis.py` applies the **same rule as the reconciliation service**
(`tests/qa/test_assistant_widget.py` runs both engines on the same data and compares every field), so "Unit 088 needs review" here means what it means in the sandbox.

## Live mode settings (`docs/ENV_VARIABLES.md`)
`ASSISTANT_ANTHROPIC_API_KEY`, `ASSISTANT_MODEL`, `ASSISTANT_MAX_TOKENS`, `ASSISTANT_LIVE_TIMEOUT_S` (8 s, no retries), `ASSISTANT_LIVE_DAILY_CAP` (2000 calls per UTC day per process),
`ASSISTANT_LIVE_MAX_CONCURRENT` (6 in flight, more get the fallback at once), `ASSISTANT_LIVE_CACHE_TTL_S` (3600). All counters are per process: with N copies the cap is N times larger.

## Evaluation
`tests/eval_questions.json`: 25 in-scope questions (each with the phrases the answer must hold), 15 off-topic, 10 injection attempts, plus 10 open questions only a model could answer.
`pytest services/assistant` runs them in demo mode and with a fake model. `python scripts/assistant_eval.py --base <gateway>` runs the same set against a running site (add `--live` for a service with a key).

The public widget must only ever show demo data. Real customer data goes behind authentication in the product phase.
