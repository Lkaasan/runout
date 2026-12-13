import { describe, expect, it } from "vitest";
import { appleMusicAlbumUrl, appleMusicTrackUrl } from "./listen";

describe("Apple Music links", () => {
  it("links an album, and a song within it", () => {
    expect(appleMusicAlbumUrl("100")).toBe("https://music.apple.com/album/100");
    expect(appleMusicTrackUrl("100", "101")).toBe("https://music.apple.com/album/100?i=101");
  });
  it("shows nothing for songs on an album with no ID", () => {
    expect(appleMusicTrackUrl(null, "101")).toBeNull();
  });
  it("gives nothing without an ID", () => {
    expect(appleMusicAlbumUrl(null)).toBeNull();
    expect(appleMusicTrackUrl("100", null)).toBeNull();
  });
});
