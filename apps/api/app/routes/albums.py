from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.deps import SessionDep
from app.models import Album, Credit, Link, Track
from app.models.enums import Depth, EntityType, Relation
from app.schemas import (
    AlbumDetail,
    AlbumSummary,
    CreditOut,
    TrackDetail,
    TrackSummary,
)
from app.services import browse
from app.services import serialize as ser

router = APIRouter()


def _album(session: Session, slug: str) -> Album:
    album = session.scalar(
        select(Album).where(Album.slug == slug).options(selectinload(Album.tracks))
    )
    if album is None:
        raise HTTPException(404, f"No album '{slug}'")
    return album


def _credits(session: Session, **where) -> list[CreditOut]:
    rows = session.scalars(
        select(Credit).filter_by(**where).options(selectinload(Credit.person)).order_by(Credit.id)
    )
    return [
        CreditOut(person=c.person.name, person_slug=c.person.slug, role=c.role) for c in rows
    ]


def _links(session: Session, from_type: EntityType, from_id: int, depth: Depth | None):
    rows = session.scalars(
        select(Link)
        .where(
            Link.from_type == from_type,
            Link.from_id == from_id,
            Link.relation.not_in(ser.BUSINESS),
        )
        .options(ser.selectinload(Link.claim).options(ser.CLAIM_LOAD))
        .order_by(Link.id)
    )
    return [out for link in rows if (out := ser.link_out(link, depth))]


@router.get("/albums")
def list_albums(session: SessionDep) -> list[AlbumSummary]:
    """Curated album shelf."""
    albums = session.scalars(select(Album).options(selectinload(Album.artist)).order_by(Album.id))
    return [browse.album_summary(a) for a in albums]


@router.get("/albums/{slug}")
def get_album(slug: str, session: SessionDep, depth: Depth | None = None) -> AlbumDetail:
    """Album, tracklist, credits, links and claims about the album and artist (approved only)."""
    album = _album(session, slug)
    subjects = [(EntityType.artist, album.artist_id), (EntityType.album, album.id)]

    return AlbumDetail(
        slug=album.slug,
        title=album.title,
        artist=album.artist.name,
        artist_slug=album.artist.slug,
        release_date=album.release_date,
        artwork_url=album.artwork_url,
        apple_music_id=album.apple_music_id,
        tracks=[TrackSummary.model_validate(t, from_attributes=True) for t in album.tracks],
        credits=_credits(session, album_id=album.id),
        claims=[ser.claim_out(c) for c in ser.public_claims(session, subjects, depth=depth)],
        links=_links(session, EntityType.album, album.id, depth),
        label=ser.business_ref(session, Relation.released_by, EntityType.album, album.id),
        studio=ser.business_ref(session, Relation.recorded_at, EntityType.album, album.id),
    )


@router.get("/albums/{slug}/tracks/{number}")
def get_track(
    slug: str, number: int, session: SessionDep, depth: Depth | None = None, disc: int = 1
) -> TrackDetail:
    """Track with its claims, credits and links."""
    album = _album(session, slug)
    track = session.scalar(
        select(Track).where(Track.album_id == album.id, Track.number == number, Track.disc == disc)
    )
    if track is None:
        raise HTTPException(404, f"No track {number} on '{slug}'")

    return TrackDetail(
        **TrackSummary.model_validate(track, from_attributes=True).model_dump(),
        isrc=track.isrc,
        album_slug=album.slug,
        claims=[
            ser.claim_out(c)
            for c in ser.public_claims(session, [(EntityType.track, track.id)], depth=depth)
        ],
        credits=_credits(session, track_id=track.id),
        links=_links(session, EntityType.track, track.id, depth),
        label=ser.business_ref(session, Relation.released_by, EntityType.track, track.id),
        studio=ser.business_ref(session, Relation.recorded_at, EntityType.track, track.id),
    )
