"""
FILE: services/notify/notify_service/api.py
DOES: The internal notification endpoints.
HOLDS: POST /internal/lead (team email routed by size tier, acknowledgement to the visitor, Slack, CRM; run in parallel, one failing never blocks another;
      `channels` limits a retry to what is missing) and POST /internal/alert (team email and Slack). Both need the internal key.
"""
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Depends
from weam_common.security import require_internal_key

from . import crm, mailer, templates
from .schemas import AlertNotice, LeadNotice

SKIPPED = "skipped"


def team_recipient(settings, size_tier: str) -> str:
    """Over 100 locations goes to the enterprise owner, 100 or fewer to the SMB owner; either falls back to the shared team address."""
    routed = settings.team_email_enterprise if size_tier == "overlay" else settings.team_email_smb
    return routed or settings.team_email


def _run(steps: dict[str, Callable[[], None] | None]) -> dict[str, str]:
    """Run every configured step at the same time (an unreachable CRM must not delay the acknowledgement); unconfigured ones are 'skipped'."""
    result = {name: SKIPPED for name, fn in steps.items() if fn is None}
    todo = {name: fn for name, fn in steps.items() if fn is not None}
    if todo:
        with ThreadPoolExecutor(max_workers=len(todo)) as pool:
            futures = {name: pool.submit(fn) for name, fn in todo.items()}
        for name, fut in futures.items():
            exc = fut.exception()
            result[name] = "sent" if exc is None else f"failed: {type(exc).__name__}"
    return result


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/internal", tags=["internal"], dependencies=[Depends(require_internal_key(settings.internal_api_key))])

    @router.post("/lead")
    def lead(n: LeadNotice):
        tag = f"{n.kind}, {'over 100' if n.size_tier == 'overlay' else '100 or fewer'}"
        steps: dict[str, Callable[[], None] | None] = {
            "team_email": lambda: mailer.send_email(settings, team_recipient(settings, n.size_tier), f"[Weam] New {tag}: {n.company}",
                                                    templates.render_internal(n), reply_to=str(n.email)),
            "ack_email": lambda: mailer.send_email(settings, str(n.email), "Thanks from Weam", templates.render_ack(n, settings.booking_url)),
            "slack": (lambda: mailer.post_slack(settings.slack_webhook_url, (
                f"New {tag}: {mailer.slack_escape(n.company)} ({n.locations} locations), {mailer.slack_escape(n.name)} "
                f"<mailto:{n.email}|{mailer.slack_escape(str(n.email))}> from {mailer.slack_escape(n.source_path or '-')}"))) if settings.slack_webhook_url else None,
            "crm": (lambda: crm.push_hubspot(settings, n)) if settings.hubspot_token else None,
        }
        if n.channels is not None:
            steps = {k: v for k, v in steps.items() if k in n.channels}
        return _run(steps)

    @router.post("/alert")
    def alert(a: AlertNotice):
        return _run({
            "team_email": lambda: mailer.send_email(settings, settings.team_email, a.subject, a.text),
            "slack": (lambda: mailer.post_slack(settings.slack_webhook_url, mailer.slack_escape(f"{a.subject}: {a.text}"))) if settings.slack_webhook_url else None,
        })

    return router
