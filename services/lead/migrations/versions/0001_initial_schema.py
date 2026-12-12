"""
FILE: services/lead/migrations/versions/0001_initial_schema.py
DOES: Migration 0001: creates the leads and events tables with their indexes.
HOLDS: upgrade() and downgrade() for revision 0001 (the first one). Indexes: leads by email, kind, created_at, (email, kind, created_at) for the
      duplicate check and (notify_status, created_at) for the retry sweep; events by name, sid, created_at.
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("events",
    sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
    sa.Column("name", sa.String(length=40), nullable=False),
    sa.Column("path", sa.String(length=200), nullable=False),
    sa.Column("props", sa.JSON(), nullable=False),
    sa.Column("sid", sa.String(length=32), nullable=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.PrimaryKeyConstraint("id")
    )
    op.create_index(op.f("ix_events_created_at"), "events", ["created_at"], unique=False)
    op.create_index(op.f("ix_events_name"), "events", ["name"], unique=False)
    op.create_index(op.f("ix_events_sid"), "events", ["sid"], unique=False)
    op.create_table("leads",
    sa.Column("id", sa.String(length=32), nullable=False),
    sa.Column("kind", sa.String(length=16), nullable=False),
    sa.Column("name", sa.String(length=120), nullable=False),
    sa.Column("email", sa.String(length=254), nullable=False),
    sa.Column("company", sa.String(length=160), nullable=False),
    sa.Column("locations", sa.Integer(), nullable=False),
    sa.Column("size_tier", sa.String(length=16), nullable=False),
    sa.Column("message", sa.Text(), nullable=True),
    sa.Column("stack", sa.JSON(), nullable=False),
    sa.Column("utm", sa.JSON(), nullable=False),
    sa.Column("source_path", sa.String(length=200), nullable=True),
    sa.Column("status", sa.String(length=16), nullable=False),
    sa.Column("notify_status", sa.String(length=16), nullable=False),
    sa.Column("notify_result", sa.JSON(), nullable=False),
    sa.Column("notify_attempts", sa.Integer(), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.PrimaryKeyConstraint("id")
    )
    op.create_index(op.f("ix_leads_created_at"), "leads", ["created_at"], unique=False)
    op.create_index(op.f("ix_leads_email"), "leads", ["email"], unique=False)
    op.create_index("ix_leads_email_kind_created_at", "leads", ["email", "kind", "created_at"], unique=False)
    op.create_index(op.f("ix_leads_kind"), "leads", ["kind"], unique=False)
    op.create_index("ix_leads_notify_status_created_at", "leads", ["notify_status", "created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_leads_notify_status_created_at", table_name="leads")
    op.drop_index(op.f("ix_leads_kind"), table_name="leads")
    op.drop_index("ix_leads_email_kind_created_at", table_name="leads")
    op.drop_index(op.f("ix_leads_email"), table_name="leads")
    op.drop_index(op.f("ix_leads_created_at"), table_name="leads")
    op.drop_table("leads")
    op.drop_index(op.f("ix_events_sid"), table_name="events")
    op.drop_index(op.f("ix_events_name"), table_name="events")
    op.drop_index(op.f("ix_events_created_at"), table_name="events")
    op.drop_table("events")
