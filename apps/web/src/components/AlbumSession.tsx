"use client";

import Link from "next/link";
import type { AlbumDetail, TrackDetail } from "@/api/client";
import { formatMs } from "@/lib/format";
import { appleMusicAlbumUrl, appleMusicTrackUrl } from "@/lib/listen";
import { revealPanel } from "@/lib/panel";
import { trackKey } from "@/lib/tracks";
import { AlbumCover } from "./AlbumCover";
import { PanelProvider, usePanel } from "./panel/PanelProvider";
import { PANEL_ID, type PanelTrack, selectPanelTab, SidePanel } from "./panel/SidePanel";

/** The album page: the tracklist on the left, everything we know on the right. */
export function AlbumSession({
  album,
  details,
  initialTrackId = null,
}: {
  album: AlbumDetail;
  /** Same order as album.tracks; null if a track failed to load. */
  details: (TrackDetail | null)[];
  /** The song to open on, from `?track=N`. */
  initialTrackId?: string | null;
}) {
  const panelTracks: PanelTrack[] = album.tracks.map((t, i) => ({
    id: trackKey(t),
    number: t.number,
    title: t.title,
    detail: details[i] ?? null,
  }));

  const albumUrl = appleMusicAlbumUrl(album.apple_music_id);

  return (
    <PanelProvider tracks={panelTracks} initialId={initialTrackId}>
      <main className="mx-auto max-w-6xl px-4 pb-24 pt-12 sm:px-6">
        <nav className="text-sm text-neutral-400">
          <Link href="/" className="hover:text-neutral-100">
            ← Albums
          </Link>
        </nav>

        <header className="mt-8 flex items-end gap-4 sm:gap-5">
          <AlbumCover url={album.artwork_url} title={album.title} className="size-24 sm:size-32" />
          <div className="min-w-0">
            <h1 className="break-words text-3xl font-semibold tracking-tight sm:text-4xl">
              <AlbumTitle title={album.title} />
            </h1>
            <p className="mt-1 text-lg text-neutral-400">
              <Link href={`/artist/${album.artist_slug}`} className="hover:text-neutral-100">
                {album.artist}
              </Link>
              {album.release_date ? ` · ${album.release_date.slice(0, 4)}` : ""}
              {album.label && (
                <>
                  {" · "}
                  <Link href={`/label/${album.label.slug}`} className="hover:text-neutral-100">
                    {album.label.name}
                  </Link>
                </>
              )}
            </p>
            {albumUrl && (
              <p className="mt-2 text-sm">
                <ListenLink href={albumUrl} className="text-neutral-400 hover:text-neutral-100">
                  Listen on Apple Music <span aria-hidden="true">↗</span>
                </ListenLink>
              </p>
            )}
          </div>
        </header>

        <div className="mt-8 grid grid-cols-[minmax(0,1fr)] items-start gap-8 lg:grid-cols-[22rem_minmax(0,1fr)]">
          <section aria-label="Tracklist" className="lg:sticky lg:top-6">
            <h2 className="text-sm uppercase tracking-widest text-neutral-500">Tracks</h2>
            <ol className="mt-3 space-y-1">
              {panelTracks.map((t, i) => (
                <TrackRow
                  key={t.id}
                  id={t.id}
                  number={t.number}
                  title={t.title}
                  durationMs={album.tracks[i].duration_ms}
                  notes={t.detail?.claims.length ?? 0}
                  listenUrl={appleMusicTrackUrl(album.apple_music_id, album.tracks[i].apple_music_id)}
                />
              ))}
            </ol>
          </section>

          <SidePanel tracks={panelTracks} album={album} />
        </div>
      </main>
    </PanelProvider>
  );
}

/** The album's name: opens the whole-album view in the panel. */
function AlbumTitle({ title }: { title: string }) {
  const { select } = usePanel();
  return (
    <button
      type="button"
      onClick={() => {
        select(null);
        selectPanelTab("overview");
      }}
      title="About the album"
      className="text-left hover:text-neutral-300"
    >
      {title}
    </button>
  );
}

function TrackRow({
  id,
  number,
  title,
  durationMs,
  notes,
  listenUrl,
}: {
  id: string;
  number: number;
  title: string;
  durationMs: number | null;
  /** How many approved claims we have about this song. */
  notes: number;
  listenUrl: string | null;
}) {
  const { selectedId, select } = usePanel();
  const selected = selectedId === id;

  return (
    <li className="flex items-center gap-1">
      <button
        type="button"
        onClick={() => {
          select(id);
          revealPanel(document.getElementById(PANEL_ID));
        }}
        aria-current={selected ? "true" : undefined}
        title="Read about this song"
        className={`flex min-w-0 flex-1 items-center gap-4 rounded-lg px-3 py-2 text-left hover:bg-neutral-900 ${
          selected ? "bg-neutral-900" : ""
        }`}
      >
        <span className="w-6 text-right tabular-nums text-neutral-500">{number}</span>
        <span
          className={`min-w-0 flex-1 truncate text-lg ${
            selected ? "text-neutral-100" : "text-neutral-300"
          }`}
        >
          {title}
        </span>
        {notes > 0 && (
          <span
            title={`${notes} notes about this song`}
            className="rounded-full bg-neutral-800 px-2 text-xs tabular-nums text-neutral-400"
          >
            {notes}
          </span>
        )}
        {durationMs != null && (
          <span className="tabular-nums text-neutral-500">{formatMs(durationMs)}</span>
        )}
      </button>
      {listenUrl && (
        <ListenLink
          href={listenUrl}
          label={`Listen to ${title} on Apple Music`}
          className="rounded-lg px-2 py-2 text-neutral-500 hover:bg-neutral-900 hover:text-neutral-100"
        >
          <span aria-hidden="true">↗</span>
        </ListenLink>
      )}
    </li>
  );
}

/** Listening happens elsewhere: a plain outbound link, no embed. */
function ListenLink({
  href,
  label,
  className,
  children,
}: {
  href: string;
  label?: string;
  className: string;
  children: React.ReactNode;
}) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      aria-label={label}
      title={label}
      className={className}
    >
      {children}
    </a>
  );
}
