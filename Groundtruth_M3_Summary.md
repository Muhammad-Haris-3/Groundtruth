# Groundtruth — M3 Summary

**Completed:** 2026-08-16
**Specification:** [`Groundtruth_M3_Spec.md`](Groundtruth_M3_Spec.md)

---

## 1. The question M3 existed to answer

> What is the estimated effect of Add a Link on newcomer activation, from the
> rollout timing alone?

**On the full panel, +4.4 percentage points. On the wikis where identification is
defensible, +1.5 points and not distinguishable from zero.**

The two disagree, and F-8 committed in advance which one to believe.

**Nothing here is a causal claim.** M4 decides that, and R-1 can refuse it.

## 2. The estimates

Panel: 2,015 wiki-months after dropping 31 treatment months as partially
treated. Ten cohorts. Callaway–Sant'Anna against not-yet-treated comparisons,
1,000 bootstrap draws over wikis, seed 20260816.

### Full panel — 31 wikis

| Outcome | ATT | 95% CI | Excludes 0 |
|---|---|---|---|
| **O-1 activation** *(primary)* | **+0.0438** | [+0.0095, +0.0578] | yes |
| O-2 retention | +0.0160 | [+0.0016, +0.0267] | yes |
| O-3 edits per account | +0.7204 | [+0.3345, +1.3789] | yes |
| O-4 revert rate | −0.0013 | [−0.0440, +0.0378] | no |

### R-8, alphabetically-assigned wikis only — 20 wikis

| Outcome | ATT | 95% CI | Excludes 0 |
|---|---|---|---|
| **O-1 activation** *(primary)* | **+0.0155** | [−0.0120, +0.0387] | **no** |
| O-2 retention | −0.0018 | [−0.0150, +0.0099] | no |
| O-3 edits per account | +0.7801 | [−0.2083, +2.7751] | no |
| O-4 revert rate | +0.0003 | [−0.0465, +0.0524] | no |

## 3. The disagreement is the finding

The full-panel estimate is **2.8× the alphabetical-subset estimate**, and only
the full-panel one excludes zero.

F-8 fixed the reading in advance, before any outcome was downloaded:

> If the two disagree materially, the disagreement is the finding, and the
> alphabetical subset is the one to believe.

So the honest statement of this milestone is that **on the wikis whose treatment
month was set by the position of their language code in the alphabet, the effect
on activation cannot be distinguished from zero.** The apparently clear effect on
the full panel is carried by the eleven wikis whose timing was chosen
deliberately — the Growth expansion set and the two large wikis held back.

That is exactly the pattern selection-into-treatment produces, and it is why R-8
was written down in M1 rather than reached for now.

It is not yet proof of contamination. The subset is 20 wikis against 31 and has
wider intervals for that reason alone; a smaller effect and a wider interval can
both come from less data. **M4's job is to separate those two explanations**, and
this summary does not.

## 4. Two-way fixed effects, and what it hides

| | Full panel | R-8 subset |
|---|---|---|
| Naive TWFE | **+0.0229** [+0.0075, +0.0384] | **+0.0228** [+0.0037, +0.0420] |
| Callaway–Sant'Anna | +0.0438 | +0.0155 |
| **Weight on forbidden comparisons** | **43.2%** | **45.9%** |
| Clean 2×2 average | +0.0146 | +0.0125 |
| Forbidden 2×2 average | +0.0144 | +0.0277 |

Nearly **half** the weight in the estimator most analyses would reach for rests
on comparisons where an already-treated cohort serves as the control for a
later-treated one. With ten cohorts and no never-treated group, that is not an
edge case; it is most of the estimator.

Note what TWFE does here: it reports **the same answer on both samples**,
+0.0229 and +0.0228, both excluding zero. The sample that a defensible estimator
says is inconclusive, TWFE calls significant — and identically so. An analysis
that ran TWFE alone would have found a clean, stable, significant effect and
never seen the disagreement at all.

## 5. Event study

Eleven pre-treatment leads, −12 to −2, under **simultaneous** bands.

| Sample | Leads | Excluding zero |
|---|---|---|
| Full panel | 11 | **0** |
| R-8 subset | 11 | **0** |

No visible pre-trend in either. The formal joint test is R-1 and belongs to M4;
this is the picture, not the verdict.

Post-treatment, no individual month excludes zero in either sample. That is
consistent with the aggregate — simultaneous bands are wide by construction, and
the pooled ATT has power no single month has.

## 6. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| D-1 | Treatment months dropped, count reported | ✅ 31, one per wiki |
| D-2 | ATT for all four outcomes with intervals | ✅ Both samples |
| D-3 | Event study −12…+12, simultaneous bands | ✅ |
| D-4 | TWFE and Goodman-Bacon reported | ✅ 43.2% / 45.9% forbidden |
| D-5 | Estimates committed before any trial reference | ✅ This commit |
| D-6 | Nothing describes the result as causal | ✅ |
| D-7 | R-8 subset estimated alongside | ✅ |

## 7. Findings

### The bootstrap was rewritten, not shortened

The first implementation rebuilt a DataFrame per draw and filtered it with
boolean masks inside a double loop. It was correct and far too slow to reach the
thousand draws §6 pre-registers.

The temptation is to run 100 draws and move on. That is a pre-registered
specification quietly changed by how slow the code is, which is no better a
reason than changing it because of what it produces. Rewriting the panel as a
wiki × time matrix made a bootstrap draw an array index, and the full thousand
runs in seconds.

### The bootstrap resamples wikis, not wiki-months

Treatment is assigned to a wiki. Resampling wiki-months would treat one wiki's
66 months as 66 independent observations, understate the standard error several
times over, and make everything significant — including, presumably, the R-8
subset.

## 8. What was deliberately not done

- **No comparison to the trial.** §9 forbids it until this is committed, and it
  now is
- **No specification search.** One estimator, fixed in §6, run once
- **The weighting was not switched.** §6 pre-registers aggregation by group size
  with unweighted units. Precision weighting would narrow intervals on a panel
  spanning 200 to 9,542 accounts a month, and choosing it now — after seeing
  which sample is inconclusive — is precisely the move the pre-registration removes
- **The disagreement was not resolved.** M4 separates "contaminated" from
  "smaller sample"

## 9. Carried into M4

| # | Item |
|---|---|
| 1 | R-1 formal joint pre-trend test — the kill criterion |
| 2 | R-2 placebo timing, shifted back 18 months |
| 3 | R-3 placebo outcome on established editors |
| 4 | R-4 leave-one-cohort-out, on both samples |
| 5 | R-5 threshold sensitivity at 100 and 400 — note 400 leaves 19 wikis, below the M1 kill threshold, so it is underpowered by construction |
| 6 | R-6 alphabetical balance test — now the central question, not a formality |
| 7 | R-7 anticipation, leads −3…−1 |
| 8 | Whether the full/R-8 gap is contamination or sample size: compare the eleven excluded wikis directly against the twenty |
