import Link from "next/link";
import type { EntityPage } from "@/api/client";
import { AlbumCard } from "./AlbumCard";
import { ClaimCard } from "./ClaimCard";

const KIND: Record<string, string> = { label: "Label", studio: "Studio", person: "Person" };

/** A label, studio or person: the records they touch and what we know about them. */
export function EntityView({ entity }: { entity: EntityPage }) {
  return (
    <main className="mx-auto max-w-4xl px-6 py-12">
      <nav className="text-sm text-neutral-400">
        <Link href="/" className="hover:text-neutral-100">
          ← Home
        </Link>
      </nav>
      <p className="mt-8 text-xs uppercase tracking-widest text-neutral-500">{KIND[entity.type]}</p>
      <h1 className="mt-1 break-words text-4xl font-semibold tracking-tight">{entity.name}</h1>

      {entity.claims.length > 0 && (
        <section aria-label="About">
          <h2 className="mt-10 text-sm uppercase tracking-widest text-neutral-500">About</h2>
          <div className="mt-3 space-y-4">
            {entity.claims.map((c) => (
              <ClaimCard key={c.id} claim={c} />
            ))}
          </div>
        </section>
      )}

      <section aria-label="Albums">
        <h2 className="mt-10 text-sm uppercase tracking-widest text-neutral-500">Albums</h2>
        {entity.albums.length === 0 ? (
          <p className="mt-3 text-neutral-500">No albums yet.</p>
        ) : (
          <ul className="mt-3 space-y-6">
            {entity.albums.map(({ album, roles, claim }) => (
              <li key={album.slug} className="space-y-2">
                <AlbumCard album={album} />
                {roles.length > 0 && (
                  <p className="px-3 text-sm text-neutral-400">{roles.join("; ")}</p>
                )}
                {claim && <ClaimCard claim={claim} />}
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
