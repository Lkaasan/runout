import type { Claim } from "@/api/client";
import { bibliography } from "@/lib/sources";

/** The bibliography: every source behind what is shown, and what each one backs or disputes. */
export function SourcesTab({ claims }: { claims: Claim[] }) {
  const entries = bibliography(claims);
  if (entries.length === 0) {
    return <p className="text-neutral-500">No sources to list yet.</p>;
  }
  return (
    <ol className="space-y-6">
      {entries.map(({ source, supports, disputes }, i) => (
        <li key={i} className="space-y-1">
          <div className="text-lg leading-snug">
            {source.url ? (
              <a href={source.url} className="break-words underline hover:text-neutral-300">
                {source.title}
              </a>
            ) : (
              source.title
            )}
          </div>
          <div className="text-sm text-neutral-500">
            {[source.tier, source.kind.replace("_", " "), source.publisher, source.author]
              .filter(Boolean)
              .join(" · ")}
          </div>
          <ClaimRefs title="Backs" claims={supports} />
          <ClaimRefs title="Disputes" claims={disputes} tone="text-red-400" />
        </li>
      ))}
    </ol>
  );
}

function ClaimRefs({
  title,
  claims,
  tone = "text-neutral-400",
}: {
  title: string;
  claims: Claim[];
  tone?: string;
}) {
  if (claims.length === 0) return null;
  return (
    <details>
      <summary className={`cursor-pointer text-sm ${tone}`}>
        {title} {claims.length === 1 ? "1 claim" : `${claims.length} claims`}
      </summary>
      <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-neutral-300">
        {claims.map((c) => (
          <li key={c.id}>{c.body}</li>
        ))}
      </ul>
    </details>
  );
}
