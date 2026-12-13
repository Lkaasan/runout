from pathlib import Path

from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from alembic import command
from app.models import Base

API_DIR = Path(__file__).resolve().parents[1]


def alembic_config(connection) -> Config:
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "alembic"))
    cfg.attributes["connection"] = connection
    return cfg


def test_migrations_match_models():
    """After upgrading to head, the schema must equal the models (no forgotten migration)."""
    engine = create_engine("sqlite://", poolclass=StaticPool)
    with engine.begin() as conn:
        command.upgrade(alembic_config(conn), "head")
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []


def test_downgrade_to_base():
    engine = create_engine("sqlite://", poolclass=StaticPool)
    with engine.begin() as conn:
        cfg = alembic_config(conn)
        # 0003 is one-way (see below); everything before it can be undone.
        command.upgrade(cfg, "0002")
        command.downgrade(cfg, "base")


def test_topics_are_filled_in_from_phase_and_type():
    import pytest
    import sqlalchemy as sa

    cases = [
        ("before", "fact", "listen", "background", "summary"),
        ("during", "artist_intent", "study", "meaning", "deep"),
        ("between", "interpretation", "listen", "meaning", "summary"),
        ("during", "trivia", "listen", "making", "summary"),
        ("between", "fact", "study", "making", "deep"),
        ("after", "fact", "listen", "reception", "summary"),
    ]
    engine = create_engine("sqlite://", poolclass=StaticPool)
    with engine.begin() as conn:
        cfg = alembic_config(conn)
        command.upgrade(cfg, "0002")
        for i, (phase, kind, depth, _, _) in enumerate(cases):
            conn.execute(
                sa.text(
                    "INSERT INTO claim (key, subject_type, subject_id, type, body, phase, depth,"
                    " status, flagged) VALUES (:k, 'album', 1, :t, 'b', :p, :d, 'approved', 0)"
                ),
                {"k": str(i), "t": kind, "p": phase, "d": depth},
            )
        command.upgrade(cfg, "head")
        rows = conn.execute(sa.text("SELECT topic, depth, status FROM claim ORDER BY id"))
        assert [tuple(r) for r in rows] == [(t, d, "approved") for *_, t, d in cases]
        checks = {c["name"] for c in sa.inspect(conn).get_check_constraints("claim")}
        assert {"ck_claim_topic", "ck_claim_depth", "ck_claim_status"} <= checks
        with pytest.raises(NotImplementedError):
            command.downgrade(cfg, "0002")


def test_constraint_names_are_unique_per_table_on_postgres():
    """SQLite tolerates duplicate constraint names; Postgres does not."""
    import re
    from collections import Counter

    from sqlalchemy.dialects import postgresql
    from sqlalchemy.schema import CreateTable

    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=postgresql.dialect()))
        names = re.findall(r"CONSTRAINT (\w+)", ddl)
        dupes = [n for n, c in Counter(names).items() if c > 1]
        assert not dupes, f"{table.name}: {dupes}"


def test_artist_slugs_are_filled_in_for_existing_artists():
    """Upgrading a database that already has artists gives each a URL name, clashes suffixed."""
    import sqlalchemy as sa

    engine = create_engine("sqlite://", poolclass=StaticPool)
    with engine.begin() as conn:
        cfg = alembic_config(conn)
        command.upgrade(cfg, "0001")
        for name in ("Pink Floyd", "Pink-Floyd", "Sigur Rós"):
            conn.execute(sa.text("INSERT INTO artist (name) VALUES (:n)"), {"n": name})
        command.upgrade(cfg, "head")
        rows = conn.execute(sa.text("SELECT name, slug FROM artist ORDER BY id")).fetchall()
    assert [tuple(r) for r in rows] == [
        ("Pink Floyd", "pink-floyd"),
        ("Pink-Floyd", "pink-floyd-2"),
        ("Sigur Rós", "sigur-ros"),
    ]


def test_people_get_url_names_and_claims_may_be_about_labels():
    import sqlalchemy as sa

    engine = create_engine("sqlite://", poolclass=StaticPool)
    insert = sa.text(
        "INSERT INTO claim (key, subject_type, subject_id, type, body, topic, depth, status,"
        " flagged) VALUES ('k', 'label', 1, 'fact', 'b', 'background', 'summary', 'draft', 0)"
    )
    with engine.begin() as conn:
        cfg = alembic_config(conn)
        command.upgrade(cfg, "0003")
        for name in ("Jim O'Rourke", "Jim O Rourke"):
            conn.execute(sa.text("INSERT INTO person (name) VALUES (:n)"), {"n": name})
        command.upgrade(cfg, "head")
        slugs = conn.execute(sa.text("SELECT slug FROM person ORDER BY id")).scalars().all()
        assert slugs == ["jim-o-rourke", "jim-o-rourke-2"]
        conn.execute(insert)
        command.downgrade(cfg, "0003")
        assert conn.execute(sa.text("SELECT count(*) FROM claim")).scalar() == 0
