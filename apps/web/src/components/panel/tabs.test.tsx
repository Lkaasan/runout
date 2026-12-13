// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import type { Claim, Link } from "@/api/client";
import { ConnectionsTab } from "./ConnectionsTab";
import { MakingTab } from "./MakingTab";
import { MeaningTab } from "./MeaningTab";
import { OverviewTab } from "./OverviewTab";
import { SourcesTab } from "./SourcesTab";

afterEach(cleanup);

function claim(id: number, body: string, over: Partial<Claim> = {}): Claim {
  return {
    id,
    subject_type: "track",
    subject_id: 1,
    type: "fact",
    body,
    body_long: null,
    topic: "meaning",
    depth: "summary",
    author: null,
    confidence: null,
    sources: [],
    ...over,
  };
}

const source = (title: string, tier: "primary" | "secondary" | "tertiary") => ({
  title,
  url: `https://example.test/${title}`,
  publisher: null,
  author: null,
  published_at: null,
  kind: "press" as const,
  tier,
});

const headings = () => screen.queryAllByRole("heading").map((h) => h.textContent);

describe("OverviewTab", () => {
  it("shows background, then reception and legacy", () => {
    render(
      <OverviewTab
        about="album"
        claims={[
          claim(1, "Later covered.", { topic: "legacy" }),
          claim(2, "Announced in May.", { topic: "background" }),
          claim(3, "Well reviewed.", { topic: "reception" }),
          claim(4, "About loss.", { topic: "meaning" }),
        ]}
      />,
    );
    expect(headings()).toEqual(["Background", "Reception", "Legacy"]);
    expect(screen.queryByText("About loss.")).toBeNull();
  });
  it("says so when there is none", () => {
    render(<OverviewTab about="song" claims={[claim(1, "About loss.")]} />);
    expect(screen.getByText("No background reviewed for this song yet.")).toBeTruthy();
  });
});

describe("MeaningTab", () => {
  it("groups meaning claims by who is speaking, with deeper notes folded away", () => {
    render(
      <MeaningTab
        claims={[
          claim(1, "A documented fact."),
          claim(2, "In the band's words.", { type: "artist_intent" }),
          claim(3, "A deep detail.", { depth: "deep" }),
          claim(4, "Recorded in a barn.", { topic: "making" }),
        ]}
      />,
    );
    expect(headings()).toEqual(["In the artist's words", "Documented"]);
    expect(screen.getByText(/Deeper notes \(1\)/)).toBeTruthy();
    expect(screen.queryByText("Recorded in a barn.")).toBeNull();
  });
  it("credits interpretations to their author", () => {
    render(
      <MeaningTab claims={[claim(1, "A reading.", { type: "interpretation", author: "Critic" })]} />,
    );
    expect(screen.getByText("Critic")).toBeTruthy();
  });
  it("says so when there is none", () => {
    render(<MeaningTab claims={[claim(1, "Recorded.", { topic: "making" })]} />);
    expect(screen.getByText(/Nothing reviewed about its meaning/)).toBeTruthy();
  });
});

describe("MakingTab", () => {
  it("shows making claims and credits", () => {
    render(
      <MakingTab
        claims={[claim(1, "Recorded in a barn.", { topic: "making" }), claim(2, "About loss.")]}
        credits={[{ person: "Brian Humphries", person_slug: "brian-humphries", role: "engineer" }]}
      />,
    );
    expect(screen.getByText("Recorded in a barn.")).toBeTruthy();
    expect(screen.getByText("Brian Humphries")).toBeTruthy();
    expect(screen.queryByText("About loss.")).toBeNull();
  });
  it("links to the studio, the label and each person", () => {
    render(
      <MakingTab
        claims={[]}
        credits={[{ person: "Jim O'Rourke", person_slug: "jim-o-rourke", role: "producer" }]}
        studio={{ name: "The Barn", slug: "the-barn" }}
        label={{ name: "Drag City", slug: "drag-city" }}
      />,
    );
    const href = (name: string) => screen.getByRole("link", { name }).getAttribute("href");
    expect(href("The Barn")).toBe("/studio/the-barn");
    expect(href("Drag City")).toBe("/label/drag-city");
    expect(href("Jim O'Rourke")).toBe("/person/jim-o-rourke");
  });
  it("says so when there is nothing", () => {
    render(<MakingTab claims={[]} credits={[]} />);
    expect(screen.getByText(/Nothing reviewed about how this was made/)).toBeTruthy();
  });
});

describe("ConnectionsTab", () => {
  it("lists each link with its relation and claim", () => {
    const link = {
      relation: "samples",
      target_title: "Original Break",
      claim: claim(1, "The loop is lifted."),
    } as Link;
    render(<ConnectionsTab links={[link]} />);
    expect(screen.getByText("Samples")).toBeTruthy();
    expect(screen.getByText("Original Break")).toBeTruthy();
    expect(screen.getByText("The loop is lifted.")).toBeTruthy();
  });
  it("says so when there are none", () => {
    render(<ConnectionsTab links={[]} />);
    expect(screen.getByText("No connections reviewed yet.")).toBeTruthy();
  });
});

describe("SourcesTab", () => {
  it("lists each source with its tier and what it backs or disputes", () => {
    const interview = source("Interview", "primary");
    render(
      <SourcesTab
        claims={[
          claim(1, "One.", {
            sources: [{ source: interview, stance: "supports", excerpt: null, locator: null }],
          }),
          claim(2, "Two.", {
            sources: [{ source: interview, stance: "contradicts", excerpt: null, locator: null }],
          }),
        ]}
      />,
    );
    expect(screen.getAllByRole("link", { name: "Interview" })).toHaveLength(1);
    expect(screen.getByText(/primary · press/)).toBeTruthy();
    expect(screen.getByText("Backs 1 claim")).toBeTruthy();
    expect(screen.getByText("Disputes 1 claim")).toBeTruthy();
  });
  it("says so when there are none", () => {
    render(<SourcesTab claims={[claim(1, "Unsourced.")]} />);
    expect(screen.getByText("No sources to list yet.")).toBeTruthy();
  });
});
