"""Label, studio and person pages. Public data only."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Album, Credit, Label, Link, Person, Studio, Track
from app.models.enums import EntityType, Relation
from app.schemas import ClaimOut, EntityAlbum, EntityPage
from app.services import serialize as ser
from app.services.browse import album_summary, newest_first

_PLACES = {
    EntityType.label: (Label, Relation.released_by),
    EntityType.studio: (Studio, Relation.recorded_at),
}


def _album_id(session: Session, from_type: EntityType, from_id: int) -> int | None:
    if from_type == EntityType.album:
        return from_id
    if from_type == EntityType.track:
        return session.get(Track, from_id).album_id
    return None


def _albums(
    session: Session, found: dict[int, tuple[list[str], ClaimOut | None]]
) -> list[EntityAlbum]:
    albums = session.scalars(
        select(Album).where(Album.id.in_(found)).options(selectinload(Album.artist))
    ).all()
    return [
        EntityAlbum(album=album_summary(a), roles=found[a.id][0], claim=found[a.id][1])
        for a in newest_first(list(albums))
    ]


def _page(session: Session, kind: EntityType, obj, albums: list[EntityAlbum]) -> EntityPage:
    claims = ser.public_claims(session, [(kind, obj.id)])
    return EntityPage(
        type=kind,
        slug=obj.slug,
        name=obj.name,
        albums=albums,
        claims=[ser.claim_out(c) for c in claims],
    )


def place_page(session: Session, kind: EntityType, slug: str) -> EntityPage | None:
    """A label or studio. None if unknown, or if nothing approved mentions it yet."""
    model, relation = _PLACES[kind]
    obj = session.scalar(select(model).where(model.slug == slug))
    if obj is None:
        return None
    links = session.scalars(
        select(Link)
        .where(Link.to_type == kind, Link.to_id == obj.id, Link.relation == relation)
        .options(selectinload(Link.claim).options(ser.CLAIM_LOAD))
        .order_by(Link.id)
    )
    found: dict[int, tuple[list[str], ClaimOut | None]] = {}
    for link in links:
        if link.claim is None or not ser.is_public(link.claim, None):
            continue
        album_id = _album_id(session, link.from_type, link.from_id)
        if album_id is not None:
            found.setdefault(album_id, ([], ser.claim_out(link.claim)))
    page = _page(session, kind, obj, _albums(session, found))
    return page if page.albums or page.claims else None


def person_page(session: Session, slug: str) -> EntityPage | None:
    person = session.scalar(select(Person).where(Person.slug == slug))
    if person is None:
        return None
    found: dict[int, tuple[list[str], ClaimOut | None]] = {}
    for credit in session.scalars(
        select(Credit).where(Credit.person_id == person.id).order_by(Credit.id)
    ):
        album_id = credit.album_id or session.get(Track, credit.track_id).album_id
        roles = found.setdefault(album_id, ([], None))[0]
        if credit.role not in roles:
            roles.append(credit.role)
    return _page(session, EntityType.person, person, _albums(session, found))
