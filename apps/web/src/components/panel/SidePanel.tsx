"use client";

import { useSyncExternalStore } from "react";
import type { AlbumDetail, TrackDetail } from "@/api/client";
import { availableTabs, nextTab, resolveTab, type TabId } from "@/lib/panel";
import { ConnectionsTab } from "./ConnectionsTab";
import { MakingTab } from "./MakingTab";
import { MeaningTab } from "./MeaningTab";
import { OverviewTab } from "./OverviewTab";
import { usePanel } from "./PanelProvider";
import { SourcesTab } from "./SourcesTab";

export interface PanelTrack {
  /** See trackKey. */
  id: string;
  number: number;
  title: string;
  detail: TrackDetail | null;
}

const LABELS: Record<TabId, string> = {
  overview: "Overview",
  meaning: "Meaning",
  making: "Making",
  connections: "Connections",
  sources: "Sources",
};

export const PANEL_ID = "about-panel";

const STORAGE_KEY = "runout.panel.tab";
const listeners = new Set<() => void>();

function readStoredTab(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

/** Choose a tab (and remember it). Also used by the album title. */
export function selectPanelTab(id: TabId) {
  try {
    localStorage.setItem(STORAGE_KEY, id);
  } catch {
    // Storage can be blocked; the panel still works without remembering.
  }
  listeners.forEach((l) => l());
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  window.addEventListener("storage", cb);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", cb);
  };
}

export function SidePanel({ tracks, album }: { tracks: PanelTrack[]; album: AlbumDetail }) {
  const { selectedId, select } = usePanel();
  // Server render and first paint use "no remembered tab"; the browser value follows.
  const stored = useSyncExternalStore(subscribe, readStoredTab, () => null);

  const track = tracks.find((t) => t.id === selectedId) ?? null;
  // The tabs are about the picked song, or about the album when none is picked.
  const subject = track ? track.detail : album;
  const claims = subject?.claims ?? [];
  const credits = subject?.credits ?? [];
  const links = subject?.links ?? [];
  const studio = subject?.studio ?? null;
  const label = subject?.label ?? null;
  const tabIds = availableTabs({
    meaning: claims.some((c) => c.topic === "meaning"),
    making:
      claims.some((c) => c.topic === "making") || credits.length > 0 || !!studio || !!label,
    connections: links.length > 0,
    sources: claims.some((c) => c.sources.length > 0),
  });
  const tab = resolveTab(stored, tabIds, track ? "meaning" : "overview") ?? "overview";

  return (
    <aside
      id={PANEL_ID}
      aria-label="About this album and song"
      className="min-w-0 scroll-mt-4 rounded-xl border border-neutral-800 bg-neutral-900/40 p-4 sm:p-5 lg:min-h-[24rem]"
    >
      <header className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="text-xs uppercase tracking-widest text-neutral-500">
            {track ? "About the song" : "About the album"}
          </div>
          <h2 className="truncate text-xl">
            {track ? `${track.number}. ${track.title}` : album.title}
          </h2>
        </div>
        {track && (
          <button
            type="button"
            onClick={() => select(null)}
            className="shrink-0 rounded-full border border-neutral-600 px-3 py-1 text-sm hover:border-neutral-300"
          >
            Whole album
          </button>
        )}
      </header>

      <div
        role="tablist"
        aria-label="Information"
        className="mt-4 flex overflow-x-auto border-b border-neutral-800 sm:gap-1"
        onKeyDown={(e) => {
          const next = nextTab(tabIds, tab, e.key) as TabId;
          if (next !== tab) {
            e.preventDefault();
            selectPanelTab(next);
            document.getElementById(`tab-${next}`)?.focus();
          }
        }}
      >
        {tabIds.map((id) => (
          <button
            key={id}
            id={`tab-${id}`}
            role="tab"
            type="button"
            aria-selected={tab === id}
            aria-controls={`tabpanel-${id}`}
            tabIndex={tab === id ? 0 : -1}
            onClick={() => selectPanelTab(id)}
            className={`shrink-0 border-b-2 px-2 py-2 text-sm sm:px-3 ${
              tab === id
                ? "border-neutral-100 text-neutral-100"
                : "border-transparent text-neutral-500 hover:text-neutral-300"
            }`}
          >
            {LABELS[id]}
          </button>
        ))}
      </div>

      <div
        key={`${selectedId ?? "album"}-${tab}`}
        role="tabpanel"
        id={`tabpanel-${tab}`}
        aria-labelledby={`tab-${tab}`}
        className="panel-fade mt-5 break-words"
      >
        {!subject ? (
          <p className="text-neutral-500">This song could not be loaded. Reload to try again.</p>
        ) : tab === "overview" ? (
          <OverviewTab claims={claims} about={track ? "song" : "album"} />
        ) : tab === "meaning" ? (
          <MeaningTab claims={claims} />
        ) : tab === "making" ? (
          <MakingTab claims={claims} credits={credits} studio={studio} label={label} />
        ) : tab === "connections" ? (
          <ConnectionsTab links={links} />
        ) : (
          <SourcesTab claims={claims} />
        )}
      </div>
    </aside>
  );
}
