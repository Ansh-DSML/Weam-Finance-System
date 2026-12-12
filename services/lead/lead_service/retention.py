"""
FILE: services/lead/lead_service/retention.py
DOES: Deletes personal data when it is no longer needed: old leads, old tracking events, or everything for one email on request.
HOLDS: purge() (leads older than LEAD_RETENTION_MONTHS, events older than LEAD_EVENTS_RETENTION_DAYS, in small batches), erase_email(), and a command line:
      python -m lead_service.retention [--dry-run] [--erase-email someone@example.com]. Run purge daily from a scheduler.
"""
import argparse
import json
import sys
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import sessionmaker

from .models import Event, Lead

BATCH = 5000


def _delete_in_batches(factory, model, condition, batch: int = BATCH) -> int:
    total = 0
    while True:
        with factory() as s:
            n = s.execute(delete(model).where(model.id.in_(select(model.id).where(condition).limit(batch)))).rowcount
            s.commit()
        total += n
        if n < batch:
            return total


def purge(factory, lead_months: int, event_days: int, now: datetime | None = None, dry_run: bool = False) -> dict[str, int]:
    now = now or datetime.now(UTC)
    lead_cut = now - timedelta(days=round(lead_months * 30.4375))
    event_cut = now - timedelta(days=event_days)
    if dry_run:
        with factory() as s:
            return {"leads": s.scalar(select(func.count()).select_from(Lead).where(Lead.created_at < lead_cut)) or 0,
                    "events": s.scalar(select(func.count()).select_from(Event).where(Event.created_at < event_cut)) or 0}
    return {"leads": _delete_in_batches(factory, Lead, Lead.created_at < lead_cut), "events": _delete_in_batches(factory, Event, Event.created_at < event_cut)}


def erase_email(factory, email: str) -> int:
    """Right to erasure: remove every lead stored for this address (case-insensitive)."""
    return _delete_in_batches(factory, Lead, func.lower(Lead.email) == email.strip().lower())


def main(argv: list[str] | None = None) -> int:
    from sqlalchemy import create_engine

    from .config import get_settings
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true", help="count what would be deleted, delete nothing")
    ap.add_argument("--erase-email", help="delete all leads for this address instead of the age-based purge")
    a = ap.parse_args(argv)
    s = get_settings()
    factory = sessionmaker(create_engine(s.database_url), expire_on_commit=False)
    if a.erase_email:
        out = {"erased_leads": erase_email(factory, a.erase_email)}
    else:
        out = purge(factory, s.retention_months, s.events_retention_days, dry_run=a.dry_run)
    print(json.dumps({"dry_run": a.dry_run, **out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
