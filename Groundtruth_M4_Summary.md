# Groundtruth — M4 Summary

**Completed:** 2026-08-17
**Specification:** [`Groundtruth_M4_Spec.md`](Groundtruth_M4_Spec.md)

---

## 1. The question M4 existed to answer

> Does the estimate survive being attacked — and is the full/R-8 disagreement
> contamination, or just a smaller sample?

**R-1 does not kill the project. Two other tests fail, and the disagreement is
contamination.**

The verdict is in §6. The short form: a causal estimate may be published, and
the honest one is that **the effect on newcomer activation is small and not
reliably distinguishable from zero.**

## 2. R-1 — the kill criterion

| Sample | Wald | p | |
|---|---|---|---|
| Full panel, 31 wikis | 16.04 | 0.143 | passes |
| Alphabetical, 20 wikis | 14.11 | 0.219 | passes |
| Excluded eleven | 4.74 | 0.593 | passes |

Joint over the eleven leads −12…−2, not lead by lead: eleven pointwise intervals
throw one excursion by chance, and a design should not be acquitted or condemned
by whichever lead wandered.

**Parallel trends are not rejected.** §8 permits a causal estimate to be
published. What follows is why that permission is worth less than it sounds.

## 3. The seven tests

| # | Test | Result |
|---|---|---|
| R-1 | Pre-trends, joint | **passes** — p = 0.143 / 0.219 |
| R-2 | Placebo timing, −18 months | **FAILS on the alphabetical subset** |
| R-3 | Placebo outcome, established editors | **passes** — null on all four variants |
| R-4 | Leave-one-cohort-out | **fragile** — full ATT ranges +0.016 to +0.051 |
| R-5 | I-1 threshold at 100 / 200 / 400 | **significance is threshold-dependent** |
| R-6 | Alphabetical balance | **FAILS on pre-treatment trend**, p = 0.007 |
| R-7 | Anticipation, leads −3…−1 | **passes** — p = 0.631 / 0.599 |
| R-8 | Alphabetical subset | **material disagreement**, carried from M3 |

### R-2 fails where it matters most

Shifting every treatment date back eighteen months and keeping only the genuine
pre-period, the estimator reports **+0.0403 [+0.0093, +0.0829]** on the
alphabetical subset — a clear effect for a treatment that had not happened. The
full panel is properly null there, +0.0055 [−0.0169, +0.0593].

The failure lands on the sample F-8 nominated as the one to believe. It is
reported as a failure rather than explained away, with one construction note: the
subset's cohorts are later, so shifting them back eighteen months leaves a
thinner slice to test on, and a thin slice throws wide results. That is a reason
to hold the result loosely, not a reason to discard it.

### R-3 passes cleanly

| Sample | Outcome | ATT | 95% CI |
|---|---|---|---|
| Full | count | +7,792 | [−2,306, +10,978] |
| Full | log1p | −0.015 | [−0.234, +0.077] |
| R-8 | count | −436 | [−3,728, +2,974] |
| R-8 | log1p | −0.081 | [−0.236, +0.049] |

Editing by accounts more than a year old — people the feature is never offered
to — does not move. Both the raw count and log1p are reported because §8 named
the outcome and not a transformation, and picking one after seeing which was
null would be choosing the answer.

This is the most reassuring result in M4. Whatever else is wrong, the design is
not simply detecting anything that happened to those wikis at that time.

### R-5 — the answer depends on the threshold

| Threshold | Wikis | Full panel | Alphabetical subset |
|---|---|---|---|
| 100 | 44 | +0.0359 [+0.0118, +0.0600] ✓ | +0.0207 [**+0.00002**, +0.0439] ✓ |
| **200** *(pre-registered)* | 31 | +0.0438 [+0.0095, +0.0578] ✓ | +0.0155 [−0.0120, +0.0387] ✗ |
| 400 | 19 | +0.0337 [−0.0082, +0.0491] ✗ | +0.0024 [−0.0250, +0.0234] ✗ |

The full-panel point estimate is fairly stable, +0.034 to +0.044. **Its
significance is not.** The alphabetical subset ranges +0.002 to +0.021 and clears
zero in exactly one arm, by a lower bound of 0.00002 — which is not a result
anybody should lean on.

The 400 arm has 19 wikis, below M1's kill threshold of 20, so it is underpowered
by construction rather than by result. Reported anyway, because §8 said it would
be.

### R-6 challenges the identifying assumption

| Characteristic | Slope per month | p | |
|---|---|---|---|
| Pre-treatment level | −0.00159 | 0.286 | balanced |
| **Pre-treatment trend** | **−0.00111** | **0.007** | **imbalanced** |
| Volume | +0.01142 | 0.566 | balanced |

Later-treated wikis were **already moving differently** before treatment. §2
rests on the alphabet knowing nothing about newcomer retention; on trend, it
appears to.

This does not contradict R-1. The event study aligns wikis on time relative to
their own treatment; this regression asks whether timing itself correlates with
prior trajectory. A design can pass the first and fail the second, and this one
does.

## 4. Contamination, not sample size

M3 left two explanations for the full/R-8 gap. Estimating the eleven excluded
wikis on their own separates them:

| Sample | Wikis | ATT | 95% CI |
|---|---|---|---|
| Eleven deliberately-timed | 11 | **+0.0390** | [+0.0187, +0.0586] |
| Twenty alphabetically-timed | 20 | +0.0155 | [−0.0120, +0.0387] |
| Full panel | 31 | +0.0438 | [+0.0095, +0.0578] |

Under "smaller sample" the eleven should look like the twenty with wider
intervals. They do not: they carry a **larger** effect with a **tighter**
interval, on eleven units and two cohorts.

**The effect lives in the wikis whose treatment timing was chosen.** That is
contamination, and it is the reading F-8 committed to in M1 before any outcome
was downloaded.

It is not proof. Eleven wikis in two cohorts is a thin basis for any claim,
including this one, and the expansion wikis differ from the alphabetical ones in
size and activity as well as in how their timing was set. But the evidence
points one way and it is the way the pre-registration said to look.

## 5. E-6 — the extraction is deterministic

The second pass re-derived all 31 committed wikis as a side effect of collecting
R-3.

| | |
|---|---|
| Committed rows | 2,046 |
| **Identical on re-extraction** | **2,046** |
| Differing | 0 |

Every count and every rate, from a separate run over separately re-downloaded
files. Had this failed, every number in M2 and M3 would have been in question.

The full second pass produced 2,904 wiki-months across 44 wikis, with zero
network retries needed after the resumable streaming went in.

## 6. Verdict

**R-1 does not reject, so §8 permits a causal estimate.** Publishing one at face
value would still be wrong, and the reasons are all above:

- The placebo timing test fails on the preferred sample (R-2)
- Treatment timing is related to pre-treatment trend (R-6)
- The result moves with which cohort is dropped (R-4) and whether the threshold
  is 100, 200 or 400 (R-5)
- The effect concentrates in the eleven wikis whose timing was chosen (§4)

Taken together, the defensible statement is:

> **On wikis whose treatment timing was set by the alphabet, the effect of Add a
> Link on newcomer activation is small — around +1.5 percentage points — and not
> reliably distinguishable from zero. The larger effect on the full panel is
> driven by wikis whose rollout timing was chosen rather than assigned, and
> should not be read as causal.**

§7.3 of the pre-registration recorded, before any data existed, that an estimate
indistinguishable from zero was a predicted and publishable result. It is being
published as one.

## 7. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| E-1 | R-1 on all samples with statistic and p-value | ✅ |
| E-2 | All seven tests reported, including failures | ✅ R-2 and R-6 fail and are stated as failures |
| E-3 | R-5's 400 arm reported with its underpowering stated | ✅ 19 wikis, below the kill threshold |
| E-4 | The eleven excluded wikis estimated alone | ✅ §4 |
| E-5 | If R-1 rejects, no causal estimate anywhere | ✅ Not triggered; R-1 passes |
| E-6 | Re-running M2 reproduces the outcomes exactly | ✅ 2,046 of 2,046 |

## 8. What was deliberately not done

- **No sample was searched for.** The three samples were fixed in M1 and M3
- **R-2's failure was not reinterpreted.** The thin-slice note is a caveat, not
  a dismissal
- **The threshold was not moved to 100**, where the subset clears zero. It clears
  by 0.00002, which is a reason to distrust that arm rather than adopt it
- **R-3's transformation was not chosen after the fact.** Both are reported

## 9. Carried into M5

| # | Item |
|---|---|
| 1 | The estimate is committed and may now be compared to the trial (§9) |
| 2 | The comparison is **descriptive** — different estimands, no test on the difference |
| 3 | Compare the trial's +16.6% relative against the alphabetical subset's ~+1.5pp on a base near 0.23, roughly +6.7% relative — and against the trial's *direction* rather than its magnitude |
| 4 | §7.1 predicted a smaller number for a dilution reason. M4 supplies a second reason — contamination inflating the full panel — and the memo must not let the two be confused |
| 5 | Two pages, no jargon, and the headline is the null |
