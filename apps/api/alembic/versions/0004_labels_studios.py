"""labels and studios; people get URL names

Revision ID: 0004
Revises: 0003

Adds the label and studio tables, gives every person a slug so they can have a page, and lets
claims and links point at labels and studios with the new business relations.
"""

import sqlalchemy as sa

from alembic import op
from app.services.slugs import slugify, unique_slug

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

OLD_TYPES = ("artist", "album", "track", "person")
NEW_TYPES = (*OLD_TYPES, "label", "studio")
OLD_RELATIONS = ("samples", "influenced_by", "features", "covers", "references")
NEW_RELATIONS = (
    *OLD_RELATIONS,
    "released_by",
    "recorded_at",
    "produced_by",
    "managed_by",
    "signed_to",
)


def _named_table(name: str, *extra) -> None:
    op.create_table(
        name,
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=128), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("country", sa.String(length=64), nullable=True),
        sa.Column("founded", sa.Integer(), nullable=True),
        *extra,
        sa.PrimaryKeyConstraint("id", name=op.f(f"pk_{name}")),
        sa.UniqueConstraint("slug", name=op.f(f"uq_{name}_slug")),
        sa.UniqueConstraint("name", name=op.f(f"uq_{name}_name")),
    )


def _set_allowed(types: tuple[str, ...], relations: tuple[str, ...]) -> None:
    def check(batch, table: str, name: str, column: str, values: tuple[str, ...]) -> None:
        constraint = op.f(f"ck_{table}_{name}")
        allowed = ", ".join(f"'{v}'" for v in values)
        batch.drop_constraint(constraint, type_="check")
        batch.create_check_constraint(constraint, f"{column} IN ({allowed})")

    with op.batch_alter_table("claim") as batch:
        check(batch, "claim", "entitytype", "subject_type", types)
    with op.batch_alter_table("link") as batch:
        check(batch, "link", "from_type", "from_type", types)
        check(batch, "link", "to_type", "to_type", types)
        check(batch, "link", "relation", "relation", relations)


def upgrade() -> None:
    _named_table(
        "label",
        sa.Column("parent_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["parent_id"], ["label.id"], name=op.f("fk_label_parent_id_label")),
    )
    _named_table("studio")

    with op.batch_alter_table("person") as batch:
        batch.add_column(sa.Column("slug", sa.String(length=128), nullable=True))

    connection = op.get_bind()
    taken: set[str] = set()
    for person_id, name in connection.execute(sa.text("SELECT id, name FROM person ORDER BY id")):
        slug = unique_slug(slugify(name), taken)
        taken.add(slug)
        connection.execute(
            sa.text("UPDATE person SET slug = :slug WHERE id = :id"),
            {"slug": slug, "id": person_id},
        )

    with op.batch_alter_table("person") as batch:
        batch.alter_column("slug", existing_type=sa.String(length=128), nullable=False)
        batch.create_unique_constraint(op.f("uq_person_slug"), ["slug"])

    _set_allowed(NEW_TYPES, NEW_RELATIONS)


def downgrade() -> None:
    new_types = "('label', 'studio')"
    op.execute(f"DELETE FROM link WHERE from_type IN {new_types} OR to_type IN {new_types}")
    op.execute(
        "DELETE FROM link WHERE relation IN "
        "('released_by', 'recorded_at', 'produced_by', 'managed_by', 'signed_to')"
    )
    op.execute(
        f"DELETE FROM claim_source WHERE claim_id IN "
        f"(SELECT id FROM claim WHERE subject_type IN {new_types})"
    )
    op.execute(f"DELETE FROM claim WHERE subject_type IN {new_types}")
    _set_allowed(OLD_TYPES, OLD_RELATIONS)

    with op.batch_alter_table("person") as batch:
        batch.drop_constraint(op.f("uq_person_slug"), type_="unique")
        batch.drop_column("slug")
    op.drop_table("studio")
    op.drop_table("label")
