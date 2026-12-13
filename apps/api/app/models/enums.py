import enum


class SourceKind(enum.StrEnum):
    interview = "interview"
    liner_notes = "liner_notes"
    documentary = "documentary"
    press = "press"
    social_post = "social_post"
    database = "database"
    book = "book"


class Tier(enum.StrEnum):
    primary = "primary"
    secondary = "secondary"
    tertiary = "tertiary"


class ClaimType(enum.StrEnum):
    fact = "fact"
    artist_intent = "artist_intent"
    interpretation = "interpretation"
    trivia = "trivia"


class Topic(enum.StrEnum):
    """What part of the record's story a claim belongs to."""

    background = "background"
    making = "making"
    meaning = "meaning"
    reception = "reception"
    legacy = "legacy"


class Depth(enum.StrEnum):
    summary = "summary"
    deep = "deep"


class Status(enum.StrEnum):
    draft = "draft"
    approved = "approved"
    rejected = "rejected"


class Stance(enum.StrEnum):
    supports = "supports"
    contradicts = "contradicts"


class EntityType(enum.StrEnum):
    """Things a claim can be about, and things a link can connect."""

    artist = "artist"
    album = "album"
    track = "track"
    person = "person"
    label = "label"
    studio = "studio"


class Relation(enum.StrEnum):
    samples = "samples"
    influenced_by = "influenced_by"
    features = "features"
    covers = "covers"
    references = "references"
    # The business around a record.
    released_by = "released_by"
    recorded_at = "recorded_at"
    produced_by = "produced_by"
    managed_by = "managed_by"
    signed_to = "signed_to"
