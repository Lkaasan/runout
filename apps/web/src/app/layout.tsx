import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Album Deep-Dive",
  description: "A sourced reference for albums, artists and the music industry.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
