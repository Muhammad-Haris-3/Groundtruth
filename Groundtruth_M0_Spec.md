# Groundtruth — M0 Specification

**Status:** Complete. See [`Groundtruth_M0_Summary.md`](Groundtruth_M0_Summary.md).
**Committed:** 2026-08-16

---

## 1. The one question

> **Can it be established, for each wiki, that Add a Link was switched on — and
> on exactly which date — from a source that does not depend on the outcome?**

Everything else in this project is downstream of the answer. The estimator reads
one thing about each wiki: the month treatment began. If that month is wrong the
result is wrong, quietly, with no error and no symptom.

M0 exists because this is the assumption most likely to be false and cheapest to
test. It touches no outcome data at all.

## 2. Scope

### In scope

- Recovering the per-wiki state of `wgGELinkRecommendationsFrontendEnabled` over
  its whole history
- Recovering the intended wiki list and date of each deployment round from
  Phabricator, **independently**
- Reconciling the two, per wiki
- Establishing whether treatment timing is plausibly unrelated to newcomer
  behaviour

### Explicitly out of scope

- Any download of `mediawiki_history`
- Any computation of any outcome
- Any decision about which wikis enter the panel beyond those forced by what M0
  discovers

### Deliberate simplification

Neither source is cleaned into a tidy table. Both are kept as fetched, and their
disagreements are reported rather than resolved by preference. Two sources that
have been reconciled into agreement have stopped being two sources.

## 3. Tasks

### M0-T1 — Pre-registration, first and alone

Commit the analysis design before any data exists. The tree at that commit must
contain nothing else, so that the claim is checkable rather than asserted.

### M0-T2 — Round membership from Phabricator *(the independent source)*

Fetch the epic and every round subtask. Cache to disk; parse separately from
fetching. Extract the intended wiki list per round.

Committing the raw HTML is required: Phabricator pages accumulate comments, so a
parser can only be judged against the bytes it actually read.

### M0-T3 — Treatment dates from configuration *(the primary source)*

Reconstruct the feature-flag map at every commit touching either config file and
compare consecutive states.

The setting moved between files on 2023-05-20, so both histories must be read
and joined. Diffs must not be parsed: a reindent, a reorder or a bulk migration
changes lines without changing state, and reading hunks would report all three
as deployments.

### M0-T4 — Reconciliation *(the acceptance test)*

For the two rounds whose dates are stated explicitly in their tasks, compare the
wikis Phabricator lists against the wikis configuration enables on that date.

Agreement is not sufficient on its own. Every disagreement must be explained by
something already written down — a deferral, a failed model, a rename — or the
treatment variable is not trusted.

### M0-T5 — Exogeneity of timing

Establish what determined the order wikis were treated in, and search every
round page for wikis moved between rounds. Classify each move as administrative
or as selecting on something related to the outcome.

### M0-T6 — Record deviations

Anything M0 discovers that contradicts the pre-registration is recorded in
`FINDINGS.md`. The pre-registration is not edited.

## 4. Acceptance criteria

| # | Criterion |
|---|---|
| A-1 | The pre-registration commit contains no other file |
| A-2 | Every wiki ever enabled has a date traceable to a named commit |
| A-3 | Wikis enabled and later disabled are identified as such |
| A-4 | For at least two rounds, the two sources are compared per wiki and every disagreement has a documented cause |
| A-5 | The earliest recovered enable date is not before the flag existed |
| A-6 | Wikis moved between rounds for reasons relating to their community are identified and excluded |

A-5 is a sanity check that exists because it caught a real defect. Any pipeline
that can report a wiki as treated before the feature was built is misreading
something.

## 5. Kill criterion

If treatment dates cannot be established to the month for a substantial majority
of candidate wikis, **the project stops here.** No amount of care in the
estimator compensates for not knowing when treatment happened.

## 6. What M0 must not become

- A cleaned, merged, canonical wiki table. The disagreements are the evidence
- An outcome download, however small, however exploratory
- A decision about the panel. M1 applies the pre-registered rules; M0 only
  supplies what those rules will need
- An estimator. There is nothing to estimate until M2

## 7. Estimated effort

One session. The risk was never the volume of work; it was that the answer might
be no.
