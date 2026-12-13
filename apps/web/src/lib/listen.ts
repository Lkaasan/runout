/** Outbound "listen elsewhere" addresses, built from the Apple Music IDs in the seed files. */

const BASE = "https://music.apple.com";

/** Apple redirects an address without a country code to the visitor's storefront. */
export function appleMusicAlbumUrl(albumId: string | null): string | null {
  return albumId ? `${BASE}/album/${encodeURIComponent(albumId)}` : null;
}

export function appleMusicTrackUrl(albumId: string | null, trackId: string | null): string | null {
  const album = appleMusicAlbumUrl(albumId);
  return album && trackId ? `${album}?i=${encodeURIComponent(trackId)}` : null;
}
