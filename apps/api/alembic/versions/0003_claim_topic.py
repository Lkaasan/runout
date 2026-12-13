"""claim topic replaces phase; moments and annotations go

Revision ID: 0003
Revises: 0002

Claims are grouped by topic instead of by when you would read them while a record played. Existing
rows are filled in from phase and type (importing the seed files afterwards applies the
hand-checked topics). Depth is renamed: listen -> summary, study -> deep.

There is no downgrade: moments and annotations are deleted and phases cannot be rebuilt.
"""

import sqlalchemy as sa

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

TOPICS = "'background', 'making', 'meaning', 'reception', 'legacy'"


def upgrade() -> None:
    with op.batch_alter_table("claim") as batch:
        batch.add_column(sa.Column("topic", sa.String(length=24), nullable=True))
        # The old values are about to be rewritten.
        batch.drop_constraint(op.f("ck_claim_depth"), type_="check")

    op.execute(
        """
        UPDATE claim SET topic = CASE
            WHEN phase = 'before' THEN 'background'
            WHEN phase = 'after' THEN 'reception'
            WHEN type IN ('artist_intent', 'interpretation') THEN 'meaning'
            ELSE 'making'
        END
        """
    )
    op.execute("UPDATE claim SET depth = CASE depth WHEN 'study' THEN 'deep' ELSE 'summary' END")

    op.drop_table("moment")
    op.drop_table("annotation")

    with op.batch_alter_table("claim") as batch:
        batch.drop_constraint(op.f("ck_claim_phase"), type_="check")
        batch.drop_column("phase")
        batch.alter_column("topic", existing_type=sa.String(length=24), nullable=False)
        batch.create_check_constraint(op.f("ck_claim_topic"), f"topic IN ({TOPICS})")
        batch.create_check_constraint(op.f("ck_claim_depth"), "depth IN ('summary', 'deep')")


def downgrade() -> None:
    raise NotImplementedError("0003 cannot be undone: phases, moments and annotations are gone.")
