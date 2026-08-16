import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";

export const metadata: Metadata = {
  title: "Groundtruth — marking an estimate against a known answer",
  description:
    "An effect estimated from observational data, then checked against the randomised trial that already measured it. The careful analysis missed by 9.6 points; the contaminated one missed by 2.4.",
};

const PAGES = [
  { href: "/", label: "Finding" },
  { href: "/method", label: "Method" },
  { href: "/tests", label: "Tests" },
  { href: "/data", label: "Data" },
  { href: "/about", label: "About" },
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <main>
          <nav className="crumbs">
            <Link href="/" className="brand">
              Groundtruth
            </Link>
            {PAGES.map((page) => (
              <Link key={page.href} href={page.href}>
                {page.label}
              </Link>
            ))}
          </nav>

          {children}

          <footer>
            <span>
              <a href="https://github.com/Muhammad-Haris-3/Groundtruth">Source</a> · Muhammad Haris
              Khokhar
            </span>
            <span>
              Static. No API, no database, nothing running — the events already happened.
            </span>
          </footer>
        </main>
      </body>
    </html>
  );
}
