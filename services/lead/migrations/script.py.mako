## FILE: services/lead/migrations/script.py.mako
## DOES: Template Alembic uses for new revision files (the generated file gets its own FILE/DOES/HOLDS header).
## HOLDS: Header docstring, revision identifiers and empty upgrade()/downgrade() functions.
"""
FILE: services/lead/migrations/versions/${up_revision}_*.py
DOES: Migration ${up_revision}: ${message}.
HOLDS: upgrade() and downgrade() for revision ${up_revision} (follows ${down_revision | comma,n}). Create Date: ${create_date}
"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade() -> None:
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
