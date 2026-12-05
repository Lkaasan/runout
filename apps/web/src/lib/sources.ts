import type { Claim, ClaimSource } from "@/api/client";

export interface BibliographyEntry {
  source: ClaimSource["source"];
  /** Claims this source supports, and claims it disputes. */
  supports: Claim[];
  disputes: Claim[];
}

const TIER_ORDER = { primary: 0, secondary: 1, tertiary: 2 } as const;

/** Every source behind a set of claims, once each: primary first, then by title. */
export function bibliography(claims: Claim[]): BibliographyEntry[] {
  const entries = new Map<string, BibliographyEntry>();
  for (const claim of claims) {
    for (const { source, stance } of claim.sources) {
      const key = source.url ?? `${source.title}|${source.publisher ?? ""}`;
      let entry = entries.get(key);
      if (!entry) {
        entry = { source, supports: [], disputes: [] };
        entries.set(key, entry);
      }
      const list = stance === "contradicts" ? entry.disputes : entry.supports;
      if (!list.includes(claim)) list.push(claim);
    }
  }
  return [...entries.values()].sort(
    (a, b) =>
      TIER_ORDER[a.source.tier] - TIER_ORDER[b.source.tier] ||
      a.source.title.localeCompare(b.source.title),
  );
}
