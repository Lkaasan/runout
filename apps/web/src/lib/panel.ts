/** Which tab of the information panel is open. Pure helpers. */

/** The remembered tab if it is on offer, else the preferred one, else the first. */
export function resolveTab<T extends string>(
  stored: string | null,
  available: T[],
  preferred?: T,
): T | null {
  const wanted = available.find((t) => t === stored) ?? available.find((t) => t === preferred);
  return wanted ?? available[0] ?? null;
}

/** Arrow-key navigation for the tab list (wraps around). */
export function nextTab(available: string[], current: string, key: string): string {
  const i = available.indexOf(current);
  if (i < 0) return available[0] ?? current;
  if (key === "ArrowRight") return available[(i + 1) % available.length];
  if (key === "ArrowLeft") return available[(i - 1 + available.length) % available.length];
  if (key === "Home") return available[0];
  if (key === "End") return available[available.length - 1];
  return current;
}

export type TabId = "overview" | "meaning" | "making" | "connections" | "sources";

export const TAB_ORDER: TabId[] = ["overview", "meaning", "making", "connections", "sources"];

/** Overview is always there; the others only when they have something to show. */
export function availableTabs(has: Record<Exclude<TabId, "overview">, boolean>): TabId[] {
  return TAB_ORDER.filter((t) => t === "overview" || has[t]);
}

/**
 * On narrow screens the panel sits below the tracklist, so picking a song brings it into view.
 * Smooth only for readers who have not asked for less motion.
 */
export function revealPanel(el: HTMLElement | null) {
  if (!el || typeof window.matchMedia !== "function") return;
  if (!window.matchMedia("(max-width: 1023px)").matches) return;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  el.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
}
