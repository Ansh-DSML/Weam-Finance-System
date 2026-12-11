"""
FILE: services/notify/notify_service/api.py
DOES: The internal notification endpoint.
HOLDS: POST /internal/lead protected by the internal key; per-channel result report.
"""
from fastapi import APIRouter, Depends
from weam_common.security import require_internal_key

from . import mailer, templates
from .schemas import LeadNotice


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/internal", tags=["internal"],
                       dependencies=[Depends(require_internal_key(settings.internal_api_key))])

    @router.post("/lead")
    def lead(n: LeadNotice):
        result = {}
        steps = [
            ("team_email", lambda: mailer.send_email(settings, settings.team_email, f"[Weam] New {n.kind}: {n.company}", templates.render_internal(n))),
            ("ack_email", lambda: mailer.send_email(settings, str(n.email), "Thanks from Weam", templates.render_ack(n))),
        ]
        if settings.slack_webhook_url:
            steps.append(("slack", lambda: mailer.post_slack(settings.slack_webhook_url, f"New {n.kind}: {n.company} ({n.locations} locations)")))
        for name, fn in steps:
            try:
                fn()
                result[name] = "sent"
            except Exception as exc:
                result[name] = f"failed: {type(exc).__name__}"
        return result

    return router
