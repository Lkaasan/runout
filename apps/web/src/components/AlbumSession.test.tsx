// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import type { AlbumDetail, Claim, TrackDetail } from "@/api/client";
import { AlbumSession } from "./AlbumSession";

beforeEach(() => {
  try {
    localStorage.clear();
  } catch {
    // jsdom without storage: the panel copes.
  }
});
afterEach(cleanup);

function claim(id: number, body: string, topic: Claim["topic"]): Claim {
  return {
    id,
    subject_type: "track",
    subject_id: 1,
    type: "fact",
    body,
    body_long: null,
    topic,
    depth: "summary",
    author: null,
    confidence: null,
    sources: [],
  };
}

const album = {
  slug: "x",
  title: "Knock Knock",
  artist: "Smog",
  artist_slug: "smog",
  release_date: "1999-01-12",
  artwork_url: null,
  apple_music_id: null,
  tracks: [
    { number: 1, disc: 1, title: "Held", duration_ms: 242_000, apple_music_id: null },
    { number: 2, disc: 1, title: "River Guard", duration_ms: 382_000, apple_music_id: null },
  ],
  credits: [{ person: "Jim O'Rourke", person_slug: "jim-o-rourke", role: "producer" }],
  claims: [claim(100, "Announced in the autumn.", "background")],
  links: [],
} as unknown as AlbumDetail;

const details = [
  { number: 1, claims: [claim(1, "Held was the first single.", "background")], credits: [], links: [] },
  {
    number: 2,
    claims: [
      claim(2, "River Guard is about a prison guard.", "meaning"),
      claim(3, "Piano and slide guitar.", "making"),
    ],
    credits: [],
    links: [],
  },
] as unknown as TrackDetail[];

const tabNames = () => screen.getAllByRole("tab").map((t) => t.textContent);
const pick = (name: RegExp) => fireEvent.click(screen.getByRole("button", { name }));
const openTab = (name: string) => fireEvent.click(screen.getByRole("tab", { name }));
const selected = (name: string) => screen.getByRole("tab", { name, selected: true });

describe("AlbumSession", () => {
  it("opens on the album overview with the tracklist beside it", () => {
    render(<AlbumSession album={album} details={details} />);
    expect(screen.getByText("Announced in the autumn.")).toBeTruthy();
    expect(selected("Overview")).toBeTruthy();
    expect(tabNames()).toEqual(["Overview", "Making"]);
    expect(screen.getAllByRole("listitem")).toHaveLength(2);
  });

  it("opens a song on its meaning, offering only tabs with something in them", () => {
    render(<AlbumSession album={album} details={details} />);
    pick(/River Guard/);
    expect(selected("Meaning")).toBeTruthy();
    expect(screen.getByText("River Guard is about a prison guard.")).toBeTruthy();
    expect(tabNames()).toEqual(["Overview", "Meaning", "Making"]);
    expect(screen.getByRole("button", { name: /River Guard/ }).getAttribute("aria-current")).toBe(
      "true",
    );
  });

  it("falls back to Overview for a song with no meaning notes", () => {
    render(<AlbumSession album={album} details={details} />);
    pick(/Held/);
    expect(selected("Overview")).toBeTruthy();
    expect(screen.getByText("Held was the first single.")).toBeTruthy();
    expect(tabNames()).toEqual(["Overview"]);
  });

  it("keeps the chosen tab from one song to the next", () => {
    render(<AlbumSession album={album} details={details} />);
    pick(/River Guard/);
    openTab("Making");
    pick(/Held/);
    pick(/River Guard/);
    expect(selected("Making")).toBeTruthy();
    expect(screen.getByText("Piano and slide guitar.")).toBeTruthy();
  });

  it("returns to the whole album from the song, and from the album title", () => {
    render(<AlbumSession album={album} details={details} />);
    pick(/Held/);
    pick(/^Whole album$/);
    expect(screen.getByText("Announced in the autumn.")).toBeTruthy();

    pick(/River Guard/);
    pick(/^Knock Knock$/);
    expect(selected("Overview")).toBeTruthy();
    expect(screen.getByText("Announced in the autumn.")).toBeTruthy();
  });

  it("opens on a song named in the address", () => {
    render(<AlbumSession album={album} details={details} initialTrackId="1-2" />);
    expect(screen.getByText("River Guard is about a prison guard.")).toBeTruthy();
  });

  it("says when a song failed to load", () => {
    render(<AlbumSession album={album} details={[null, details[1]]} initialTrackId="1-1" />);
    expect(screen.getByText(/could not be loaded/)).toBeTruthy();
  });

  it("links the artist name to the artist page", () => {
    render(<AlbumSession album={album} details={details} />);
    expect(screen.getByRole("link", { name: "Smog" }).getAttribute("href")).toBe("/artist/smog");
  });

  it("links the label beside the year when there is one", () => {
    const signed = { ...album, label: { name: "Drag City", slug: "drag-city" } };
    render(<AlbumSession album={signed} details={details} />);
    expect(screen.getByRole("link", { name: "Drag City" }).getAttribute("href")).toBe(
      "/label/drag-city",
    );
  });

  it("shows how many notes each song has", () => {
    render(<AlbumSession album={album} details={details} />);
    const row = screen.getByRole("button", { name: /River Guard/ });
    expect(within(row).getByTitle("2 notes about this song")).toBeTruthy();
  });

  it("links out to Apple Music for the album and each song that has an ID", () => {
    const linked = {
      ...album,
      apple_music_id: "100",
      tracks: [{ ...album.tracks[0], apple_music_id: "101" }, album.tracks[1]],
    };
    render(<AlbumSession album={linked} details={details} />);
    expect(screen.getByRole("link", { name: "Listen on Apple Music" }).getAttribute("href")).toBe(
      "https://music.apple.com/album/100",
    );
    expect(
      screen.getByRole("link", { name: "Listen to Held on Apple Music" }).getAttribute("href"),
    ).toBe("https://music.apple.com/album/100?i=101");
    expect(screen.queryByRole("link", { name: "Listen to River Guard on Apple Music" })).toBeNull();
  });

  it("shows no listening link without an Apple Music ID", () => {
    render(<AlbumSession album={album} details={details} />);
    expect(screen.queryByRole("link", { name: /Apple Music/ })).toBeNull();
  });
});
