# Architecture

How the app is built today. For direction see the [reference pivot plan](../plans/reference-pivot/plan.md); [PLAN.md](PLAN.md) is the original foundations plan.

**Status:** Runout is a sourced reference for albums, artists and the music industry. You can search, browse artists and albums, pick a song and read what we know about it, with sources. Listening happens elsewhere: albums and songs link out to Apple Music. The information panel has **Overview**, **Meaning**, **Making**, **Connections** and **Sources** tabs for the album or the selected song. Albums link to their label, studio and people, each with a page of its own.

## System overview

```mermaid
flowchart LR
    subgraph Content["content/albums/&lt;slug&gt;/"]
        Y["album.yaml<br/>sources.yaml<br/>tracks/NN-*.yaml"]
    end

    subgraph API["apps/api (FastAPI)"]
        L["seed_loader<br/>+ seed_schema<br/>(validate)"]
        I["importer<br/>(upsert)"]
        R["claim_rules<br/>(5 rules)"]
        PUB["Public routes<br/>/albums /entities"]
        ADM["Admin routes<br/>/admin (basic auth)"]
        S["serialize<br/>public_claims()"]
    end

    DB[("Database<br/>Postgres 16 or SQLite")]

    subgraph WEB["apps/web (Next.js)"]
        P["Server-rendered pages<br/>/ and /album/[slug]"]
        C["Typed client<br/>openapi-fetch"]
    end

    Y -->|"python -m app.seed import<br/>or POST /admin/import"| L --> I --> DB
    I --> R
    ADM --> R
    ADM <--> DB
    PUB --> S --> DB
    C -->|HTTP JSON| PUB
    P --> C
    Browser((Browser)) --> P
    API -. "OpenAPI schema<br/>pnpm gen:api" .-> C
```

Two ideas run through everything:

1. **Everything a user reads is a claim.** A claim has a subject (artist, album, track), a type (fact, artist intent, interpretation, trivia), a topic (background, making, meaning, reception, legacy), a depth (summary or deep) and sources. Only `approved` claims are ever public.
2. **Content is data, not code.** Albums are hand-written YAML, validated and imported into the database. Review decisions live in the database and survive re-imports.

## Folder structure

```
runout/
├── apps/
│   ├── api/                         FastAPI backend (Python 3.12, uv)
│   │   ├── app/
│   │   │   ├── main.py              App, CORS, router registration
│   │   │   ├── config.py            Settings from env / .env
│   │   │   ├── db.py, deps.py       Engine, session, admin basic auth
│   │   │   ├── schemas.py           Pydantic request/response models (drive the TS client)
│   │   │   ├── seed.py              CLI: python -m app.seed import <slug> | --all
│   │   │   ├── research.py          CLI for the information finder
│   │   │   ├── export_openapi.py    Writes the OpenAPI schema for the client
│   │   │   ├── models/              SQLAlchemy models + enums
│   │   │   ├── routes/              health, albums, browse (search, artists), entities (labels, studios, people), admin
│   │   │   ├── services/
│   │   │   │   ├── claim_rules.py   The five claim rules (single place status changes)
│   │   │   │   ├── seed_schema.py   Pydantic models for the YAML files
│   │   │   │   ├── seed_loader.py   Read + validate + cross-reference seed files
│   │   │   │   ├── importer.py      Idempotent upsert into the database
│   │   │   │   ├── browse.py        Search and artist pages
│   │   │   │   ├── entity_pages.py  Label, studio and person pages
│   │   │   │   └── serialize.py     ORM -> API models; approved-only claim queries
│   │   │   └── pipeline/            Information finder: collect, extract, verify, trace, promote
│   │   ├── alembic/                 Migrations (0001 initial, 0002 artist slug, 0003 claim topic, 0004 labels and studios)
│   │   ├── evals/                   Gold sets and run log for the finder
│   │   ├── scripts/                 One-off migrations of seed files
│   │   └── tests/                   pytest (SQLite in memory)
│   └── web/                         Next.js 16 frontend (App Router, Tailwind 4)
│       ├── openapi.json             Generated. Committed, CI checks it is fresh
│       └── src/
│           ├── app/                 Routes: /, /search, /album, /artist, /label, /studio, /person (/[slug])
│           ├── api/                 client.ts (typed client), schema.d.ts (generated)
│           ├── components/          AlbumSession, SearchBox, cards, ClaimCard, ClaimList, panel/ (one file per tab)
│           └── lib/                 format, panel, meaning, sources, search, tracks, listen (outbound links)
├── content/albums/<slug>/
│   ├── album.yaml                   Artist, album, credits, album and artist claims
│   ├── sources.yaml                 Sources that claims cite
│   ├── tracks/NN-*.yaml             Per track: claims, links, credits
│   ├── research.yaml                Extra pages for the finder (optional)
│   └── proposals/<run>/             Finder output: the audit trail, never imported
├── docs/, plans/                    Docs and plans
├── .github/workflows/ci.yml         CI (api, web, client freshness)
└── CLAUDE.md                        Commands and rules for working in the repo
```

## Data model

```mermaid
erDiagram
    ARTIST ||--o{ ALBUM : has
    ALBUM ||--o{ TRACK : has
    PERSON ||--o{ CREDIT : "credited as"
    LABEL  |o--o{ LABEL : "parent of"
    LABEL  ||--o{ LINK : "released_by"
    STUDIO ||--o{ LINK : "recorded_at"
    ALBUM  ||--o{ CREDIT : ""
    TRACK  ||--o{ CREDIT : ""
    CLAIM  ||--o{ CLAIM_SOURCE : "backed by"
    SOURCE ||--o{ CLAIM_SOURCE : ""
    CLAIM  |o--o{ LINK : "explains"

    CLAIM {
        string key "album-slug/claim-id"
        enum subject_type "artist album track person label studio"
        int subject_id "polymorphic, no FK"
        enum type "fact artist_intent interpretation trivia"
        enum topic "background making meaning reception legacy"
        enum depth "summary deep"
        enum status "draft approved rejected"
        bool flagged "has a contradicting source"
        string author "required for interpretations"
    }
    CLAIM_SOURCE {
        enum stance "supports contradicts"
        string excerpt
        string locator
    }
    SOURCE {
        enum kind "interview liner_notes ..."
        enum tier "primary secondary tertiary"
    }
    LINK {
        enum from_type
        int from_id
        enum to_type
        int to_id "null if target is outside the catalogue"
        enum relation "samples ... released_by recorded_at"
        string target_title
        string target_apple_music_id
    }
```

Notes:
- `claim.subject_*` and `link.from_*` / `to_*` are polymorphic references, so they are not foreign keys.
- A link can point at something that is not in the database (for example a sampled original). It is then described by `target_title` and `target_apple_music_id`.
- Lyric text is never stored.
- The relations are `samples`, `influenced_by`, `features`, `covers`, `references`, `released_by`, `recorded_at`, `produced_by`, `managed_by` and `signed_to`.
- A label or studio is named in an album or track file (`label: { name: Drag City, claim: auto-030 }`). The claim is required: the link is only public once that claim is approved. `country`, `founded` and a label's `parent` are stored but never served, because nothing sources them; say such things in a claim.
- A claim can be about a label, studio or person: in `album.yaml`, give it `subject: label` and `about: Drag City`.
- `topic` says what part of the record's story a claim belongs to. `depth` says whether it shows up front (`summary`) or under "Deeper notes" (`deep`); either way a card shows `body`, and "Go deeper" reveals `body_long`, excerpts and sources.
- Enums are stored as VARCHAR with a CHECK constraint, so the same schema works on Postgres and SQLite.

## The claim rules

All status changes go through [claim_rules.py](../apps/api/app/services/claim_rules.py).

| # | Rule | Where it applies |
|---|------|------------------|
| 1 | A `fact` needs at least one supporting source | `approve()`, importer, admin PATCH |
| 2 | `artist_intent` needs a supporting source of tier `primary` | same |
| 3 | Any contradicting source flags the claim; it cannot be **auto**-approved (a human still can) | importer blocks, admin allows |
| 4 | An `interpretation` needs no source but must have an author, and is always shown as interpretation | `approve()`, UI styling |
| 5 | Public endpoints return only `approved` claims | `approved_only()` used by `public_claims()` |

## Code flows

### 1. Importing an album

```mermaid
sequenceDiagram
    participant CLI as uv run python -m app.seed import slug
    participant LD as seed_loader
    participant IM as importer
    participant CR as claim_rules
    participant DB as Database

    CLI->>LD: load_album(content_dir, slug)
    LD->>LD: parse YAML, validate with Pydantic
    LD->>LD: cross-check source refs and claim refs
    alt any error
        LD-->>CLI: errors (file, path, reason), nothing imported
    else valid
        LD-->>CLI: AlbumBundle
        CLI->>IM: import_album(session, bundle)
        IM->>DB: upsert artist, album, tracks, sources, people
        loop each claim (key = slug/claim-id)
            IM->>DB: upsert claim, replace its claim_sources
            IM->>CR: refresh_flag, approve(auto=True) if reviewed
            CR-->>IM: ok or violations (stays draft + warning)
        end
        IM->>DB: replace links, credits
        IM-->>CLI: report (counts, warnings)
    end
```

Behaviour worth knowing:
- Every claim must declare a `topic`; leaving it out fails validation and says which values are allowed.
- **Re-importing is safe.** Existing claims keep their status unless the text changed or they no longer pass the rules, in which case they go back to `draft`. Links and credits are replaced wholesale.
- Timestamps in YAML (track durations) must be quoted (`"2:14"`), because unquoted values are parsed as numbers.

### 2. Reading an album in the browser

```mermaid
sequenceDiagram
    participant B as Browser
    participant N as Next.js server (page.tsx)
    participant A as FastAPI
    participant S as serialize.public_claims
    participant DB as Database

    B->>N: GET /album/placeholder-album
    N->>A: GET /albums/placeholder-album
    A->>S: approved claims on the album and artist
    S->>DB: SELECT ... WHERE status = approved
    A-->>N: AlbumDetail (tracks, credits, claims, links)
    loop each track (in parallel)
        N->>A: GET /albums/slug/tracks/N
        A-->>N: TrackDetail (claims, credits, links)
    end
    N-->>B: server-rendered HTML
```

- The page fetches everything at every depth and the UI decides what to fold away. The API's `depth` filter exists but the web app does not use it.
- `AlbumSession` (client) wraps the page in `PanelProvider`. The tracklist is on the left (each song shows how many notes we have) and the information panel on the right; on narrow screens they stack, and picking a song scrolls the panel into view. The selected song is mirrored in the address as `?track=N`.
- The panel's tabs describe whatever is selected, the album (nothing selected) or one song:

| Tab | Shows | Offered when |
|-----|-------|--------------|
| Overview | Claims with topic background, reception or legacy | always |
| Meaning | Claims with topic meaning, grouped by who is speaking | there is one |
| Making | Claims with topic making, then credits | there is either |
| Connections | `Link`s starting at the album or song | there is one |
| Sources | Every source behind the claims, primary first, with the claims it backs or disputes | there is a claim |

- The last tab used is remembered in `localStorage`. If the new selection lacks it, a song falls back to Meaning and then Overview; the album falls back to Overview.
- The album header links to the label; the Making tab links to the studio and each credited person. `/label/<slug>` and `/studio/<slug>` list the albums with the claim that connects each one; `/person/<slug>` lists credits. A label or studio with nothing approved is a 404.
- "Listen on Apple Music" links are built from the stored Apple Music IDs (`lib/listen.ts`) and only show when the album has one.
- The typed client (`api.GET("/albums/{slug}", ...)`) is generated from the API schema, so a mismatch is a TypeScript error.
- Pages are server-rendered with `cache: "no-store"`, so newly approved claims show up on the next load.

### 3. Reviewing a claim

```mermaid
sequenceDiagram
    participant AD as Admin (HTTP basic)
    participant API as /admin routes
    participant CR as claim_rules
    participant DB as Database

    AD->>API: GET /admin/claims?status=draft
    API-->>AD: claims, flagged first, each with sources and problems[]
    AD->>API: PATCH /admin/claims/id {status: approved}
    API->>CR: approve(claim)
    alt rule violated
        CR-->>API: ClaimRuleError(violations)
        API->>DB: rollback (edits not saved)
        API-->>AD: 422 {message, violations[]}
    else ok
        API->>DB: commit
        API-->>AD: 200 claim (now public)
    end
```

There is no admin UI yet (Milestone 7). Today you can use the API directly, for example with `curl -u admin:<ADMIN_PASSWORD>` or the interactive docs at `http://localhost:8000/docs`.

### 4. Keeping the TypeScript client in sync

```
change schemas.py or a route
  -> pnpm gen:api
       1. app.export_openapi writes apps/web/openapi.json
       2. openapi-typescript writes apps/web/src/api/schema.d.ts
  -> commit both generated files
CI "client" job re-runs pnpm gen:api and fails on any git diff
```

## API reference

| Method | Path | Auth | Returns |
|--------|------|------|---------|
| GET | `/health` | none | `{status: "ok"}` |
| GET | `/albums` | none | Shelf of albums |
| GET | `/albums/{slug}` | none | Album, tracklist, credits, album links, album and artist claims |
| GET | `/albums/{slug}/tracks/{number}` | none | Track with claims, credits, links (`?disc=` optional) |
| GET | `/search?q=` | none | Artists and albums by name |
| GET | `/artists`, `/artists/{slug}` | none | Artists, and one with their albums and claims |
| GET | `/labels/{slug}`, `/studios/{slug}`, `/people/{slug}` | none | Name, albums and claims |
| GET | `/entities/{type}/{id}` | none | Name, claims, links out and links in |
| GET | `/admin/claims?status=draft` | basic | Review queue with `problems` |
| PATCH | `/admin/claims/{id}` | basic | Approve, reject or edit; 422 if a rule fails |
| POST | `/admin/import/{slug}` | basic | Re-import an album's seed files |

The album, track and entity endpoints accept `?depth=summary|deep`. Interactive docs are at `/docs` while the API runs.

Admin uses a single shared password (`ADMIN_PASSWORD`, any username). If it is empty, admin routes return 503.

## Running it

| Command | What it does |
|---------|--------------|
| `pnpm setup` | Install deps, run migrations, import every album |
| `pnpm db` | Start Postgres in Docker (optional; SQLite works for local dev) |
| `pnpm dev` | API on :8000 and web on :3000 together |
| `pnpm gen:api` | Regenerate the TypeScript client |
| `pnpm lint` / `pnpm test` | Run both apps' checks |

Configuration is in `.env` (see `.env.example`): `DATABASE_URL`, `WEB_ORIGIN`, `ADMIN_PASSWORD`, `NEXT_PUBLIC_API_URL`. For SQLite use `DATABASE_URL=sqlite:///./dev.db`.

Requirements: Node 22.12 or newer, pnpm, uv. Docker is optional.

## Testing and CI

- **API:** pytest against in-memory SQLite. Covers each claim rule, the importer (including broken YAML errors and idempotent re-import), that migrations match the models, that constraint names are unique under the Postgres dialect, public endpoints (drafts and rejected claims never leak, depth filter) and admin endpoints (auth, rule enforcement).
- **Web:** Vitest for helpers and components (each tab empty and populated), ESLint, and a production build.
- **CI** (`.github/workflows/ci.yml`), on every PR:
  - `api`: ruff, pytest, then migrations and a double import against a real Postgres service.
  - `web`: lint, test, build.
  - `client`: regenerates the TypeScript client and fails if it differs from what is committed.

## Where the rest fits

| Next | Adds |
|------|------|
| Slice 6 | A niche of 20 to 30 albums |
| Later | Admin review UI, hosting, photos and performances (see [FEATURES.md](FEATURES.md)) |
