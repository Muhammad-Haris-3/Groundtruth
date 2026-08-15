# Groundtruth — M1 Specification

**Status:** In progress
**Committed:** 2026-08-16
**Predecessor:** [`Groundtruth_M0_Summary.md`](Groundtruth_M0_Summary.md)

---

## 1. The one question

> **Which wikis are in the study — decided entirely by rules fixed before any
> outcome exists, and committed before any outcome is downloaded?**

M1 produces one artefact that matters: a list of wikis, and for every wiki not on
it, the rule that removed it.

The list is worth something only because of *when* it is committed. Chosen after
seeing outcomes, a panel can be tuned until the answer appears, and no amount of
subsequent rigour undoes that. This is the last milestone that can be run
blind, so it is run blind.

## 2. Scope

### In scope

- Reconciling wiki identifiers between the two M0 sources
- Monthly new-registered-account counts per wiki from the Analytics API
- Applying inclusion rules I-1 to I-4 and exclusions E-1 to E-5 from
  [`PREREGISTRATION.md`](PREREGISTRATION.md), plus the F-2 and F-6 exclusions
  from [`FINDINGS.md`](FINDINGS.md)
- Emitting the included list, and an audit of every exclusion

### Explicitly out of scope

- Any download of `mediawiki_history`
- Any outcome, or any proxy for one
- Any inspection of editor behaviour beyond **account registration counts**

### Why registration counts are not an outcome

I-1 thresholds on how many accounts a wiki registers per month. That is the
**denominator** of every outcome, never a numerator: none of activation,
retention, edit volume or revert rate can be computed from it, because it says
nothing about what any account did.

Selecting on a pre-treatment denominator is legitimate and does not bias the
estimate. Selecting on anything an account *did* would not be, and is not done.

## 3. Tasks

### M1-T1 — Reconcile identifiers

Phabricator writes language codes (`fiu-vro`, `zh-min-nan`); configuration
writes database names (`fiu_vro`, `zh_min_nanwiki`); the Analytics API wants
project domains (`fiu-vro.wikipedia`). Hyphen against underscore, with and
without a `wiki` suffix.

Joining these without normalising drops precisely the hyphenated wikis, and does
so silently (F-7). Every wiki must round-trip between all three forms, and any
that does not must be reported rather than dropped.

### M1-T2 — Newcomer volume

For every wiki with a treatment date, retrieve monthly `new_registered_users`
across the full panel window. Cache to disk; fetch once.

A wiki the API does not know is not silently discarded — it is recorded as
`no_volume_data` and excluded under a named rule.

### M1-T3 — Apply the rules

In a fixed order, recording the **first** rule that excludes each wiki so the
audit is deterministic:

| Order | Rule | Source |
|---|---|---|
| 1 | E-2 English Wikipedia | Pre-registration §4 |
| 2 | E-1 The ten trial wikis | Pre-registration §4 |
| 3 | F-6 Enabled then disabled | Findings |
| 4 | F-2 Moved for community reasons (`sw`, `tum`), and pilot wikis | Findings |
| 5 | I-4 No usable treatment date | Pre-registration §4 |
| 6 | I-2 Fewer than 12 complete pre-treatment months in panel | Pre-registration §4 |
| 7 | I-3 Fewer than 6 complete post-treatment months in panel | Pre-registration §4 |
| 8 | I-1 Median monthly new accounts < 200 in the 12 months before treatment | Pre-registration §4 |

### M1-T4 — Report the panel

Emit `data/wiki_panel.csv` (included) and `data/wiki_exclusions.csv` (everything
else, with its rule), plus counts per rule and the distribution of treatment
cohorts among the included.

### M1-T5 — Sensitivity at the threshold

I-1 is pre-registered at 200 and pre-registered as arbitrary at the margin.
Report how many wikis the panel would contain at 100 and at 400 — the two values
R-5 will re-estimate at — so the answer's dependence on it is visible before any
estimate exists.

## 4. Acceptance criteria

| # | Criterion |
|---|---|
| B-1 | Every wiki with a treatment date appears exactly once, either included or excluded with a named rule |
| B-2 | No hyphenated wiki is lost to identifier mismatch; any that cannot be reconciled is reported |
| B-3 | The rule order is fixed and applied deterministically |
| B-4 | Included wikis have ≥2 distinct treatment cohorts, or staggered estimation is impossible |
| B-5 | The wiki list is committed before any `mediawiki_history` download |
| B-6 | Panel size at thresholds 100, 200 and 400 is reported |

B-4 is the real gate. Callaway–Sant'Anna needs variation in treatment timing; a
panel where every wiki was treated the same month cannot be estimated at all.

## 5. Kill criterion

If fewer than **20 wikis** survive, or if the survivors carry fewer than **three
distinct treatment cohorts**, the project stops and publishes why. A staggered
design over too few units with too little timing variation produces intervals
too wide to say anything, and reporting that honestly is better than reporting a
number nobody should act on.

## 6. What M1 must not become

- An outcome download, however exploratory
- A threshold chosen to produce a comfortable panel size. I-1 is 200 because
  §4 says 200
- A cleaned single table replacing M0's two sources. They stay separate

## 7. Estimated effort

One session. ~300 API calls, cached, and the rules are already written.
