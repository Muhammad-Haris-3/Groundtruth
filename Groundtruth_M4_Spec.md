# Groundtruth — M4 Specification

**Status:** In progress
**Committed:** 2026-08-16
**Predecessor:** [`Groundtruth_M3_Summary.md`](Groundtruth_M3_Summary.md)

---

## 1. The one question

> **Does the estimate survive being attacked — and is the full/R-8 disagreement
> contamination, or just a smaller sample?**

M3 produced two numbers that disagree. M4 decides whether either may be called
causal, and which explanation the disagreement has.

## 2. The kill criterion, restated

R-1 is not a robustness check. If the joint test that all pre-treatment leads
are zero rejects at α = 0.05, **no causal estimate is published.** The project
reports the failure, the event-study plot showing it, and stops.

Written in §8 of the pre-registration before any data existed, and repeated here
because the moment to honour it is the moment it would cost something.

## 3. The tests

| # | Test | Needs new data |
|---|---|---|
| R-1 | Pre-trends: joint test that leads −12…−2 are zero | no |
| R-2 | Placebo timing: all dates shifted back 18 months, pre-period only | no |
| R-3 | Placebo outcome: namespace-0 edits by accounts older than one year | **yes** |
| R-4 | Leave-one-cohort-out | no |
| R-5 | I-1 threshold at 100 and 400 | **yes** (100 adds 13 wikis) |
| R-6 | Alphabetical balance: pre-treatment characteristics against treatment timing | no |
| R-7 | Anticipation: leads −3…−1 tested separately | no |
| R-8 | Alphabetical subset — done in M3, carried here | no |

Each is run and published whatever it shows.

### R-3 in detail

Add a Link is offered to newcomers. It should not move the editing of accounts
that have been active for over a year. If it appears to, the design is picking
up something that happened to those wikis around the same time — and the
estimate on newcomers cannot be separated from it.

The outcome is a count of namespace-0 non-bot edits per wiki-month by accounts
more than 365 days old at the time of the edit. This requires a second pass over
the dumps, because M2 deliberately kept only rows within 15 days of registration.

### R-5 in detail

The pre-registered threshold is 200 accounts a month and was pre-registered as
arbitrary at the margin. At 100 the panel is 44 wikis, so 13 more must be
extracted. At 400 it is 19 — **below the M1 kill threshold of 20** — so that arm
is underpowered by construction rather than by result, and saying so is part of
reporting it.

## 4. The disagreement

M3's full panel and R-8 subset differ by a factor of 2.8, and only the full
panel excludes zero. Two explanations:

1. **Contamination.** The eleven non-alphabetical wikis were selected in a way
   related to their outcomes, and their inclusion manufactures the effect.
2. **Sample size.** Twenty wikis have wider intervals than thirty-one for that
   reason alone, and a real effect is simply less visible.

They are distinguished by estimating **the eleven excluded wikis on their own**.
Under (1) they should show a large effect; under (2) something near the subset's,
with wide intervals.

This is not one of the seven pre-registered tests. It is added here, and the
addition is recorded rather than presented as though it had always been planned.

## 5. Acceptance criteria

| # | Criterion |
|---|---|
| E-1 | R-1 run on both samples, with its test statistic and p-value stated |
| E-2 | All seven tests reported, including any that fail |
| E-3 | R-5's 400 arm reported with its underpowering stated, not quietly omitted |
| E-4 | The eleven excluded wikis estimated on their own |
| E-5 | If R-1 rejects, no causal estimate appears anywhere in the repository |
| E-6 | Re-running M2's extraction reproduces the committed outcomes exactly |

E-6 is free: R-3 requires a second pass over the same files, so the existing
outcomes are recomputed as a side effect. If they differ, something is
non-deterministic and every number so far is in question.

## 6. What M4 must not become

- A search for the sample on which the effect survives
- A reinterpretation of R-1 as advisory
- An argument that the disagreement is sample size, before the eleven wikis have
  been estimated

## 7. Estimated effort

The tests are minutes. The second extraction pass is hours.
