# Groundtruth — Software Requirements Specification v1.0

**Status:** Baselined 2026-08-16
**Author:** Muhammad Haris Khokhar
**Companion documents:** [`PREREGISTRATION.md`](PREREGISTRATION.md) (authoritative
for every analysis rule), [`FINDINGS.md`](FINDINGS.md) (deviations and
discoveries, accumulating)

Where this document and `PREREGISTRATION.md` disagree about the analysis, the
pre-registration wins. It was committed first and cannot be amended; this one
can.

---

## 1. Introduction

### 1.1 Purpose

Groundtruth estimates the effect of a software feature on user behaviour using
only observational data, and then measures that estimate against a randomised
controlled trial of the same feature whose results are already published.

The deliverable is not the estimate. The deliverable is **the distance between
the estimate and the known answer**, and an account of why that distance is what
it is.

### 1.2 Scope

| In scope | Out of scope |
|---|---|
| English-language analysis of ~300 Wikipedia language editions | Editing Wikipedia in any way |
| The Add a Link newcomer feature, 2021–2026 | Any other Growth feature |
| Newcomer activation, retention, edit volume, revert rate | Article quality, reader behaviour, pageviews |
| A static published result | A live-updating service |
| Zero-cost infrastructure | Anything requiring payment |

### 1.3 Definitions

| Term | Meaning |
|---|---|
| **Add a Link** | A Wikimedia Growth feature suggesting links a newcomer can add to an article |
| **Newcomer** | An account, in its first 15 days after registration |
| **Activation** | A newcomer making a first non-reverted article edit within 24 hours |
| **Treatment** | `wgGELinkRecommendationsFrontendEnabled` being true for a wiki |
| **Trial** | The 2021 randomised experiment on ten wikis, whose results are the benchmark |
| **Round** | One of eighteen Phabricator-tracked deployment batches |
| **DiD** | Difference-in-differences |
| **ATT** | Average treatment effect on the treated |

### 1.4 The one sentence

> Wikimedia switched a newcomer feature on for different language editions at
> different times, and separately ran a randomised trial of it and published the
> answer. This estimates the effect from the switch-on dates alone, then checks
> the estimate against the trial.

---

## 2. Business context and problem statement

### 2.1 The problem this demonstrates

An analyst is asked *"did the thing we launched work?"* far more often than they
are handed an experiment. The launch already happened, to everyone, and the
before-and-after comparison is confounded by everything else that changed.

Methods exist for this. The difficulty is that **their credibility is normally
untestable**: nobody knows the true answer, so an estimate cannot be scored. The
analysis is trusted or not on presentation alone.

### 2.2 Why this case is different

Add a Link is one of the rare cases where both exist:

- a staggered rollout across ~300 independent units, and
- a published randomised trial measuring the same feature.

That makes the observational estimate **scoreable**. This is the design used to
validate observational methods in the econometrics literature (LaLonde 1986),
applied to a case where the data is free and public.

### 2.3 Why it is worth building

Recorded plainly because the honest answer is not "the world needs this
finding" — Wikimedia already knows the effect, having measured it properly.

The value is demonstrative: it shows an analyst can identify a natural
experiment, defend an identifying assumption, attack their own result, and be
judged against a known answer rather than believed.

---

## 3. Feasibility study

Every leg was verified before this document was baselined. Verification is
recorded in `FINDINGS.md`.

| Requirement | Verified | Result |
|---|---|---|
| Per-wiki treatment dates exist | Yes | 300 wikis, 20 dates, from config git history (F-6) |
| Treatment dates are independently checkable | Yes | Config and Phabricator agree, including on exceptions (F-7) |
| Outcome data is free and complete enough | Yes | `mediawiki_history` dumps carry `event_user_creation_timestamp`, `event_user_revision_count`, `page_namespace`, `revision_is_identity_reverted` |
| Outcome data is small enough to process locally | Yes | Per-wiki, per-year; 70–260 MB/year for mid-size wikis, ~1 GB for French |
| Enough units have usable volume | Yes | Sampled: `id` 3,873/mo, `uk` 1,957, `nl` 1,600, `ko` 1,499 — against `got` 1, `gd` 2 |
| A benchmark exists with published numbers | Yes | Trial results, four outcomes, n=130,179 |
| Total cost | Yes | Zero. No authentication is required for any source |

### 3.1 What feasibility work changed

Two beliefs held when the project was proposed did not survive:

1. **Deployment rounds are not the treatment.** Four of sixteen wikis in round 14
   never received the feature, because the model must pass evaluation first
   (F-3). The treatment variable comes from configuration, not from the rounds.
2. **Timing is not purely alphabetical.** Individual wikis were moved between
   rounds, and two of them for reasons that select on the outcome (F-2).

Both were found before any outcome data was downloaded.

---

## 4. SDLC methodology

Incremental, milestone-driven, with a written specification and a written
summary per milestone — the same structure as GridCast and Bellwether.

The ordering constraint specific to this project:

> **No outcome data may be downloaded until the treatment variable and the
> inclusion set are committed.**

This is not process for its own sake. Every decision about which wikis count
becomes unfalsifiable the moment it can be made with the answer visible. The git
history is the evidence that it was not.

### 4.1 Milestone gates

A milestone is complete when its acceptance criteria are met **and** its summary
is committed, including anything that failed.

---

## 5. Stakeholders and user characteristics

| Stakeholder | Interest | Consequence for the build |
|---|---|---|
| A hiring manager, ~30 seconds | Is there a result, and is it credible? | One headline number, above the fold, in plain English |
| A senior analyst, ~10 minutes | Is the identification defensible? | Event-study plot, pre-trend test, and the failed checks shown |
| A recruiter with no statistics | Does this person do real work? | A two-page memo with no jargon |
| The author | Can the claim be defended in an interview? | Every number traceable to a script and a commit |

The first and third are the majority and are served first. A result that is
correct and unreadable has failed.

---

## 6. Data specification

### 6.1 Sources

| # | Source | Contents | Access |
|---|---|---|---|
| DS-1 | `operations/mediawiki-config` git history | `wgGELinkRecommendationsFrontendEnabled` per wiki, per commit | Public clone, full (blobless does not finish) |
| DS-2 | Phabricator T304110 and round subtasks | Intended wiki lists, dates, documented exceptions | Public HTML |
| DS-3 | `mediawiki_history` dumps | Per-revision, per-user history | `dumps.wikimedia.org`, no auth |
| DS-4 | Wikimedia Analytics API | `new_registered_users` per wiki per month | REST, no auth |
| DS-5 | mediawiki.org trial analysis | The benchmark figures | Public page |

### 6.2 Fields required from DS-3

| Field | Used for |
|---|---|
| `event_user_creation_timestamp` | Defining the newcomer cohort |
| `event_timestamp` | The 24-hour and 15-day windows |
| `page_namespace` | Restricting to articles (namespace 0) |
| `revision_is_identity_reverted` | "Constructive", as the trial defined it |
| `event_user_is_bot_by_historical` | Excluding bots |
| `event_entity`, `event_type` | Selecting revision-create events |

### 6.3 Known data hazards

| # | Hazard | Handling |
|---|---|---|
| DH-1 | Author date ≠ committer date in DS-1, differing by up to two years | Committer date only; sorted by `%ct` (F-6) |
| DH-2 | DS-2 writes language codes (`fiu-vro`), DS-1 writes database names (`fiu_vro`) | Normalise hyphen/underscore and the `wiki` suffix before joining (F-7) |
| DH-3 | Seven wikis were enabled then disabled | Excluded; treatment must be absorbing (F-6) |
| DH-4 | Wikimedia suppresses small editor counts for privacy | Volume threshold I-1 removes the affected range |
| DH-5 | Dump snapshots differ; a wiki must not be mixed across snapshots | One snapshot for all wikis, named in the output |

---

## 7. Functional requirements

### 7.1 Treatment (M0)

| # | Requirement |
|---|---|
| FR-1 | Reconstruct the per-wiki feature flag map at every commit touching either config file |
| FR-2 | Emit a dated event per wiki for every change of state, by comparing consecutive maps rather than reading diffs |
| FR-3 | Use committer date, and sort by committer timestamp |
| FR-4 | Record wikis enabled and later disabled, distinctly |
| FR-5 | Extract the intended wiki list per deployment round from DS-2 independently |
| FR-6 | Report agreement and disagreement between FR-2 and FR-5, per wiki |

### 7.2 Panel (M1)

| # | Requirement |
|---|---|
| FR-7 | Retrieve monthly new-registered-account counts per candidate wiki from DS-4 |
| FR-8 | Apply inclusion rules I-1 to I-4 and exclusions E-1 to E-5 from the pre-registration, plus the F-2 and F-6 exclusions |
| FR-9 | Commit the resulting wiki list **before** any outcome download |
| FR-10 | State, per excluded wiki, which rule excluded it |

### 7.3 Outcomes (M2)

| # | Requirement |
|---|---|
| FR-11 | Download `mediawiki_history` only for wikis in the committed list |
| FR-12 | Compute O-1 to O-4 per wiki-month, to the pre-registered definitions |
| FR-13 | Stream rather than load; the panel must build within the memory of an ordinary laptop |
| FR-14 | Emit the panel with, for every cell, the denominator it was computed from |

### 7.4 Estimation (M3) and falsification (M4)

| # | Requirement |
|---|---|
| FR-15 | Callaway–Sant'Anna group-time ATT with not-yet-treated comparisons |
| FR-16 | Event study, −12 to +12 months, with simultaneous confidence bands |
| FR-17 | Naive two-way fixed effects, reported beside it and never as the headline |
| FR-18 | Goodman-Bacon decomposition of the TWFE estimate |
| FR-19 | Falsification tests R-1 to R-7, each published whatever it shows |
| FR-20 | If R-1 fails, publish the failure and **do not** publish a causal estimate |

### 7.5 Comparison and publication (M5)

| # | Requirement |
|---|---|
| FR-21 | Commit the final estimate before any file compares it to the trial |
| FR-22 | Present the comparison descriptively, with no test statistic on the difference |
| FR-23 | A two-page decision memo, no statistical vocabulary |
| FR-24 | A static site: no server, no cold start, no running cost |

---

## 8. Non-functional requirements

| # | Requirement | Rationale |
|---|---|---|
| NFR-1 | **Zero monetary cost, permanently** | A portfolio project that stops working when a trial expires demonstrates nothing |
| NFR-2 | The published page loads with no backend | Bellwether's cold start taught this; a reader who waits is a reader who left |
| NFR-3 | Every published number traceable to a script and a commit | The claim is credibility; an untraceable number spends it |
| NFR-4 | Outcome data is never committed | Large, re-downloadable, and it must be the scripts a reader trusts |
| NFR-5 | Re-runnable from a clean checkout, given the dumps | With the snapshot named, results must reproduce |
| NFR-6 | Sources are fetched politely and cached | These are free services run for other people's benefit |

---

## 9. Architecture

```
 mediawiki-config (git)  ─┐
                          ├─▶  treatment_dates.csv  ─┐
 Phabricator rounds      ─┘         (cross-checked)  │
                                                     ├─▶  panel.parquet ─▶ estimates ─▶ static site
 Analytics API  ─▶  newcomer volume  ─▶ wiki list  ──┤                          │
                                                     │                          ▼
 mediawiki_history dumps  ───────────────────────────┘                    falsification
```

| Layer | Choice | Why |
|---|---|---|
| Extraction | Python, standard library | No dependency needs to exist to read a git history |
| Panel | DuckDB over the TSV dumps | Streams; a laptop cannot hold these in memory |
| Estimation | Python, `differences` or `pyfixest` | Callaway–Sant'Anna without leaving the language |
| Publication | Static HTML on Vercel | NFR-1, NFR-2 |
| Orchestration | None | The events already happened; there is nothing to schedule |

The absence of a scheduler is a design decision, not an omission. A
retrospective question does not have a live component, and adding one would be
decoration.

---

## 10. Conceptual data model

```
wiki ──1:N── wiki_month ──── outcomes O-1..O-4, denominators
 │                              
 ├── treatment: first_enabled, later_disabled
 ├── round: intended round, source task
 └── eligibility: included / excluded + the rule that excluded it
```

The unit of analysis is `wiki_month`. `wiki` carries treatment and eligibility;
`wiki_month` carries outcomes and the denominator each was computed from.

---

## 11. Analysis plan

Fixed in [`PREREGISTRATION.md`](PREREGISTRATION.md) and not restated here. That
document is the authority for outcome definitions, the estimator, inference, the
falsification tests, the kill criterion, and the expected result.

This SRS may not change any of them.

---

## 12. Milestone plan

| # | Milestone | Question it answers | Gate |
|---|---|---|---|
| **M0** | Treatment | Can it be established precisely, and is the timing defensible? | ✅ Complete |
| **M1** | Panel | Which wikis are in, by rules fixed before outcomes? | Committed wiki list |
| **M2** | Outcomes | Can the trial's four outcomes be rebuilt from dumps? | Panel with denominators |
| **M3** | Estimation | What is the effect? | ATT and event study |
| **M4** | Falsification | Does it survive attack? | R-1 to R-7, published |
| **M5** | Comparison | How close is it, and why? | Memo and static site |

M4 can end the project. If R-1 fails, M5 publishes the failure instead of a
result.

---

## 13. Risks and mitigations

| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R-A | Parallel trends fail | High | Pre-registered as a kill criterion; publishing the failure is a defined outcome, not a loss |
| R-B | The estimate is indistinguishable from zero | Medium | Recorded in §7.3 of the pre-registration as a predicted, publishable result |
| R-C | Panel too small after exclusions | Medium | I-1 sensitivity at 100 and 400 pre-registered; measured volume suggests 40–60 wikis survive |
| R-D | Treatment dates wrong | **Critical** | Two independent sources reconciled per wiki (F-7); the author-date defect (F-6) is the proof this risk is real |
| R-E | Estimand mismatch read as failure | Medium | The direction is predicted in advance and published as the expected result |
| R-F | Dumps too large | Low | Per-wiki, per-year files; only included wikis downloaded |
| R-G | Presenting it incomprehensibly | High | Memo written for a non-technical reader; §5 puts that audience first |

R-D is rated critical because it is silent. A wrong date does not produce an
error; it produces a confident, wrong number.

---

## 14. Acceptance criteria

| # | Criterion |
|---|---|
| AC-1 | A reader can verify from git history that the pre-registration preceded any outcome data |
| AC-2 | Every wiki's treatment date is traceable to a commit in `mediawiki-config` |
| AC-3 | Every excluded wiki names the rule that excluded it |
| AC-4 | The event-study plot and the pre-trend test are published regardless of outcome |
| AC-5 | Naive TWFE is published beside the ATT, with the decomposition |
| AC-6 | The final estimate is committed before any file compares it to the trial |
| AC-7 | The site loads with no backend request |
| AC-8 | A reader with no statistics can state the finding after reading two pages |

---

## 15. Document control

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-08-16 | Baselined after M0 |

Amendments to this document are recorded here with a date and a reason.
Amendments to `PREREGISTRATION.md` are not permitted at all.
