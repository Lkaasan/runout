import Link from "next/link";
import type { AlbumDetail, Claim, EntityRef } from "@/api/client";
import { ClaimList } from "../ClaimList";

/** How it was made, and who did what. */
export function MakingTab({
  claims,
  credits,
  studio = null,
  label = null,
}: {
  claims: Claim[];
  credits: AlbumDetail["credits"];
  studio?: EntityRef | null;
  label?: EntityRef | null;
}) {
  const making = claims.filter((c) => c.topic === "making");
  const places = [
    { term: "Recorded at", ref: studio, path: "/studio" },
    { term: "Label", ref: label, path: "/label" },
  ].flatMap((p) => (p.ref ? [{ ...p, ref: p.ref }] : []));
  if (making.length === 0 && credits.length === 0 && places.length === 0) {
    return <p className="text-neutral-500">Nothing reviewed about how this was made yet.</p>;
  }
  return (
    <div className="space-y-10">
      {places.length > 0 && (
        <dl className="space-y-1 text-sm">
          {places.map((p) => (
            <div key={p.term} className="flex flex-col sm:flex-row sm:gap-3">
              <dt className="shrink-0 text-neutral-500 sm:w-44">{p.term}</dt>
              <dd>
                <Link href={`${p.path}/${p.ref.slug}`} className="underline hover:text-neutral-300">
                  {p.ref.name}
                </Link>
              </dd>
            </div>
          ))}
        </dl>
      )}
      {making.length > 0 && <ClaimList claims={making} />}
      {credits.length > 0 && (
        <section aria-label="Credits" className="space-y-3">
          <h3 className="text-xs uppercase tracking-widest text-neutral-500">Credits</h3>
          <dl className="space-y-1 text-sm">
            {credits.map((c, i) => (
              <div key={i} className="flex flex-col sm:flex-row sm:gap-3">
                <dt className="shrink-0 text-neutral-200 sm:w-44">
                  <Link href={`/person/${c.person_slug}`} className="underline hover:text-neutral-300">
                    {c.person}
                  </Link>
                </dt>
                <dd className="text-neutral-400">{c.role}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
    </div>
  );
}
