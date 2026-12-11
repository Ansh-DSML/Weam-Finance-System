"""
FILE: services/notify/notify_service/templates.py
DOES: Text of the internal and acknowledgement emails, rendered with Jinja2.
HOLDS: Two Jinja templates as strings and render() helpers.
"""
from jinja2 import Environment, StrictUndefined

_env = Environment(undefined=StrictUndefined, autoescape=False)

INTERNAL = _env.from_string(
    "New {{ n.kind }} request\n\n{{ n.name }} <{{ n.email }}> at {{ n.company }}\n"
    "Locations: {{ n.locations }} ({{ n.size_tier }})\nStack: {{ n.stack | join(', ') or '-' }}\n"
    "Message: {{ n.message or '-' }}\nLead id: {{ n.id }}\n"
)
ACK = _env.from_string(
    "Hi {{ n.name }},\n\nThanks for {{ 'requesting a pilot' if n.kind == 'pilot' else 'booking a call' }}. "
    "We will be in touch shortly.\n\n- The Weam team\n"
)


def render_internal(n) -> str:
    return INTERNAL.render(n=n)


def render_ack(n) -> str:
    return ACK.render(n=n)
