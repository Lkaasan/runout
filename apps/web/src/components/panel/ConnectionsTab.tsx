import type { Link } from "@/api/client";
import { ClaimCard } from "../ClaimCard";

const RELATION: Record<Link["relation"], string> = {
  samples: "Samples",
  influenced_by: "Influenced by",
  features: "Features",
  covers: "Covers",
  references: "References",
  released_by: "Released by",
  recorded_at: "Recorded at",
  produced_by: "Produced by",
  managed_by: "Managed by",
  signed_to: "Signed to",
};

/** What this record or song draws on and points to. */
export function ConnectionsTab({ links }: { links: Link[] }) {
  if (links.length === 0) {
    return <p className="text-neutral-500">No connections reviewed yet.</p>;
  }
  return (
    <ul className="space-y-8">
      {links.map((l, i) => (
        <li key={i} className="space-y-3">
          <div>
            <div className="text-xs uppercase tracking-widest text-neutral-500">
              {RELATION[l.relation]}
            </div>
            <div className="text-xl">{l.target_title ?? "An untitled recording"}</div>
          </div>
          {l.claim && <ClaimCard claim={l.claim} />}
        </li>
      ))}
    </ul>
  );
}
