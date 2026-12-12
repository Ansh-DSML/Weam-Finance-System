"""
FILE: services/notify/notify_service/crm.py
DOES: Pushes a lead into the CRM so sales works from one place.
HOLDS: push_hubspot(): creates or updates the contact by email (upsert, so a repeat lead never fails with "already exists") and puts the form kind, size,
      source page and UTM tags in the contact's message property. Only 5xx and network errors are retried. Salesforce can be added as another function here.
"""
import httpx
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_fixed

from .schemas import LeadNotice

_transport: httpx.BaseTransport | None = None          # tests inject httpx.MockTransport here


def _retryable(exc: BaseException) -> bool:
    return not (isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code < 500)     # a 4xx will not get better by asking again


def contact_properties(n: LeadNotice) -> dict[str, str]:
    first, _, last = n.name.partition(" ")
    tags = " ".join(f"{k}={v}" for k, v in sorted(n.utm.items()))
    summary = f"Weam {n.kind} request | {n.locations} locations ({n.size_tier}) | source page: {n.source_path or '-'} | {tags or 'no UTM'}"
    if n.stack:
        summary += f" | systems: {', '.join(n.stack)}"
    if n.message:
        summary += f"\n\n{n.message}"
    return {"email": n.email, "firstname": first, "lastname": last, "company": n.company, "message": summary[:4000]}


@retry(stop=stop_after_attempt(2), wait=wait_fixed(1), retry=retry_if_exception(_retryable), reraise=True)
def push_hubspot(settings, n: LeadNotice) -> None:
    body = {"inputs": [{"idProperty": "email", "id": n.email, "properties": contact_properties(n)}]}
    with httpx.Client(transport=_transport, timeout=8) as c:
        c.post(f"{settings.hubspot_base_url.rstrip('/')}/crm/v3/objects/contacts/batch/upsert", json=body,
               headers={"Authorization": f"Bearer {settings.hubspot_token}"}).raise_for_status()
