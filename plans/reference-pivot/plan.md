# Plan: turn Runout from a listening app into a music reference

You are a coding agent working in this repo. Read `CLAUDE.md` first (commands and rules), then `apps/web/AGENTS.md` (Next.js version notes: read `node_modules/next/dist/docs` before writing frontend code). Follow the repo rule: **one PR per slice below, stop for review after each**. Do not start the next slice until told to.

## Why

Product decision (2026-12-04): drop "read along while the record plays". Runout is now a place to dive deep into albums, artists and the music industry, with every statement sourced and typed (fact / artist intent / interpretation / trivia). Listening happens elsewhere; we only link out.

Playback was already parked on 2026-11-23 and the album page is browse-first. This plan removes the leftovers and adds what a reference site needs: topics instead of listening phases, and industry entities (labels, studios).

## Ground rules

- Every factual statement stays a claim with sources; public endpoints return only `approved` claims. Do not change the five claim rules in `services/claim_rules.py`.
- Never store lyric text anywhere. After this plan there is no lyrics code at all.
- Never copy images into the repo; photos and covers are links with credit and licence.
- Do not touch `.research-cache/`, `.env`, `apps/api/dev.db`, or `content/albums/*/proposals/` history except where slice 3 says so.
- Before each PR: `pnpm lint`, `pnpm test`, and `pnpm gen:api` (CI fails if the OpenAPI client is stale). If you change models, create an Alembic migration (`test_migrations.py` fails on drift).
- Keep each PR small enough to review. If a slice turns out larger than described, split it and say so.

## Step 0: before slice 1

Run `git status`. The tree has untracked `.claude/` and `apps/web/AGENTS.md`; do not commit `.claude/`. Make sure branch `ants-from-up-there` is merged or rebased onto `main`, then branch each slice from `main`.

## What is coupled to listening today (verify with grep before deleting)

| Area | Where | Fate |
|---|---|---|
| Player | `apps/web/src/player/*`, `components/PlayerBar.tsx`, `TrackPlayButton.tsx`, `lib/playback.ts` and test | Delete |
| Apple Music server side | `apps/api/app/routes/musickit.py`, `services/musickit_token.py`, `tests/test_musickit.py`, MusicKit settings in `config.py` and `.env.example`, router registration in `main.py` | Delete |
| Lyrics | `apps/web/src/lyrics/LyricsProvider.ts`, `Annotation` model and table, `annotations:` blocks in seed YAML | Delete |
| Timed moments | `Moment` model and table (`start_ms`, `end_ms`), `lib/moments.ts` and test, "Now" tab, between-songs intro, `between` field | Delete |
| Phase | `Phase` enum, `Claim.phase`, `phase:` in every seed file, `pipeline/models.py`, `extractor.py`, `render.py`, `promote.py`, `verifier.py`, `scoring.py`, `evals/gold/animals.yaml` | Replace with `topic` (slice 3) |
| Depth | `Depth` enum listen/study, `ListenForTab` | Keep the idea (short body plus "Go deeper"); rename values (slice 3) |
| Docs | README, `CLAUDE.md`, `docs/PLAN.md`, `ARCHITECTURE.md`, `FEATURES.md` | Rewrite (slice 1) |

**Keep unchanged:** claim model and rules, sources and tiers, seed loader and importer, admin review, the whole information-finder pipeline (`collect`, `extract`, `verify`, `promote`, `trace`) apart from the phase to topic change, cover art, search, artist pages, Apple Music IDs on tracks (reused for outbound links).

## Target shape

- **Topic replaces phase.** Values: `background`, `making`, `meaning`, `reception`, `legacy`. Backfill mapping from old data:
  - `phase: before` -> `background`
  - `phase: during` or `between`, type `artist_intent` or `interpretation` -> `meaning`
  - `phase: during` or `between`, type `fact` or `trivia` -> `making`
  - `phase: after` -> `reception`, or `legacy` if the claim is about influence on later artists
  - When a claim fits two topics, choose the more specific one and list it in the migration report.
- **Depth values** become `summary` and `deep` (was `listen` and `study`). UI behaviour is unchanged: a card shows `body`; "Go deeper" reveals `body_long`, excerpts and sources.
- **Album page tabs:** Overview, Meaning, Making, Connections, Sources. Remove "Now" and "Listen for". Reception gets a tab later, once there is content.
- **Industry layer:** new entities `label` and `studio` next to `person`. `EntityType` gains `label`, `studio`. `Relation` gains `released_by`, `recorded_at`, `produced_by`, `managed_by`, `signed_to`. Release and chart facts are ordinary claims whose subject is an album or label. New pages `/label/[slug]` and `/person/[slug]`; credits link to them.
- **Listening is a link.** Album and track pages show "Listen on Apple Music" built from the stored Apple Music ID. No embeds, no SDK.

## Slices

### Slice 1: docs and positioning (no code)

- Rewrite `README.md` tagline: a sourced reference for albums, artists and the music industry. Update `CLAUDE.md` Rules: remove the MusicKit and `LyricsProvider` lines and the `claude`-less player commands if any; keep the claim rules.
- `docs/FEATURES.md`: replace the vision diagram and status line; move "Play the music" and "Lyrics" sections to a **Parked / removed** section at the bottom; rework the tab table to Overview, Meaning, Making, Connections, Sources; add an **Industry** section (labels, studios, release and chart facts, management).
- `docs/PLAN.md` and `docs/ARCHITECTURE.md`: add a banner at the top pointing to this plan and saying what is out of date. Do not fully rewrite them yet; slice 3 and 5 will update the architecture pages.
- Done when: no doc describes Runout as a listening or playback app except the Parked section.

### Slice 2: remove player, MusicKit and lyrics code

- Delete the files in the table's Player, Apple Music, Lyrics rows. Remove `PlaybackProvider` and `PlayerBar` from the layout and `AlbumSession`; remove play buttons from the tracklist.
- Keep `Moment` and `Annotation` tables for now (slice 3 drops them), but stop returning them from the API if that simplifies the UI. Do not change DB schema in this slice.
- Fix `AlbumSession.test.tsx`, `panel.test.ts` and anything else that referenced playback. Remove unused env vars from `.env.example`.
- Add the outbound "Listen on Apple Music" link on the album page and per track, from the existing Apple Music ID. If an album has no ID, show nothing.
- Run `pnpm gen:api`. Done when: `pnpm lint`, `pnpm test` pass; `grep -ri "musickit\|PlayerAdapter\|LyricsProvider\|PlaybackProvider" apps` returns nothing; the album page still renders for all five albums.

### Slice 3: schema, `topic` in; `phase`, moments, annotations out

1. Inspect first: read `models/entities.py`, `models/enums.py`, `services/seed_schema.py`, `importer.py`, `serialize.py`, and one seed track YAML. Write down in the PR description exactly how moments and annotations appear in the YAML.
2. **Migration script** `apps/api/scripts/migrate_seed_topics.py` with `--dry-run`. It rewrites `content/albums/*/album.yaml`, `tracks/*.yaml`, `sources.yaml` only if needed, and `proposals/*/proposal.yaml`, applying the mapping above, removing `moments:`, `annotations:` and `between:` blocks, renaming depth values, and printing one line per claim: key, old phase, type, new topic. Preserve YAML comments and key order if the loader library allows it; if not, say so in the PR.
3. **Alembic 0003:** add `Claim.topic` (non-null after backfill), backfill from phase and type in SQL, rename depth values, then drop `Claim.phase`, `Moment`, `Annotation`. Downgrade may raise; say so in the file.
4. Update `seed_schema.py`, `importer.py`, `serialize.py`, `schemas.py` (remove moments, annotations, between from `TrackDetail`), and routes. A claim without a topic fails validation with a clear message.
5. Update the finder: `pipeline/models.py`, `extractor.py` (prompts ask for a topic from the five values, not a phase), `render.py`, `promote.py`, `verifier.py`, `scoring.py`, `evals/gold/animals.yaml`, and the pipeline tests. Saved model answers in `.research-cache/llm/` are keyed by prompt, so changed prompts cause fresh calls; do not run extract or trace against live models in this PR. Update fixtures instead.
6. Update `docs/ARCHITECTURE.md` (data model and ER diagram, folder tree) to match.
- Done when: fresh `dev.db` via `pnpm setup` imports all five albums; `uv run pytest` and `pnpm test` pass; `uv run python -m app.research score animals --oracle` gives the same score as before the change (record before and after in the PR); no `phase`, `Moment`, `Annotation` or `start_ms` remain in code or YAML.
- Review aid: attach the migration script's per-claim report to the PR so the reviewer can sanity check the mapping, and keep the seed-file rewrite in its own commit.

### Slice 4: album page by topic

- Replace the panel tabs with Overview (album-level background and summary claims), Meaning, Making, Connections, Sources. The tracklist stays on the left; picking a song still opens the panel and `?track=N` still deep-links. Reuse `MeaningTab`, `ClaimCard`, `ClaimList`; build Making (grouped by topic `making`, plus credits) and Sources (bibliography derived from the track's claims, with tier and stance) and Connections (samples, influences, covers from `Link`, as a list for now).
- Remove `ListenForTab`, the Now tab and their tests. Keep last-tab memory in localStorage with try/catch.
- Hide tabs with nothing to show (except Overview). Respect `prefers-reduced-motion` for any transitions.
- Before polishing the layout, check it against the design canvas at `https://claude.ai/code/artifact/fa2bdefc-509b-4341-9f15-16d637580bed` if available, but treat it as stale: it still shows listening screens.
- Done when: all five albums browse correctly at laptop and phone widths; component tests cover each tab's empty and populated states.

### Slice 5: industry entities

- Models and migration 0004 for `Label` and `Studio` (name, slug, country, founded, parent label optional). Add to `EntityType`; extend `Relation` as above. Seed schema: optional `label:` and `studio:` on albums and tracks; importer upserts them and creates links.
- Routes `GET /entities/label/{slug}`, `/person/{slug}` (check what `routes/entities.py` already offers first and extend). Pages `/label/[slug]` and `/person/[slug]` listing albums, credits and claims about them. Credits on the album page link to person pages.
- Seed one real example end to end (a label and a producer for an existing album) with sourced claims; use the finder only through `collect` and `extract` if the user approves usage.
- Done when: an album page links to its label, studio and people, and those pages list their albums.

### Slice 6: content (human-led)

Not a coding task. Once slice 4 is merged, the user picks 20 to 30 albums in one niche. For each, run the finder pipeline in `CLAUDE.md`: `init`, `collect`, `extract`, `promote`, `trace`, then a human reviews every artist-intent claim. Report on each album: claim count, share with a primary source, claims flagged for conflicts.

## Risks

- The phase to topic mapping is a judgement, not a rule. That is why the script prints a report and the rewrite is its own commit.
- Pipeline prompts changed in slice 3 may shift extraction quality. The oracle score test only proves the scorer, not the prompts; flag this to the user rather than claiming parity.
- Do not delete `content/albums/*/proposals/` runs; they are the audit trail for promoted claims.
- If anything here contradicts what you find in the code, trust the code, stop, and ask.

## Definition of done

No player, MusicKit, lyrics, moments, annotations or phase in code, docs or seed files; five albums import and render under topic tabs; label and person pages exist; `pnpm lint` and `pnpm test` pass; the finder runs end to end on a new album and produces topic-tagged proposals.
