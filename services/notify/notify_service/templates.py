"""
FILE: services/notify/notify_service/templates.py
DOES: Text of the internal, acknowledgement and alert emails, rendered with Jinja2.
HOLDS: Jinja templates as strings and render() helpers; the internal email lists the size tier, source page and campaign tags, the acknowledgement
      email offers the booking link when one is configured.
"""
from jinja2 import Environment, StrictUndefined

_env = Environment(undefined=StrictUndefined, autoescape=False)

INTERNAL = _env.from_string(
    "New {{ n.kind }} request ({{ n.size_tier }})\n\n{{ n.name }} <{{ n.email }}> at {{ n.company }}\n"
    "Locations: {{ n.locations }}\nStack: {{ n.stack | join(', ') or '-' }}\n"
    "Came from: {{ n.source_path or '-' }}\nCampaign: {% for k, v in n.utm | dictsort %}{{ k }}={{ v }} {% else %}-{% endfor %}\n"
    "Message: {{ n.message or '-' }}\nLead id: {{ n.id }}\n\nReply to this email to answer them directly.\n"
)
ACK = _env.from_string(
    "Hi {{ n.name }},\n\nThanks for {{ 'requesting a pilot' if n.kind == 'pilot' else 'booking a call' }}. "
    "We will be in touch shortly.\n"
    "{% if booking_url %}\nIf you would rather pick a time yourself: {{ booking_url }}\n{% endif %}"
    "\nYou can reply to this email at any time.\n\n- The Weam team\n"
)


def render_internal(n) -> str:
    return INTERNAL.render(n=n)


def render_ack(n, booking_url: str = "") -> str:
    return ACK.render(n=n, booking_url=booking_url)
