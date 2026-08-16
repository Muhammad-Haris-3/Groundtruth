# Groundtruth — M5 Summary

**Completed:** 2026-08-17
**Specification:** [`Groundtruth_M5_Spec.md`](Groundtruth_M5_Spec.md)

---

## 1. The question M5 existed to answer

> How close did the observational estimate come to the randomised answer, and is
> the distance explained?

**The careful estimate missed by 9.6 points. The contaminated one missed by 2.4.**

That inversion is the finding of the whole project.

## 2. The comparison

Activation. Relative effects use the **pre-treatment** rate on treated wikis,
because a panel-wide average already contains whatever the treatment did.

| Analysis | Effect | Base | Relative | |
|---|---|---|---|---|
| **Randomised trial** (10 wikis) | +3.50 pp | 0.207 | **+16.9%** | the truth |
| Full panel (31 wikis) | +4.38 pp | 0.227 | **+19.3%** | contaminated |
| Naive two-way fixed effects | +2.29 pp | 0.227 | +10.1% | 43% forbidden comparisons |
| **Alphabetically-timed** (20 wikis) | +1.55 pp | 0.212 | **+7.3%** | includes zero |

| | Gap to the trial |
|---|---|
| Contaminated estimate | **2.4 points** |
| Defensible estimate | **9.6 points** |

Descriptive only. §9 forbids a test on the difference, and none is applied:
different estimands, different wikis, different period.

## 3. The pre-registration called this

§7.2, written before any data existed:

> If the estimate instead matches the experiment closely, that is *surprising*
> and is to be treated with suspicion rather than relief.

That is precisely what happened, and to the estimate M4 had already shown was
contaminated. Without that sentence on record, +19.3% against +16.9% is a
validated method. With it, the match is evidence of a problem.

This is the single most useful line in the project, and it cost nothing to write.

## 4. Two reasons the honest number is smaller, kept apart

The memo devotes a section to this because it is the easiest thing to get wrong.

| | Status |
|---|---|
| **Dilution** — the trial measured newcomers *shown* the feature; this measures everyone who registered | **Predicted in advance** (§7.1) |
| **Contamination** — eleven wikis whose timing was chosen inflate the full panel | **Found afterwards** (M4 §4) |

Dilution explains why an honest estimate sits *below* the trial. Contamination
explains why the dishonest one does not. Collapsing them into "smaller because of
dilution" would make the contaminated figure look reasonable, and it is not.

## 5. Deliverables

| Artefact | |
|---|---|
| `scripts/compare.py` | The comparison, run once |
| `results/comparison.json` | Its output |
| [`DECISION_MEMO.md`](DECISION_MEMO.md) | Two pages, no statistics required |
| `site/index.html` | Static page, 11 KB, no backend |

The page makes **no external request of any kind** — no CDN, no font, no image,
no API. It is not merely cheap to run; there is nothing to run. The events
already happened, so there is no scheduler, no server, and no cold start. That
is the design consequence of the finding, not a cost saving bolted on.

## 6. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| F-1 | Descriptive, no p-value on the difference | ✅ |
| F-2 | Relative effects use pre-treatment base rates, stated | ✅ |
| F-3 | The memo's headline is the null | ✅ Third sentence of the memo |
| F-4 | The page loads with no backend request | ✅ Verified: zero external references |
| F-5 | Every figure traces to a committed results file | ✅ `estimates.json`, `falsification.json`, `comparison.json` |

## 7. The order was respected, and is checkable

| | |
|---|---|
| Pre-registration, alone in the tree | `0ba9b80` |
| Estimate committed | `e71b6cc` (M3), `cb02699` (M4) |
| First analytical use of the trial's figures | this milestone |

Anyone can verify from `git log` that the estimate was fixed before the answer
was consulted. That ordering is the only thing separating this from a number
tuned until it agreed.

## 8. What M5 deliberately did not do

- **Did not lead with +19.3%.** It is the closest figure to the trial and the one
  that must not be the headline
- **Did not claim validation.** The method matched only when done badly
- **Did not re-estimate anything.** M3 and M4 are closed
- **Did not soften R-2 or R-6.** Both failures appear on the published page with
  the same prominence the passing checks get

## 9. The project, closed

Six milestones. The result is a null on the defensible sample, a near-perfect
match on the indefensible one, and a record showing the second was rejected on
grounds fixed before the data was seen.

A project that set out to mark an observational method against a known answer
found that the method's apparent success was an artefact — and that the checks
written down beforehand were the only thing that revealed it.

That is a more useful finding than agreement would have been.
