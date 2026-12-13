import { describe, expect, it } from "vitest";
import type { Claim } from "@/api/client";
import { bibliography } from "./sources";

const from = (title: string, tier: string, stance = "supports") => ({
  source: { title, url: `u/${title}`, publisher: null, tier },
  stance,
});

const claims = [
  { id: 1, sources: [from("Wiki", "tertiary"), from("Interview", "primary")] },
  { id: 2, sources: [from("Wiki", "tertiary", "contradicts"), from("Another", "primary")] },
] as unknown as Claim[];

describe("bibliography", () => {
  it("lists each source once, primary first then by title", () => {
    expect(bibliography(claims).map((e) => e.source.title)).toEqual([
      "Another",
      "Interview",
      "Wiki",
    ]);
  });
  it("separates the claims a source backs from those it disputes", () => {
    const wiki = bibliography(claims)[2];
    expect(wiki.supports.map((c) => c.id)).toEqual([1]);
    expect(wiki.disputes.map((c) => c.id)).toEqual([2]);
  });
});
