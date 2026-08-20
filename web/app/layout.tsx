import type { Metadata } from "next";
import Link from "next/link";
import { Fraunces, Geist, Geist_Mono } from "next/font/google";

import NavLinks from "./NavLinks";
import ScrollRule from "./ScrollRule";
import ThemeToggle, { THEME_INIT } from "./ThemeToggle";
import "./globals.css";

// Three families, each doing one job. Fraunces sets the headlines and every
// figure large enough to be read as a figure — its optical-size axis is what
// keeps a 3.9rem headline and a 1.45rem stat from looking like the same font at
// two sizes. Geist carries the prose. Geist Mono carries the labels, the wiki
// codes and the table numerals, which need one width per digit so a column of
// them lines up.
const display = Fraunces({
  subsets: ["latin"],
  axes: ["SOFT", "WONK", "opsz"],
  display: "swap",
  variable: "--font-fraunces",
});

const body = Geist({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-geist",
});

const mono = Geist_Mono({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-geist-mono",
});

const FONT_VARS = [display.variable, body.variable, mono.variable].join(" ");

export const metadata: Metadata = {
  title: "Groundtruth — marking an estimate against a known answer",
  description:
    "An effect estimated from observational data, then checked against the randomised trial that already measured it. The careful analysis missed by 9.6 points; the contaminated one missed by 2.4.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // data-theme is rendered rather than left off: every colour in globals.css
    // is scoped to one of the two theme blocks, so an unset attribute would
    // serve an unstyled page to anyone without JavaScript. THEME_INIT upgrades
    // it from localStorage during parse, before the body paints, and
    // suppressHydrationWarning covers that one intended mismatch.
    //
    // data-scroll-behavior is required in Next 16: without it the framework no
    // longer neutralises `scroll-behavior: smooth` during route transitions, so
    // every nav click animates a scroll instead of jumping.
    <html
      lang="en"
      data-theme="light"
      data-scroll-behavior="smooth"
      className={FONT_VARS}
      suppressHydrationWarning
    >
      <body>
        {/* Inline and first in the body, so it runs while the rest of the
            document is still being parsed. next/script cannot do this: even
            beforeInteractive does not block the first paint. */}
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT }} />

        <header className="site-header">
          <div className="header-inner">
            <Link href="/" className="brand">
              <span className="brand-mark" aria-hidden="true" />
              Ground<em>truth</em>
            </Link>
            <NavLinks />
            <div className="header-tail">
              <span className="header-badge">31 wikis · 2021–2025</span>
              <ThemeToggle />
            </div>
          </div>
          <ScrollRule />
        </header>

        <main>{children}</main>

        <footer>
          <div className="footer-inner">
            <span>
              <a href="https://github.com/Muhammad-Haris-3/Groundtruth">Source</a> · Muhammad Haris
              Khokhar
            </span>
            <span>
              Every figure is read from a committed results file at build time. Static: no API, no
              database, nothing running — the events already happened.
            </span>
            <span className="mono">Pre-registered 2026 · marked against the trial</span>
          </div>
        </footer>
      </body>
    </html>
  );
}
