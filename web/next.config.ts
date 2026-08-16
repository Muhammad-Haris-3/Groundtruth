import type { NextConfig } from "next";

// Fully static. There is no API, no database and nothing to keep awake — the
// events this site reports on happened between 2021 and 2025 and will not
// change. Everything is read from committed JSON at build time.
const nextConfig: NextConfig = {
  reactStrictMode: true,
  output: "export",
  images: { unoptimized: true },
};

export default nextConfig;
