import type { AlbumDetail, Claim } from "@/api/client";
import { ClaimList } from "../ClaimList";

/** How it was made, and who did what. */
export function MakingTab({
  claims,
  credits,
}: {
  claims: Claim[];
  credits: AlbumDetail["credits"];
}) {
  const making = claims.filter((c) => c.topic === "making");
  if (making.length === 0 && credits.length === 0) {
    return <p className="text-neutral-500">Nothing reviewed about how this was made yet.</p>;
  }
  return (
    <div className="space-y-10">
      {making.length > 0 && <ClaimList claims={making} />}
      {credits.length > 0 && (
        <section aria-label="Credits" className="space-y-3">
          <h3 className="text-xs uppercase tracking-widest text-neutral-500">Credits</h3>
          <dl className="space-y-1 text-sm">
            {credits.map((c, i) => (
              <div key={i} className="flex flex-col sm:flex-row sm:gap-3">
                <dt className="shrink-0 text-neutral-200 sm:w-44">{c.person}</dt>
                <dd className="text-neutral-400">{c.role}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
    </div>
  );
}
