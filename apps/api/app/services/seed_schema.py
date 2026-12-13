"""Pydantic models for the seed files in content/albums/<slug>/."""

import re
from datetime import date
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.models.enums import ClaimType, Depth, EntityType, Relation, SourceKind, Stance, Tier, Topic

_TIME = re.compile(r"^(?:(\d+):)?([0-5]?\d):([0-5]\d)(?:\.(\d{1,3}))?$")


def parse_time_ms(value: object) -> int:
    """'2:14' -> 134000, '1:02:03' -> 3723000, '0:05.5' -> 5500."""
    if not isinstance(value, str):
        raise ValueError(f'timestamps must be quoted strings like "2:14", got {value!r}')
    m = _TIME.match(value.strip())
    if not m:
        raise ValueError(f'invalid timestamp {value!r}, expected "M:SS" or "H:MM:SS"')
    hours, minutes, seconds, frac = m.groups()
    ms = ((int(hours or 0) * 60 + int(minutes)) * 60 + int(seconds)) * 1000
    return ms + (int((frac or "0").ljust(3, "0")) if frac else 0)


Timestamp = Annotated[int, BeforeValidator(parse_time_ms)]


def _as_str(value: object) -> object:
    # Unquoted values like 12:40 or 123 are ints in YAML; locators are free text.
    return str(value) if isinstance(value, int | float) and not isinstance(value, bool) else value


Text = Annotated[str, BeforeValidator(_as_str)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SourceSeed(Strict):
    id: str
    kind: SourceKind
    title: str
    url: str | None = None
    publisher: str | None = None
    author: str | None = None
    published_at: date | None = None
    tier: Tier


class SourcesFile(Strict):
    sources: list[SourceSeed]


class ClaimSourceSeed(Strict):
    ref: str
    stance: Stance = Stance.supports
    excerpt: str | None = None
    locator: Text | None = None


NAMED_SUBJECTS = (EntityType.label, EntityType.studio, EntityType.person)


class StudioSeed(Strict):
    name: str
    # The claim that says so. Nothing is shown until it is approved.
    claim: str
    country: str | None = None
    founded: int | None = None


class LabelSeed(StudioSeed):
    parent: str | None = None


class ClaimSeed(Strict):
    id: str
    type: ClaimType
    # Required. Defaulted only so that leaving it out gets a message that says what to write.
    topic: Topic = Field(default=None, validate_default=True)
    depth: Depth = Depth.summary
    # Album file only: attach the claim to the artist, or to a label, studio or person named in
    # `about`, instead of to the album.
    subject: EntityType | None = None
    about: str | None = None
    body: str
    body_long: str | None = None
    author: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    sources: list[ClaimSourceSeed] = []
    reviewed: bool = False

    @field_validator("topic", mode="before")
    @classmethod
    def _topic_given(cls, value: object) -> object:
        if value is None:
            raise ValueError("a claim needs a topic: " + ", ".join(Topic))
        return value

    @model_validator(mode="after")
    def _about_names_the_subject(self):
        named = self.subject in NAMED_SUBJECTS
        if named and not self.about:
            raise ValueError(f"a claim about a {self.subject} needs `about:` with its name")
        if self.about and not named:
            raise ValueError("`about:` only goes with subject label, studio or person")
        return self


class LinkTarget(Strict):
    type: EntityType
    apple_music_id: str | None = None
    title: str | None = None

    @model_validator(mode="after")
    def _identifiable(self):
        if not (self.apple_music_id or self.title):
            raise ValueError("a link target needs an apple_music_id or a title")
        return self


class LinkSeed(Strict):
    relation: Relation
    to: LinkTarget
    claim: str | None = None


class CreditSeed(Strict):
    person: str
    role: str
    musicbrainz_id: str | None = None


class ArtistSeed(Strict):
    name: str
    apple_music_id: str | None = None
    musicbrainz_id: str | None = None


class AlbumSeed(Strict):
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    title: str
    artist: ArtistSeed
    release_date: date | None = None
    apple_music_id: str | None = None
    musicbrainz_release_id: str | None = None
    artwork_url: str | None = None
    label: LabelSeed | None = None
    studio: StudioSeed | None = None
    credits: list[CreditSeed] = []
    claims: list[ClaimSeed] = []
    links: list[LinkSeed] = []


class TrackSeed(Strict):
    number: int = Field(ge=1)
    disc: int = Field(default=1, ge=1)
    title: str
    duration: Timestamp | None = None
    apple_music_id: str | None = None
    isrc: str | None = None
    label: LabelSeed | None = None
    studio: StudioSeed | None = None
    links: list[LinkSeed] = []
    credits: list[CreditSeed] = []
    claims: list[ClaimSeed] = []
