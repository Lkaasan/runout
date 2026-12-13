# Feature backlog

The living list of what we want to build. Tick items off as they ship, add new ideas at the bottom of the right section, and keep the status line current.
The current direction is set by [plans/reference-pivot/plan.md](../plans/reference-pivot/plan.md); [PLAN.md](PLAN.md) holds the original foundations plan.

**How to use it**
- `[x]` shipped, `[~]` in progress, `[ ]` not started. Put the PR link next to anything finished.
- IDs (`S1`, `K2`...) are stable so we can refer to them in PRs and chat. Don't renumber.
- One feature per PR where possible. Features are grouped by area, not ordered: you decide what to build next and move it into **Next up**.
- Anything with a ⚠️ has a legal, licensing or account decision to make before building.

**Status (2026-12-13):** Runout is a sourced reference for albums, artists and the music industry. Search, the homepage, artist pages and the album page (tracklist beside an information panel; `?track=N` links straight to a song) are in. The [reference pivot](../plans/reference-pivot/plan.md) is under way: the player, MusicKit and lyrics code are gone, and albums and songs link out to Apple Music. Claims are filed by topic, and the panel has Overview, Meaning, Making, Connections and Sources tabs. Labels, studios and people have pages.

## The vision

A place to dive deep into a record, the people who made it and the business around it. Every statement is sourced and typed (fact, artist intent, interpretation or trivia). Listening happens elsewhere; we only link out.

```
┌──────────────────────────┬──────────────────────────────────────┐
│  Cover, title, artist    │ [Overview][Meaning][Making]          │
│  Label · year            │ [Connections][Sources]               │
│  Listen on Apple Music ↗ │ ──────────────────────────────────── │
│                          │  tab content                         │
│  Tracklist               │  (each card: short body, then        │
│   1  ...            (6)  │   "Go deeper" for the long text,     │
│   2  ... selected  (11)  │   excerpts and sources)              │
└──────────────────────────┴──────────────────────────────────────┘
```

---

## The album page and its tabs

The core product surface.

- [x] **S1 Panel shell.** Tracklist on the left, information panel on the right on laptop and tablet; on small screens they stack (a true bottom sheet is still to do, see X3). Tab bar that remembers the last tab; picking a song opens it.
- [x] **S2 Embedded depth.** Cards show the short body with a "Go deeper" disclosure for the long text and sources.
- [x] **S8 Listen links.** "Listen on Apple Music" on the album and each song, from the stored Apple Music ID. Nothing shows without one.
- [ ] **S5 Layers.** Artist, album and track layers one tap away.
- [x] **S6 Topics.** Claims are filed by topic (background, making, meaning, reception, legacy).
- [x] **S7 Tabs by topic.** The tabs below, for the album or the selected song, hiding any with nothing to show (except Overview).

### Tabs

| Tab | What it shows | Depends on |
|-----|---------------|------------|
| **Overview** | Background, reception and legacy claims | S6 |
| **Meaning** | Sourced explanation: artist's own words first, then documented background, then interpretations, each styled differently | Existing claims |
| **Making** | How it was recorded, who played what, credits, studio | S6, credits data |
| **Connections** | Samples, influences, covers | Links data |
| **Sources** | Every source behind what you have read, with tier, stance and excerpts | Existing claims |

Reception gets a tab later, once there is content for it; until then it sits in Overview.

## Industry

Labels, studios, people and the business around a record.

- [x] **I1 Labels and studios.** New entities beside people: name, country, founded, parent label. Each album's link to one needs an approved claim.
- [x] **I2 Label and person pages.** `/label/<slug>` and `/person/<slug>` list albums, credits and claims; the album page links to them.
- [ ] **I3 Release and chart facts.** Ordinary sourced claims about an album or a label.
- [ ] **I4 Management and signings.** Who managed and signed whom (`managed_by`, `signed_to` links).
- [x] **I5 Studio pages.** What was recorded where (`/studio/<slug>`).

## Content depth

Making the content that exists richer and more trustworthy.

- [x] **K1 Real first album.** Four researched albums are in: *Animals*, *It Goes On*, *Knock Knock* and *Ants From Up There*.
- [ ] **K2 Primary-source retrieval.** For each artist-intent claim, find the original interview or book and record it as a primary source. This is the hardest and most valuable content step.
- [ ] **K3 Credits and "Making" data.** Per-track credits (players, engineers, studios, gear) from seed files and MusicBrainz.
- [ ] **K4 Source-conflict display.** Show disputed claims honestly (already styled; needs review).
- [~] **K5 Album shelf and artwork.** Cover art is shown on the album page and the homepage, hot-linked from each album's `artwork_url` (never copied into the repo; a placeholder shows if it is missing or fails). Still to do: a better shelf.
- [~] **K6 A niche of 20 to 30 albums.** Chosen and reviewed by the owner. Reference pivot slice 6. Niche: the Windmill scene; a pilot of three is in ([review list](../plans/reference-pivot/pilot-review.md)).

## Connections (the deep-dive graph)

- [ ] **G1 Entity pages.** People, samples and influences, with links in both directions.
- [ ] **G3 Graph browsing.** Follow links across albums and artists.

## Live layer and photos ⚠️

See the band at shows from around the time the album came out, plus performances of each song.

- [ ] **F1 Photo data model.** Store links, IDs, credits and licences only, never copies. Fields: image URL at source, photographer, licence, date, venue, source page.
- [ ] **F2 Photos from open sources.** Wikimedia Commons first (clear licences). Show photographer credit and licence on every image.
- [ ] **F3 Photos tab.** Era-matched gallery for the album (shows around release, tour, studio), grouped by date or tour leg.
- [ ] **F4 Photo rights decisions ⚠️.** Press photos from labels, fan uploads with a licence grant, and anything from photographers directly each need an explicit rule before use.
- [ ] **V1 Performances data.** Per song: links to official videos and Internet Archive recordings, with notes on what changed live.
- [ ] **V2 Live tab.** Performances of each song over time.
- [ ] **V3 Shows and setlists ⚠️.** setlist.fm data is free for non-commercial use only; agree terms before charging.
- [ ] **V4 Tour timeline.** Where the band was while the album came out.

## Community ⚠️

Needs user accounts, which the foundations plan explicitly left out. Decide the rules before building anything.

- [ ] **C1 Accounts.** Sign-in, so contributions have an author.
- [ ] **C2 Submit a reading.** Let a reader write their interpretation of a song. These are always shown as interpretation, credited to the author, never as fact.
- [ ] **C3 Moderation.** Review queue for submissions (reuse the admin review flow), reporting, removal.
- [ ] **C4 Community tab.** Show approved readings per song, with votes or "this helped me".
- [ ] **C5 Fact suggestions.** Let people propose a fact with a source; it goes through the same claim rules as everything else.
- [ ] **C6 Reputation and verified artists.** Later.

**Decisions needed ⚠️:** who may post, whether readings need approval before showing, how to handle abuse, and what the legal terms say about user content. Submissions must never reproduce lyric text.

## Admin and operations

- [ ] **A1 Admin review UI.** Review queue with sources, contradictions and inline approve, reject and edit. Show the API's rule error when approval is blocked.
- [ ] **A2 Content importer from the browser.** Re-import an album from the admin page and show the import report.
- [ ] **A3 Hosting.** Decide where it runs before the first public link.
- [ ] **A4 Real admin auth.** Replace the single shared password once there are accounts.

## Polish

- [ ] **X1 PWA shell.** Manifest, icons, installable on Chrome and iPad Safari.
- [ ] **X2 Accessibility pass.** No serious issues in an automated check; keyboard control of search and tabs.
- [ ] **X3 Tablet and phone layouts.** Laptop and tablet first, phone second.
- [ ] **X4 Calm design pass.** Dark theme, large type, motion respects reduced-motion.
- [~] **X5 Search.** Artists and albums in the library by name (`GET /search`, homepage box with suggestions, `/search` page); artists have pages at `/artist/<slug>`. Still to do: songs, people and claims.

## Later and maybe

- [~] **Z1 AI source gathering and claim extraction (the information finder).** Plan: [plans/information-finder/plan.md](../plans/information-finder/plan.md). Must keep human review and the claim rules.
  - [x] Z1.0 Spec, gold set (Animals) and scoring: `uv run python -m app.research score animals --oracle`
  - [x] Z1.1 No-AI collectors (MusicBrainz, Wikipedia) and page cache: `uv run python -m app.research collect animals`
  - [x] Z1.2 Extractor (Claude Code, subscription) and deterministic code checks (verbatim excerpt match, tiers, lyric guard): `uv run python -m app.research extract animals`; run log in `apps/api/evals/RESULTS.md`
  - [x] Z1.3 Verifier and conflict detection, plus reading hand-picked press pages (`research.yaml`): `app.research extract`, `app.research verify-eval`
  - [x] Z1.4a Start a brand-new album with no hand-written files: `app.research init "<Artist>" "<Album>"` (first used on Westside Cowboy, *It Goes On*, 2026)
  - [x] Z1.4b `app.research promote <slug>`: moves the clean proposals into the seed files so they show in the app (artist intent stays out until a primary source is confirmed)
  - [~] Z1.4 Agentic web search and primary-source tracing (also K2): `uv run python -m app.research trace animals` finds and checks the original publication of artist-intent claims and proposes it as primary for a person to confirm. Not yet: searching for pages to support ordinary facts, full text of books on archive.org, PDFs
  - [ ] Z1.5 Proposals as a PR with provenance
  - [ ] Z1.6 Eval loop on held-out albums; second gold album
  - [ ] Z1.7 Admin-queue integration (needs A1)
- [ ] **Z3 Native iOS and Android apps.**
- [ ] **Z5 Social features and sharing.**
- [ ] **Z6 Payments.**

---

## Next up

The remaining [reference pivot](../plans/reference-pivot/plan.md) slices, one PR each, in order (1 docs, 2 removing playback, 3 topics, 4 the album page and 5 labels and studios are done):

6. Content: a niche of 20 to 30 albums (K6, human-led).

## Open decisions

| # | Decision | Needed before |
|---|----------|---------------|
| D2 | ~~Which niche~~ Decided: the Windmill scene | K6 |
| D3 | Working name for the app | First public link |
| D5 | ~~Which tabs ship first~~ Decided: Overview, Meaning, Making, Connections, Sources | S7 |
| D6 | Photo and video rights policy | F2 |
| D7 | Community rules, moderation and legal terms | C1 |
| D8 | Hosting | A3 |

## Done log

Shipped items with PR links go here, newest first. Older entries describe the product as it was then.

- Labels, studios and people with pages (I1, I2, I5): reference pivot slice 5
- Album page by topic (S7): [#25](https://github.com/Lkaasan/runout/pull/25)
- Search, homepage and artist pages (X5, part): [#20](https://github.com/Lkaasan/runout/pull/20)
- Browse-first album page: [#19](https://github.com/Lkaasan/runout/pull/19)
- Layout: tracklist left, information right; Album tab (before, after, credits) and Meaning tab (all of a song's approved claims, grouped by who is speaking)
- Animals seed content: [#6](https://github.com/Lkaasan/runout/pull/6)
- Side panel shell and Now tab, embedded depth (S1, S2, S3, S4): [#5](https://github.com/Lkaasan/runout/pull/5)
- Foundations M4 player foundation (P1 to P6): [#4](https://github.com/Lkaasan/runout/pull/4)
- Foundations M1 repo and tooling: [#1](https://github.com/Lkaasan/runout/pull/1)
- Foundations M2 data model, migrations, importer: [#2](https://github.com/Lkaasan/runout/pull/2)
- Foundations M3 read API, typed client, admin API, runnable web UI: [#3](https://github.com/Lkaasan/runout/pull/3)

---

## Parked / removed

The product was first built around reading along while a record played. Playback was parked on 2026-11-23 and the idea was dropped on 2026-12-04. IDs are kept so old PRs still make sense. Nothing here is planned.

### Play the music (code removed)

- **P1 to P3, P5, P6** (shipped in [#4](https://github.com/Lkaasan/runout/pull/4)): player interface and fake player, playback state provider, player bar, non-subscriber handling, track highlighting and queue.
- **P4 Apple Music playback** (built in #4, never tested with real credentials): `MusicKitPlayer` and `GET /musickit/developer-token`.

### Reading in time with the music

- **S3 "Now" tab: moments.** Cards that fade in at a timestamp.
- **S4 Between-songs intro.** A short card before the next song.
- **G2 Play the original.** Pause the album to play a sampled track.
- **Z2 Spotify support** and **Z4 Saved sessions and listening history.**

### Lyrics (code and tables removed)

- **L1 Lyrics provider**, **L2 Lyrics tab**, **L3 Annotation markers**, **L4 Lyrics page**, **L5 Dev lyrics stub.** None shipped beyond the interface. Lyric text is never stored.

### Closed decisions

- **D1** Apple Developer account and MusicKit key, and **D4** lyrics licence route: no longer needed.
