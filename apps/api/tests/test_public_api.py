from sqlalchemy.orm import Session

from app.models import Album, Claim, Link, Track
from app.models.enums import Status


def test_empty_shelf(client):
    assert client.get("/albums").json() == []


def test_shelf_lists_album(seeded):
    (album,) = seeded.get("/albums").json()
    assert album["slug"] == "placeholder-album"
    assert album["artist"] == "Placeholder Artist"


def test_unknown_album_and_track_are_404(seeded):
    assert seeded.get("/albums/nope").status_code == 404
    assert seeded.get("/albums/placeholder-album/tracks/99").status_code == 404


def test_album_detail_has_only_approved_claims(seeded):
    album = seeded.get("/albums/placeholder-album").json()
    assert [t["title"] for t in album["tracks"]] == ["Opener", "Closer"]
    # contested-date is a flagged draft, so it is absent
    by_topic = {c["topic"]: c for c in album["claims"]}
    assert set(by_topic) == {"background", "reception"}
    assert by_topic["background"]["body"].startswith("Recorded")
    assert by_topic["reception"]["author"] == "Placeholder Critic"
    assert album["credits"] == [
        {"person": "Pat Producer", "person_slug": "pat-producer", "role": "producer"}
    ]


def test_album_links_are_returned_only_when_their_claim_is_public(seeded, engine):
    assert seeded.get("/albums/placeholder-album").json()["links"] == []
    with Session(engine) as s:
        link = s.query(Link).one()
        album_id = s.query(Album).one().id
        link.from_type, link.from_id = "album", album_id
        s.commit()
    (link,) = seeded.get("/albums/placeholder-album").json()["links"]
    assert link["target_title"] == "Original Break"
    with Session(engine) as s:
        s.query(Claim).filter_by(key="placeholder-album/drum-sample").one().status = Status.draft
        s.commit()
    assert seeded.get("/albums/placeholder-album").json()["links"] == []


def test_depth_filter(seeded):
    summary = seeded.get("/albums/placeholder-album", params={"depth": "summary"}).json()
    assert [c["topic"] for c in summary["claims"]] == ["background"]
    deep = seeded.get("/albums/placeholder-album", params={"depth": "deep"}).json()
    assert [c["topic"] for c in deep["claims"]] == ["reception"]
    assert seeded.get("/albums/placeholder-album", params={"depth": "bogus"}).status_code == 422


def test_track_detail(seeded):
    track = seeded.get("/albums/placeholder-album/tracks/1").json()
    claims = {c["topic"]: c for c in track["claims"]}
    assert claims["making"]["sources"][0]["source"]["title"].startswith("Placeholder Artist")
    (link,) = track["links"]
    assert link["relation"] == "samples" and link["target_title"] == "Original Break"
    assert track["credits"] == [
        {"person": "Sam Drummer", "person_slug": "sam-drummer", "role": "drums"}
    ]


def test_draft_claims_never_appear_publicly(seeded, engine):
    with Session(engine) as s:
        for c in s.query(Claim):
            c.status = Status.draft
        s.commit()
    album = seeded.get("/albums/placeholder-album").json()
    assert album["claims"] == []
    track = seeded.get("/albums/placeholder-album/tracks/1").json()
    assert track["claims"] == [] and track["links"] == []


def test_rejected_claims_never_appear_publicly(seeded, engine):
    with Session(engine) as s:
        claim = s.query(Claim).filter_by(key="placeholder-album/drum-sample").one()
        claim.status = Status.rejected
        s.commit()
    track = seeded.get("/albums/placeholder-album/tracks/1").json()
    assert track["links"] == []


def test_entity_card_links_both_directions(seeded, engine):
    with Session(engine) as s:
        t1 = s.query(Track).filter_by(number=1).one().id
        t2 = s.query(Track).filter_by(number=2).one().id
        s.query(Link).one().to_id = t2
        s.commit()
    out = seeded.get(f"/entities/track/{t1}").json()
    assert out["name"] == "Opener"
    assert [link["relation"] for link in out["links_out"]] == ["samples"]
    incoming = seeded.get(f"/entities/track/{t2}").json()
    assert [link["from_id"] for link in incoming["links_in"]] == [t1]
    assert seeded.get("/entities/track/9999").status_code == 404
    assert seeded.get("/entities/nonsense/1").status_code == 422


def test_track_claims_are_approved_only_and_respect_depth(seeded):
    track = seeded.get("/albums/placeholder-album/tracks/1").json()
    bodies = {c["body"] for c in track["claims"]}
    # drum-sample and verse-meaning are approved; opener-intro is a draft
    assert any("1969" in b for b in bodies) and any("second verse" in b for b in bodies)
    assert not any("first song written" in b for b in bodies)
    assert {c["subject_type"] for c in track["claims"]} == {"track"}

    summary = seeded.get("/albums/placeholder-album/tracks/1", params={"depth": "summary"}).json()
    assert [c["depth"] for c in summary["claims"]] == ["summary"]


def test_track_claims_hide_rejected(seeded, engine):
    with Session(engine) as s:
        claim = s.query(Claim).filter_by(key="placeholder-album/drum-sample").one()
        claim.status = Status.rejected
        s.commit()
    track = seeded.get("/albums/placeholder-album/tracks/1").json()
    assert not any("1969" in c["body"] for c in track["claims"])
