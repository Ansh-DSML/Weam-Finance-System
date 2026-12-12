"""
FILE: services/lead/lead_service/api.py
DOES: HTTP routes of the lead service.
HOLDS: build_router(settings, session_factory, events) returning (router, notification dispatcher) with the /api/v1/leads routes: the two public forms, the HMAC-signed variant used by the WordPress
      proxy, buffered tracking events, and the internal admin routes (list, stats, funnel, event stats, notification retry).
"""
from datetime import UTC, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from weam_common.security import require_internal_key, verify_signature

from . import outbox
from .events import EventBuffer, funnel, report
from .events import counts as event_counts
from .models import Lead
from .schemas import EventIn, LeadIn, LeadOut

NEXT = {
    "book-call": "Thanks. We will email you shortly to confirm a time for the walkthrough.",
    "pilot": "Thanks. We will email you shortly with the pilot scoping steps.",
}


def build_router(settings, session_factory, events: EventBuffer) -> tuple[APIRouter, outbox.Dispatcher]:
    router = APIRouter(prefix="/api/v1/leads", tags=["leads"])
    spike = outbox.SpikeGuard(settings.spike_per_hour, settings.spike_check_seconds)

    def get_session():
        with session_factory() as s:
            yield s

    def _announce(lead_id: str) -> None:
        """Work after the visitor already has their answer: tell the team, then check for a lead spike."""
        outbox.deliver(settings, session_factory, lead_id)
        spike.check(settings, session_factory)

    dispatch = outbox.Dispatcher(_announce, settings.notify_workers, settings.notify_queue_max)

    def _create(kind: str, body: LeadIn, bg: BackgroundTasks, db: Session) -> LeadOut:
        tier = "full_system" if body.locations <= 100 else "overlay"
        if body.website:                                       # honeypot tripped: pretend success, store nothing
            return LeadOut(id="ignored", status="received", size_tier=tier, next_step=NEXT[kind])
        if settings.dedupe_minutes > 0:                        # double click, retry or impatient refresh: one request, one set of emails
            since = datetime.now(UTC) - timedelta(minutes=settings.dedupe_minutes)
            same = db.scalars(select(Lead).where(Lead.email == body.email, Lead.kind == kind, Lead.created_at >= since).order_by(Lead.created_at.desc()).limit(1)).first()
            if same is not None:
                return LeadOut(id=same.id, status="received", size_tier=same.size_tier, next_step=NEXT[kind])
        lead = Lead(kind=kind, name=body.name, email=body.email, company=body.company, locations=body.locations,
                    size_tier=tier, message=body.message, stack=body.stack, utm=body.utm, source_path=body.source_path)
        db.add(lead)
        db.commit()
        dispatch.submit(lead.id, bg)
        return LeadOut(id=lead.id, status="received", size_tier=tier, next_step=NEXT[kind])

    @router.post("/book-call", response_model=LeadOut, status_code=201)
    def book_call(body: LeadIn, bg: BackgroundTasks, db: Session = Depends(get_session)):
        return _create("book-call", body, bg, db)

    @router.post("/pilot", response_model=LeadOut, status_code=201)
    def pilot(body: LeadIn, bg: BackgroundTasks, db: Session = Depends(get_session)):
        return _create("pilot", body, bg, db)

    @router.post("/signed/{kind}", response_model=LeadOut, status_code=201)
    async def signed(kind: Literal["book-call", "pilot"], request: Request, bg: BackgroundTasks, db: Session = Depends(get_session),
                     x_weam_timestamp: str = Header(default=""), x_weam_signature: str = Header(default="")):
        """The WordPress server-side proxy: same rules as the public forms, plus a valid HMAC over the exact body bytes (a 5 minute replay window)."""
        raw = await request.body()
        if not settings.hmac_secret or not verify_signature(settings.hmac_secret, raw, x_weam_timestamp, x_weam_signature):
            raise HTTPException(status_code=401, detail="invalid signature")
        try:
            body = LeadIn.model_validate_json(raw)
        except ValidationError as exc:
            raise RequestValidationError(exc.errors()) from exc
        return await run_in_threadpool(_create, kind, body, bg, db)

    @router.post("/events", status_code=204)
    def track(body: EventIn):
        events.add({"name": body.name, "path": body.path, "props": body.props, "sid": body.sid})     # buffered: no database work in the request
        return Response(status_code=204)

    admin = Depends(require_internal_key(settings.internal_api_key))

    @router.get("/admin/funnel", dependencies=[admin])
    def admin_funnel(days: int = Query(7, ge=1, le=90)):
        return funnel(session_factory, days)

    @router.get("/admin/report", dependencies=[admin])
    def admin_report(days: int = Query(7, ge=1, le=90)):
        """Hero completion, CTA split, form completion and calculator use in one answer (see scripts/analytics_report.py)."""
        return report(session_factory, days)

    @router.get("/admin/event-counts", dependencies=[admin])
    def admin_event_counts(days: int = Query(7, ge=1, le=90)):
        return event_counts(session_factory, days)

    @router.get("/admin/event-stats", dependencies=[admin])
    def admin_event_stats():
        return events.stats()

    @router.get("/admin/stats", dependencies=[admin])
    def admin_stats(db: Session = Depends(get_session)):
        """Leads by notification state and in the last hour: the numbers to watch (and alert on)."""
        by_state = dict(db.execute(select(Lead.notify_status, func.count()).group_by(Lead.notify_status)).all())
        last_hour = db.scalar(select(func.count()).select_from(Lead).where(Lead.created_at >= datetime.now(UTC) - timedelta(hours=1)))
        return {"notify": by_state, "last_hour": last_hour or 0, "spike_threshold": settings.spike_per_hour, "dispatcher": dispatch.stats()}

    @router.post("/admin/renotify", dependencies=[admin])
    def admin_renotify():
        """Run the notification retry pass now (it also runs on a timer)."""
        return outbox.sweep(settings, session_factory)

    @router.get("/admin/list", dependencies=[admin])
    def admin_list(db: Session = Depends(get_session)):
        rows = db.scalars(select(Lead).order_by(Lead.created_at.desc()).limit(200)).all()
        return [{"id": r.id, "kind": r.kind, "company": r.company, "locations": r.locations, "size_tier": r.size_tier, "status": r.status,
                 "utm": r.utm, "source_path": r.source_path, "created_at": r.created_at.isoformat(),
                 "notify_status": r.notify_status, "notify_result": r.notify_result} for r in rows]

    return router, dispatch
