"""Labels, studios and people: seed files, the importer and their public pages."""

from pathlib import Path

import pytest
import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Claim, Label, Person, Studio
from app.models.enums import Status
from app.services.importer import import_album
from app.services.seed_loader import SeedValidationError, load_album
from tests.conftest import CONTENT


def _claim(claim_id: str, body: str, **extra) -> dict:
    return {
        "id": claim_id,
        "type": "fact",
        "topic": "background",
        "body": body,
        "reviewed": True,
        "sources": [{"ref": "src"}],
        **extra,
    }


def _write(root: Path, slug: str, **album) -> None:
    folder = root / slug
    (folder / "tracks").mkdir(parents=True)
    source = {"id": "src", "kind": "press", "title": "A piece", "tier": "secondary"}
    (folder / "sources.yaml").write_text(yaml.safe_dump({"sources": [source]}))
    data = {"slug": slug, "title": slug.title(), "artist": {"name": "The Band"}, **album}
    (folder / "album.yaml").write_text(yaml.safe_dump(data))
    track = {"number": 1, "title": "Opener"}
    (folder / "tracks" / "01.yaml").write_text(yaml.safe_dump(track))


@pytest.fixture
def content(tmp_path):
    _write(
        tmp_path,
        "first",
        release_date="1999-01-01",
        label={"name": "Small Label", "claim": "rel", "country": "US", "parent": "Big Label"},
        studio={"name": "The Barn", "claim": "rec"},
        credits=[{"person": "Ann Other", "role": "producer"}],
        claims=[
            _claim("rel", "Released by Small Label."),
            _claim("rec", "Recorded at The Barn."),
            _claim("about-label", "The label began in a flat.", subject="label",
                   about="Small Label"),
            _claim("about-ann", "Ann also builds desks.", subject="person", about="Ann Other"),
        ],
    )
    return tmp_path


def _import(engine, root: Path, slug: str) -> None:
    with Session(engine) as s:
        import_album(s, load_album(root, slug))
        s.commit()


def test_album_names_its_label_and_studio(client, engine, content):
    _import(engine, content, "first")
    album = client.get("/albums/first").json()
    assert album["label"] == {"name": "Small Label", "slug": "small-label"}
    assert album["studio"] == {"name": "The Barn", "slug": "the-barn"}
    assert album["credits"][0]["person_slug"] == "ann-other"
    # Shown as label and studio, not repeated as connections.
    assert album["links"] == []


def test_label_studio_and_person_pages(client, engine, content):
    _import(engine, content, "first")

    label = client.get("/labels/small-label").json()
    assert label["name"] == "Small Label"
    assert [a["album"]["slug"] for a in label["albums"]] == ["first"]
    assert label["albums"][0]["claim"]["body"] == "Released by Small Label."
    assert [c["body"] for c in label["claims"]] == ["The label began in a flat."]
    # Unsourced details are stored but never served.
    assert "country" not in label and "parent" not in label

    studio = client.get("/studios/the-barn").json()
    assert studio["albums"][0]["claim"]["body"] == "Recorded at The Barn."

    person = client.get("/people/ann-other").json()
    assert person["albums"][0]["roles"] == ["producer"]
    assert [c["body"] for c in person["claims"]] == ["Ann also builds desks."]

    for path in ("/labels/nobody", "/studios/nobody", "/people/nobody"):
        assert client.get(path).status_code == 404


def test_nothing_about_a_label_shows_until_approved(client, engine, content):
    _import(engine, content, "first")
    with Session(engine) as s:
        for claim in s.scalars(select(Claim)):
            claim.status = Status.draft
        s.commit()

    assert client.get("/albums/first").json()["label"] is None
    assert client.get("/albums/first").json()["studio"] is None
    assert client.get("/labels/small-label").status_code == 404
    assert client.get("/studios/the-barn").status_code == 404
    assert client.get("/people/ann-other").json()["claims"] == []


def test_albums_share_a_label_and_reimport_is_stable(client, engine, content):
    _write(
        content,
        "second",
        release_date="2001-01-01",
        label={"name": "Small Label", "claim": "rel"},
        claims=[_claim("rel", "Also on Small Label.")],
    )
    for slug in ("first", "second", "first"):
        _import(engine, content, slug)

    label = client.get("/labels/small-label").json()
    assert [a["album"]["slug"] for a in label["albums"]] == ["second", "first"]
    with Session(engine) as s:
        labels = {x.name: x for x in s.scalars(select(Label))}
        assert set(labels) == {"Small Label", "Big Label"}
        # The second album said nothing about the country; the first album's value stays.
        assert labels["Small Label"].country == "US"
        assert labels["Small Label"].parent_id == labels["Big Label"].id
        assert len(s.scalars(select(Studio)).all()) == 1
        assert len(s.scalars(select(Person)).all()) == 1


def test_a_track_can_have_its_own_studio(client, engine, content):
    path = content / "first" / "tracks" / "01.yaml"
    path.write_text(
        yaml.safe_dump(
            {"number": 1, "title": "Opener", "studio": {"name": "The Attic", "claim": "rec"}}
        )
    )
    _import(engine, content, "first")
    assert client.get("/albums/first/tracks/1").json()["studio"]["slug"] == "the-attic"
    page = client.get("/studios/the-attic").json()
    assert [a["album"]["slug"] for a in page["albums"]] == ["first"]


@pytest.mark.parametrize(
    ("album", "message"),
    [
        ({"label": {"name": "L"}}, "label.claim"),
        ({"label": {"name": "L", "claim": "missing"}}, "unknown claim 'missing'"),
        ({"claims": [_claim("c", "b", subject="label")]}, "needs `about:`"),
        ({"claims": [_claim("c", "b", about="L")]}, "only goes with subject"),
        ({"claims": [_claim("c", "b", subject="person", about="Nobody")]}, "not named in"),
    ],
)
def test_seed_errors(tmp_path, album, message):
    _write(tmp_path, "bad", **album)
    with pytest.raises(SeedValidationError, match=message):
        load_album(tmp_path, "bad")


def test_every_album_in_the_repo_imports(client, engine):
    slugs = [f.name for f in CONTENT.iterdir() if f.is_dir()]
    for slug in slugs:
        _import(engine, CONTENT, slug)
    for slug in slugs:
        assert client.get(f"/albums/{slug}").status_code == 200
    assert client.get("/labels/drag-city").json()["albums"][0]["album"]["slug"] == (
        "knock-knock-smog"
    )
    for studio in ("britannia-row", "chale-abbey-studios", "greenmount-studios"):
        assert len(client.get(f"/studios/{studio}").json()["albums"]) == 1
