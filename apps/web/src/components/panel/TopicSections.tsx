import type { Claim } from "@/api/client";
import { ClaimList } from "../ClaimList";

const TITLES: Record<Claim["topic"], string> = {
  background: "Background",
  making: "Making",
  meaning: "Meaning",
  reception: "Reception",
  legacy: "Legacy",
};

/** Claims under a heading per topic, in the order asked for; empty topics are left out. */
export function TopicSections({ claims, topics }: { claims: Claim[]; topics: Claim["topic"][] }) {
  return (
    <div className="space-y-10">
      {topics.map((topic) => {
        const mine = claims.filter((c) => c.topic === topic);
        if (mine.length === 0) return null;
        return (
          <section key={topic} aria-label={TITLES[topic]} className="space-y-5">
            <h3 className="text-xs uppercase tracking-widest text-neutral-500">{TITLES[topic]}</h3>
            <ClaimList claims={mine} />
          </section>
        );
      })}
    </div>
  );
}
