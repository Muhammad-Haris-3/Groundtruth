// Everything the site shows, read from the committed result files at build time.
//
// Not fetched. There is no API and no database, because the events reported on
// here happened between 2021 and 2025 and will not change. Every figure on
// every page traces to a file in results/ or data/ that is in git, which is
// acceptance criterion F-5 and also the reason this site cannot go stale or
// go down.

import { readFileSync } from "node:fs";
import path from "node:path";

const ROOT = path.join(process.cwd(), "..");

function json<T>(relative: string): T {
  return JSON.parse(readFileSync(path.join(ROOT, relative), "utf8")) as T;
}

function csv(relative: string): Record<string, string>[] {
  const text = readFileSync(path.join(ROOT, relative), "utf8").trim();
  const [head, ...rows] = text.split(/\r?\n/);
  const keys = head.split(",");
  return rows.map((line) => {
    const cells = line.split(",");
    return Object.fromEntries(keys.map((k, i) => [k, cells[i] ?? ""]));
  });
}

export type Estimate = {
  outcome: string;
  att: number;
  ci_lo: number;
  ci_hi: number;
  n_cells: number;
  n_wikis: number;
  event_study: { rel: number; att: number; se: number; lo: number; hi: number }[];
};

type Sample = {
  wikis: number;
  outcomes: Record<string, Estimate>;
  twfe: Record<string, { coef: number; se: number; ci_lo: number; ci_hi: number; p: number }>;
  bacon: Record<
    string,
    { clean_weight: number; forbidden_weight: number; clean_estimate: number; forbidden_estimate: number }
  >;
};

export const estimates = json<{
  panel_rows: number;
  wikis: number;
  dropped_treatment_months: number;
  bootstrap_draws: number;
  seed: number;
  samples: Record<string, Sample>;
}>("results/estimates.json");

export const falsification = json<{
  draws: number;
  seed: number;
  samples: Record<
    string,
    {
      wikis: number;
      R1_pretrends: { wald: number; p_value: number; rejects_at_05: boolean; leads: number[] };
      R2_placebo_timing: { att?: number; ci_lo?: number; ci_hi?: number; excludes_zero?: boolean; error?: string };
      R4_leave_one_out: { dropped_cohort: number; wikis_dropped: number; att: number }[];
      R7_anticipation: { wald: number; p_value: number; rejects_at_05: boolean };
      R6_balance?: Record<string, { slope_per_month: number; p_value: number; significant_at_05: boolean }>;
      att: { att: number; ci_lo: number; ci_hi: number };
    }
  >;
}>("results/falsification.json");

export const falsificationR3R5 = json<{
  R3_placebo_outcome: Record<string, Record<string, { att: number; ci_lo: number; ci_hi: number; excludes_zero: boolean }>>;
  R5_threshold: Record<
    string,
    Record<string, { att: number; ci_lo: number; ci_hi: number; excludes_zero: boolean; wikis: number; cohorts: number }>
  >;
}>("results/falsification_r3_r5.json");

export const comparison = json<{
  trial: { effect_pp: number; relative_pct: number; control: number };
  estimates: {
    sample: string;
    att_pp: number;
    ci_lo_pp: number;
    ci_hi_pp: number;
    base_rate: number;
    relative_pct: number;
    excludes_zero: boolean;
  }[];
  note: string;
}>("results/comparison.json");

export const panel = csv("data/wiki_panel.csv");
export const exclusions = csv("data/wiki_exclusions.csv");
export const outcomes = csv("data/outcomes.csv");

// FINDINGS F-8. The eleven whose treatment month was not set by the alphabet.
export const NON_ALPHABETICAL = new Set([
  "cawiki", "hewiki", "hiwiki", "kowiki", "nowiki", "ptwiki",
  "simplewiki", "svwiki", "ukwiki", "jawiki", "zhwiki",
]);

export const PRIMARY = "o1_activation";

export function pp(value: number, digits = 2): string {
  return `${value >= 0 ? "+" : "−"}${Math.abs(value * 100).toFixed(digits)}`;
}

export function pct(value: number, digits = 1): string {
  return `${value >= 0 ? "+" : "−"}${Math.abs(value).toFixed(digits)}%`;
}

export function cohortsOf(rows: Record<string, string>[]): Map<string, string[]> {
  const map = new Map<string, string[]>();
  for (const row of rows) {
    const key = row.treatment_month;
    map.set(key, [...(map.get(key) ?? []), row.wiki.replace(/wiki$/, "")]);
  }
  return new Map([...map.entries()].sort());
}
