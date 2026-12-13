import { describe, expect, it } from "vitest";
import { availableTabs, nextTab, resolveTab } from "./panel";

describe("resolveTab", () => {
  it("keeps a remembered tab that still exists", () => {
    expect(resolveTab("album", ["meaning", "album"])).toBe("album");
  });
  it("falls back to the first tab", () => {
    expect(resolveTab("gone", ["meaning", "album"])).toBe("meaning");
    expect(resolveTab(null, ["album"])).toBe("album");
    expect(resolveTab(null, [])).toBeNull();
  });
  it("forgets tabs from an older layout", () => {
    expect(resolveTab("now", availableTabs(true))).toBe("meaning");
  });
});

describe("nextTab", () => {
  const tabs = ["meaning", "making", "album"];
  it("moves with arrow keys and wraps", () => {
    expect(nextTab(tabs, "meaning", "ArrowRight")).toBe("making");
    expect(nextTab(tabs, "album", "ArrowRight")).toBe("meaning");
    expect(nextTab(tabs, "meaning", "ArrowLeft")).toBe("album");
  });
  it("jumps with Home and End and ignores other keys", () => {
    expect(nextTab(tabs, "making", "Home")).toBe("meaning");
    expect(nextTab(tabs, "making", "End")).toBe("album");
    expect(nextTab(tabs, "making", "a")).toBe("making");
  });
});

describe("availableTabs", () => {
  it("offers only the Album tab when no song is selected", () => {
    expect(availableTabs(false)).toEqual(["album"]);
  });
  it("offers Meaning and Album for a song", () => {
    expect(availableTabs(true)).toEqual(["meaning", "album"]);
  });
});
