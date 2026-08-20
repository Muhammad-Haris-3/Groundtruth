"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const PAGES = [
  { href: "/", label: "Finding" },
  { href: "/method", label: "Method" },
  { href: "/tests", label: "Tests" },
  { href: "/data", label: "Data" },
  { href: "/about", label: "About" },
];

/** A client component only because it needs the current path to mark the active
 *  page. aria-current drives both the tick under the label and the screen
 *  reader announcement, so there is no second source of truth to keep in step. */
export default function NavLinks() {
  const pathname = usePathname();
  return (
    <nav aria-label="Sections">
      {PAGES.map(({ href, label }) => (
        <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>
          {label}
        </Link>
      ))}
    </nav>
  );
}
