// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { availableTabs, nextTab, resolveTab, revealPanel } from "./panel";

const none = { meaning: false, making: false, connections: false, sources: false };

describe("resolveTab", () => {
  it("keeps a remembered tab that is on offer", () => {
    expect(resolveTab("making", ["overview", "making"], "meaning")).toBe("making");
  });
  it("falls back to the preferred tab, then the first", () => {
    expect(resolveTab("gone", ["overview", "meaning"], "meaning")).toBe("meaning");
    expect(resolveTab(null, ["overview"], "meaning")).toBe("overview");
    expect(resolveTab(null, [])).toBeNull();
  });
});

describe("nextTab", () => {
  const tabs = ["overview", "meaning", "sources"];
  it("moves with arrow keys and wraps", () => {
    expect(nextTab(tabs, "overview", "ArrowRight")).toBe("meaning");
    expect(nextTab(tabs, "sources", "ArrowRight")).toBe("overview");
    expect(nextTab(tabs, "overview", "ArrowLeft")).toBe("sources");
  });
  it("jumps with Home and End and ignores other keys", () => {
    expect(nextTab(tabs, "meaning", "Home")).toBe("overview");
    expect(nextTab(tabs, "meaning", "End")).toBe("sources");
    expect(nextTab(tabs, "meaning", "a")).toBe("meaning");
  });
});

describe("availableTabs", () => {
  it("always offers Overview", () => {
    expect(availableTabs(none)).toEqual(["overview"]);
  });
  it("adds tabs that have something, in a fixed order", () => {
    expect(availableTabs({ ...none, sources: true, meaning: true })).toEqual([
      "overview",
      "meaning",
      "sources",
    ]);
  });
});

describe("revealPanel", () => {
  afterEach(() => vi.unstubAllGlobals());

  function reveal(matching: string[]) {
    vi.stubGlobal("matchMedia", (q: string) => ({ matches: matching.some((m) => q.includes(m)) }));
    const scrollIntoView = vi.fn();
    revealPanel({ scrollIntoView } as unknown as HTMLElement);
    return scrollIntoView;
  }

  it("does nothing on wide screens", () => {
    expect(reveal([])).not.toHaveBeenCalled();
  });
  it("scrolls smoothly on narrow screens", () => {
    expect(reveal(["max-width"])).toHaveBeenCalledWith({ behavior: "smooth", block: "start" });
  });
  it("jumps without motion when asked to", () => {
    expect(reveal(["max-width", "reduce"])).toHaveBeenCalledWith({
      behavior: "auto",
      block: "start",
    });
  });
});
