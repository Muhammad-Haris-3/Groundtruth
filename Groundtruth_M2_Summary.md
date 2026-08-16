# Groundtruth — M2 Summary

**Completed:** 2026-08-16
**Specification:** [`Groundtruth_M2_Spec.md`](Groundtruth_M2_Spec.md)

---

## 1. The question M2 existed to answer

> Can the trial's four outcomes be rebuilt, per wiki-month, from the public
> dumps — to the definitions fixed in §5 of the pre-registration?

**Yes.** 2,046 wiki-months — 31 wikis × 66 months, with no gaps — covering
**2,903,070 registered accounts** and **5,105,176 newcomer edits**.

The project continues to M3.

## 2. What was built

| Artefact | Contents |
|---|---|
| `scripts/build_outcomes.py` | Streaming extraction, both partitioning schemes |
| `data/mediawiki_history_schema.json` | The 78-column order, verified against real rows |
| `data/outcomes.csv` | The panel: 2,046 wiki-months, no treatment column |
| `data/outcomes_mnwiki.csv` | The single-wiki validation case |

~25 GB of archives were streamed through and never written to disk.

## 3. The denominator was wrong, and C-6 caught it

The first extraction counted **3.4× the Analytics API's registrations** at the
median, and the ratio was not stable: **1.9× in 2021 against 11.9× in 2026.**

A denominator inflated by a factor that grows over time is the worst possible
defect for a design that reads changes over time. It would not have looked like
an error. It would have looked like a finding.

The cause is Wikimedia's unified login, which creates an account automatically
the first time an existing user visits another wiki. On `mnwiki` those are
**25,742 of 36,247** accounts in the panel window — registrations in the
database, established editors in fact, and precisely the people a newcomer
feature does not target.

Restricting to self-created accounts reproduces the API's figure:

| | mnwiki |
|---|---|
| Months matching exactly | **65 of 66** |
| Remaining month | off by one |
| Totals | 10,304 against 10,305 |

### Across all 31 wikis

| | |
|---|---|
| Wiki-months compared | 2,046 |
| Exact match | 1,312 (64.1%) |
| Off by one | 390 (19.1%) |
| Differing by more | 344 (16.8%) |
| **Largest single relative gap** | **9.0%** (`srwiki` 2025-10, 303 against 278) |
| **Aggregate** | **2,903,070 against 2,903,546 — 0.016%** |

Two pipelines sharing no code and no source, agreeing to a sixth of one per
thousand. The residual disagreement is concentrated in month-boundary cases and
grows with wiki size, which is what a timestamp cutoff difference looks like.

**C-6 passes.** The kill criterion is not met.

## 4. What the outcomes look like

Levels only. Nothing here is split by treatment status — the panel has no
treatment column.

| Outcome | p10 | median | p90 | Trial control |
|---|---|---|---|---|
| O-1 activation | 0.118 | **0.232** | 0.361 | 0.207 |
| O-2 retention | 0.026 | **0.056** | 0.108 | 0.029 |
| O-3 edits per account | 0.504 | **1.224** | 2.507 | 0.319 |
| O-4 revert rate | 0.078 | **0.204** | 0.368 | 0.267 |

O-1 and O-4 sit close to the trial's control values. **O-2 is about twice the
trial's and O-3 about four times it.**

This is the divergence §5 of the pre-registration recorded in advance as a
known risk: the dumps do not record which users were shown the feature, so these
are *reconstructions* of the trial's outcomes and not the trial's own series.
Different wikis, a different period, and a fifteen-day window that may be more
generous than the trial's are all sufficient to move a level.

It is recorded now, before any estimate exists, because it bears on M5: the
comparison is between **relative effects** (+16.6%), not levels, so a level
offset partly cancels — but only partly, and how much is a question for the
comparison rather than an answer to it.

## 5. Findings

### Registrations key on the subject, not the actor

On a `user`/`create` event both the `event_user_*` and `user_*` column families
are populated and identical on 297 of 300 sampled rows. On the other three
`event_user_*` is empty: accounts created by somebody else. Keying on the actor
would have credited those registrations to an administrator.

### The 78-column order was verified, not trusted

Derived from the wikitech schema, then checked against real rows — `mnwiki`
yields exactly 78 columns and every probed index holds what the schema claims.
A headerless TSV is read entirely on faith in column order, so a row of
unexpected width now aborts rather than being parsed by position.

### Both partitioning schemes were needed

Yearly files for 17 panel wikis, a single `all-time` file for the other 14. A
downloader knowing only one scheme returns nothing for half the study, and
returns it silently.

## 6. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| C-1 | 78 columns confirmed on every file; unexpected width fails loudly | ✅ Guard in `collect()` |
| C-2 | Both schemes handled; all 31 wikis produce rows | ✅ 31 wikis, 66 months each |
| C-3 | Every wiki-month carries its denominator | ✅ `accounts` on every row |
| C-4 | Rates absent, not zero, where the denominator is zero | ✅ No such cell arose |
| C-5 | No treatment column | ✅ |
| C-6 | Registration counts reconcile with the Analytics API | ✅ 0.016% in aggregate |
| C-7 | Peak disk far below 25 GB | ✅ Nothing but the result was written |

## 7. What was deliberately not done

- **The panel was not split by treatment.** Not once, not to check. The join is
  M3's first line
- **The definitional gap in O-2 and O-3 was not tuned away.** The fifteen-day
  window is what §5 fixed; moving it now to close a level difference against the
  benchmark is exactly the manoeuvre the pre-registration exists to prevent
- **The residual 0.016% was not chased.** It is a month-boundary artefact and
  reporting it is worth more than eliminating it

## 8. Carried into M3

| # | Item |
|---|---|
| 1 | Join treatment from `data/wiki_panel.csv`; drop each wiki's treatment month as partially treated |
| 2 | Callaway–Sant'Anna with not-yet-treated comparisons; multiplier bootstrap, 1,000 draws |
| 3 | Event study −12…+12 with **simultaneous** bands |
| 4 | Naive TWFE and the Goodman-Bacon decomposition beside it, never as the headline |
| 5 | Decide weighting before estimating — `ptwiki` at 9,542 accounts/month against `mlwiki` at 200 is a ~7× precision spread (carried from M1) |
| 6 | O-1 is primary; O-2 to O-4 carry Holm–Bonferroni correction |
