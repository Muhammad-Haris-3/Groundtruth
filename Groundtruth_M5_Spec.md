# Groundtruth — M5 Specification

**Status:** In progress
**Committed:** 2026-08-17
**Predecessor:** [`Groundtruth_M4_Summary.md`](Groundtruth_M4_Summary.md)

---

## 1. The one question

> **How close did the observational estimate come to the randomised answer, and
> is the distance explained?**

## 2. The order was respected

§9 fixed it: the estimate is committed first, in a commit preceding any file
that references the trial's figures analytically.

| | |
|---|---|
| Estimate committed | `e71b6cc` (M3), `cb02699` (M4) |
| First analytical reference to the trial | this milestone |

The git history is the evidence, and it is checkable by anyone.

## 3. Scope

### In scope

- The descriptive comparison, on the primary outcome
- A two-page decision memo for a reader with no statistics
- A static published page, no backend

### Explicitly out of scope

- Any test statistic on the difference between the estimate and the trial (§9)
- Re-estimating anything. M3 and M4 are closed
- Presenting the full-panel figure as the finding

## 4. The comparison

Descriptive only. These are different estimands, on different wikis, over a
different period:

- the trial measured newcomers **given** the feature; this measures **every**
  newcomer on a treated wiki (§7.1)
- the trial ran on ten wikis in 2021; this runs on twenty to thirty-one wikis
  across 2021–2026
- the trial's outcomes are its own series; these are reconstructions (§5)

Percentage-point effects are converted to relative effects using the
**pre-treatment** base rate on treated wikis, because the trial reports relative
effects and a panel-average base would already contain whatever the treatment
did.

## 5. What the memo must do

| # | Requirement |
|---|---|
| M-1 | State the finding in its first three sentences |
| M-2 | Use no statistical vocabulary without defining it in the same sentence |
| M-3 | Lead with the null, not the full-panel figure |
| M-4 | Keep dilution (§7.1) and contamination (M4 §4) distinct — they are different explanations and one was predicted while the other was found |
| M-5 | Say plainly that the closest match came from the analysis that should not be believed |

M-5 is the point of the project. A memo that buries it has failed.

## 6. Acceptance criteria

| # | Criterion |
|---|---|
| F-1 | The comparison is descriptive, with no p-value on the difference |
| F-2 | Relative effects use pre-treatment base rates, stated |
| F-3 | The memo's headline is the null result |
| F-4 | The page loads with no backend request |
| F-5 | Every figure on the page traces to a committed results file |

## 7. What M5 must not become

- A rescue of the full-panel estimate because it matches
- A claim that the method was validated
- A page whose headline is the number that agrees with the trial
