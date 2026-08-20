"use client";

import { useEffect } from "react";

/**
 * The ruled strip under the header, filling as the page is read.
 *
 * It writes one custom property on the root and lets CSS do the drawing, so
 * there is no React state and no re-render per scroll event — the handler is
 * rAF-coalesced, which is the difference between one style write per frame and
 * one per event on a trackpad.
 *
 * Without JavaScript the strip renders as plain ticks at zero fill, which is a
 * legitimate resting state rather than a broken control. That matters here:
 * this site is a static export and everything else on it works with scripting
 * off.
 */
export default function ScrollRule() {
  useEffect(() => {
    let frame = 0;

    const write = () => {
      frame = 0;
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      // A page shorter than the viewport has nothing to measure; leave it empty
      // rather than reporting it fully read.
      const read = scrollable > 0 ? Math.min(1, Math.max(0, window.scrollY / scrollable)) : 0;
      document.documentElement.style.setProperty("--progress", read.toFixed(4));
    };

    const schedule = () => {
      if (frame === 0) frame = requestAnimationFrame(write);
    };

    write();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    return () => {
      if (frame !== 0) cancelAnimationFrame(frame);
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
    };
  }, []);

  return <div className="measure-strip" aria-hidden="true" />;
}
