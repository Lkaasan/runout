// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import type { EntityPage } from "@/api/client";
import { EntityView } from "./EntityView";

afterEach(cleanup);

const album = {
  slug: "knock-knock",
  title: "Knock Knock",
  artist: "Smog",
  artist_slug: "smog",
  release_date: "1999-01-12",
  artwork_url: null,
};

describe("EntityView", () => {
  it("lists a person's records with what they did on each", () => {
    const person: EntityPage = {
      type: "person",
      slug: "jim-o-rourke",
      name: "Jim O'Rourke",
      albums: [{ album, roles: ["producer", "piano"], claim: null }],
      claims: [],
    };
    render(<EntityView entity={person} />);
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Jim O'Rourke");
    expect(screen.getByText("Person")).toBeTruthy();
    expect(screen.getByRole("link", { name: /Knock Knock/ }).getAttribute("href")).toBe(
      "/album/knock-knock",
    );
    expect(screen.getByText("producer; piano")).toBeTruthy();
  });

  it("says so when there are no records", () => {
    render(<EntityView entity={{ type: "label", slug: "l", name: "L", albums: [], claims: [] }} />);
    expect(screen.getByText("No albums yet.")).toBeTruthy();
  });
});
