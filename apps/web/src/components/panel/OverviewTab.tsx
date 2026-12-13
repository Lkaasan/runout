import type { Claim } from "@/api/client";
import { TopicSections } from "./TopicSections";

/**
 * The background, and how it was received and what it led to. Reception and legacy live here until
 * they have a tab of their own.
 */
export function OverviewTab({ claims, about }: { claims: Claim[]; about: "album" | "song" }) {
  const topics = ["background", "reception", "legacy"] as const;
  if (!claims.some((c) => (topics as readonly string[]).includes(c.topic))) {
    return <p className="text-neutral-500">No background reviewed for this {about} yet.</p>;
  }
  return <TopicSections claims={claims} topics={[...topics]} />;
}
