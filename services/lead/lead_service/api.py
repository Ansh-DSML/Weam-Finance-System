"""
FILE: services/lead/lead_service/api.py
DOES: HTTP routes of the lead service.
HOLDS: build_router(settings, session_factory) returning the /api/v1/leads routes.
"""
from fastapi import APIRouter, BackgroundTasks, Depends, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from weam_common.security import require_internal_key

from . import notify_client
from .models import Event, Lead
from .schemas import EventIn, LeadIn, LeadOut

NEXT = {
    "book-call": "Thanks. We will email you shortly to confirm a time for the walkthrough.",
    "pilot": "Thanks. We will email you shortly with the pilot scoping steps.",
}


def build_router(settings, session_factory) -> APIRouter:
    router = APIRouter(prefix="/api/v1/leads", tags=["leads"])

    def get_session():
        with session_factory() as s:
            yield s

    def _create(kind: str, body: LeadIn, bg: BackgroundTasks, db: Session) -> LeadOut:
        tier = "full_system" if body.locations <= 100 else "overlay"
        if body.website:                                       # honeypot tripped: pretend success, store nothing
            return LeadOut(id="ignored", status="received", size_tier=tier, next_step=NEXT[kind])
        lead = Lead(kind=kind, name=body.name, email=str(body.email), company=body.company, locations=body.locations,
                    size_tier=tier, message=body.message, stack=body.stack, utm=body.utm, source_path=body.source_path)
        db.add(lead)
        db.commit()
        bg.add_task(notify_client.send_lead, settings.notify_url, settings.internal_api_key,
                    {"id": lead.id, "kind": kind, "name": lead.name, "email": lead.email, "company": lead.company,
                     "locations": lead.locations, "size_tier": tier, "message": lead.message, "stack": lead.stack})
        return LeadOut(id=lead.id, status="received", size_tier=tier, next_step=NEXT[kind])

    @router.post("/book-call", response_model=LeadOut, status_code=201)
    def book_call(body: LeadIn, bg: BackgroundTasks, db: Session = Depends(get_session)):
        return _create("book-call", body, bg, db)

    @router.post("/pilot", response_model=LeadOut, status_code=201)
    def pilot(body: LeadIn, bg: BackgroundTasks, db: Session = Depends(get_session)):
        return _create("pilot", body, bg, db)

    @router.post("/events", status_code=204)
    def events(body: EventIn, db: Session = Depends(get_session)):
        db.add(Event(name=body.name, path=body.path, props=body.props))
        db.commit()
        return Response(status_code=204)

    @router.get("/admin/list", dependencies=[Depends(require_internal_key(settings.internal_api_key))])
    def admin_list(db: Session = Depends(get_session)):
        rows = db.scalars(select(Lead).order_by(Lead.created_at.desc()).limit(200)).all()
        return [{"id": r.id, "kind": r.kind, "company": r.company, "locations": r.locations,
                 "size_tier": r.size_tier, "status": r.status} for r in rows]

    return router
