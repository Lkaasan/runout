import type { AlbumDetail, Claim } from "@/api/client";
import { ClaimList } from "../ClaimList";

const TOPICS: { topic: Claim["topic"]; title: string }[] = [
  { topic: "background", title: "Background" },
  { topic: "making", title: "Making" },
  { topic: "meaning", title: "Meaning" },
  { topic: "reception", title: "Reception" },
  { topic: "legacy", title: "Legacy" },
];

/** The album as a whole, grouped by topic, and who made it. */
export function AlbumTab({ album }: { album: AlbumDetail }) {
  if (album.claims.length === 0 && album.credits.length === 0) {
    return <p className="text-neutral-500">Nothing reviewed about this album yet.</p>;
  }
  const sections = TOPICS.map((t) => ({
    ...t,
    claims: album.claims.filter((c) => c.topic === t.topic),
  })).filter((s) => s.claims.length > 0);

  return (
    <div className="space-y-10">
      {sections.map((s) => (
        <section key={s.topic} aria-label={s.title} className="space-y-5">
          <h3 className="text-xs uppercase tracking-widest text-neutral-500">{s.title}</h3>
          <ClaimList claims={s.claims} />
        </section>
      ))}
      {album.credits.length > 0 && (
        <section aria-label="Credits" className="space-y-3">
          <h3 className="text-xs uppercase tracking-widest text-neutral-500">Credits</h3>
          <dl className="space-y-1 text-sm">
            {album.credits.map((c, i) => (
              <div key={i} className="flex gap-3">
                <dt className="w-44 shrink-0 text-neutral-200">{c.person}</dt>
                <dd className="text-neutral-400">{c.role}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
    </div>
  );
}
