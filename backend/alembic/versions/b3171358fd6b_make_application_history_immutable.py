"""make application history immutable

Revision ID: b3171358fd6b
Revises: e7b8b0b08fe8
Create Date: 2026-12-09 00:41:58.990405

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b3171358fd6b'
down_revision: Union[str, Sequence[str], None] = 'e7b8b0b08fe8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE OR REPLACE FUNCTION prevent_application_history_modification()
        RETURNS TRIGGER AS $$
        BEGIN
            RAISE EXCEPTION
                'Application history records are immutable and cannot be modified or deleted.';
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER trg_application_history_immutable
        BEFORE UPDATE OR DELETE
        ON application_history
        FOR EACH ROW
        EXECUTE FUNCTION prevent_application_history_modification();
    """)


def downgrade() -> None:
    op.execute("""
        DROP TRIGGER IF EXISTS trg_application_history_immutable
        ON application_history;
    """)

    op.execute("""
        DROP FUNCTION IF EXISTS prevent_application_history_modification();
    """)
