# Groundtruth — M2 Specification

**Status:** In progress
**Committed:** 2026-08-16
**Predecessor:** [`Groundtruth_M1_Summary.md`](Groundtruth_M1_Summary.md)

---

## 1. The one question

> **Can the trial's four outcomes be rebuilt, per wiki-month, from the public
> dumps — to the definitions fixed in §5 of the pre-registration?**

M2 is the first milestone that touches outcome data. Everything that decides
*which* wikis and *when* they were treated is already committed, so nothing
downloaded here can change the panel.

## 2. Scope

### In scope

- Downloading `mediawiki_history` for the 31 panel wikis, one snapshot
- Computing O-1 to O-4 per wiki-month over 2021-01 … 2026-06
- Carrying the denominator for every cell

### Explicitly out of scope

- Any estimate, plot, or before/after comparison
- Any inspection of outcomes *by treatment status* — the panel is built blind
  to whether a wiki is treated in a given month, and treatment is joined in M3

### Why that last exclusion matters

Nothing in M2 needs to know which wiki-months are treated. Building the panel
without that column is what stops a specification being nudged once the
difference is visible, and it costs nothing: the join is one line in M3.

## 3. What the data is

Verified before writing any extraction code.

| | |
|---|---|
| Snapshot | `2026-07` (the last complete month is 2026-06) |
| Format | Bzip2 TSV, **no header row**, **78 columns** |
| Partitioning | Yearly for 17 of the panel wikis, a single `all-time` file for the other 14 |
| Total size | **≈ 25 GB compressed** |

The 78-column order is derived from the wikitech schema and then **checked
against real rows** — `mnwiki` yields exactly 78 columns and every probed index
holds what the schema claims. A TSV with no header is read entirely on trust in
column order, so the trust is established rather than assumed.

### Fields used

| Index | Field | Purpose |
|---|---|---|
| 2 | `event_entity` | `user` for registrations, `revision` for edits |
| 3 | `event_type` | `create` |
| 4 | `event_timestamp` | The 24-hour and 15-day windows |
| 24 | `event_user_creation_timestamp` | Cohort membership and account age at edit |
| 33 | `page_namespace` | Articles only (0) |
| 72 | `revision_is_identity_reverted` | "Constructive", as the trial defined it |
| 14 | `event_user_is_bot_by_historical` | E-4 |

## 4. Tasks

### M2-T1 — Stream, do not store

Download each file, decompress it in flight, keep only the rows that matter, and
never write the archive to disk.

25 GB of dumps reduce to a few hundred megabytes of newcomer rows. Storing the
raw files first would cost 25 GB of disk to produce the same result, and
`.gitignore` already refuses the directory (NFR-4).

### M2-T2 — Handle both partitioning schemes

Yearly files for the 17 larger wikis, `all-time` for the other 14. A downloader
that knows only one scheme silently produces an empty panel for half the study.

### M2-T3 — Establish which columns identify a registered account

For a `user`/`create` event, the created account may be described by the
`event_user_*` columns, the `user_*` columns, or both. This is resolved against
real rows before it is relied on, not inferred from the field names.

### M2-T4 — Compute the outcomes

Per wiki, per registration month, over accounts registered that month:

| # | Outcome | Definition |
|---|---|---|
| O-1 | Activation | Share with ≥1 non-reverted namespace-0 edit within 24 h of registration |
| O-2 | Constructive retention | Share with ≥1 non-reverted namespace-0 edit between 24 h and 15 days |
| O-3 | Edit volume | Mean non-reverted namespace-0 edits within 15 days |
| O-4 | Revert rate | Share of namespace-0 edits within 15 days that were reverted |

Bots excluded (E-4). Namespace 0 only (E-5).

The denominator of O-1 to O-3 is **accounts registered**, including those that
never edited — which is why registration events are read at all, rather than
inferring cohorts from editors.

### M2-T5 — Emit the panel

`data/outcomes.csv`: one row per wiki-month, every rate beside the count it was
computed from. **No treatment column.**

## 5. Acceptance criteria

| # | Criterion |
|---|---|
| C-1 | 78 columns confirmed on every file read; a file with a different width fails loudly rather than being parsed by position |
| C-2 | Both partitioning schemes handled; all 31 wikis produce rows |
| C-3 | Every wiki-month carries its denominator |
| C-4 | Rates are absent, not zero, where the denominator is zero |
| C-5 | The panel contains no treatment column |
| C-6 | Registration counts are within a reasonable factor of the Analytics API's independent figures for the same wiki-months |
| C-7 | Peak disk use stays far below the 25 GB the raw archives would need |

C-6 is the real check. Registration counts are already known from M1 through a
completely different pipeline; if the two disagree, the extraction is wrong and
the disagreement says so before any estimate is built on it.

## 6. Kill criterion

If reconstructed registration counts cannot be reconciled with the Analytics API
to within a stated tolerance, **M2 stops.** An outcome whose denominator cannot
be verified is not a measurement.

## 7. What M2 must not become

- A store of 25 GB of archives
- A panel with a treatment column
- An early look at whether the numbers move after treatment

## 8. Estimated effort

The download dominates and is measured in hours, not minutes. The extraction is
a single streaming pass per file.
