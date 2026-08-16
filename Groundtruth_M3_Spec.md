# Groundtruth — M3 Specification

**Status:** In progress
**Committed:** 2026-08-16
**Predecessor:** [`Groundtruth_M2_Summary.md`](Groundtruth_M2_Summary.md)

---

## 1. The one question

> **What is the estimated effect of Add a Link on newcomer activation, from the
> rollout timing alone?**

M3 produces the estimate. It does **not** decide whether the estimate may be
called causal — that is M4's job, and R-1 can refuse it.

## 2. Scope

### In scope

- Joining treatment onto the M2 panel
- Callaway–Sant'Anna group-time ATT, aggregated per §6 of the pre-registration
- The event study, −12 to +12 months, with simultaneous bands
- Naive two-way fixed effects and the Goodman-Bacon decomposition, beside it
- All four outcomes, with O-1 primary and Holm–Bonferroni across the rest

### Explicitly out of scope

- **Any comparison to the trial.** §9 forbids it until the estimate is committed
- Calling the result causal. That requires M4
- Choosing a specification because of what it produces

## 3. The join

`data/outcomes.csv` has no treatment column. M3 adds it from
`data/wiki_panel.csv`:

- `g` — the treatment cohort, as a period index; never-treated is 0
- `t` — the calendar month, as a period index
- **The treatment month itself is dropped**, per §3 of the pre-registration:
  partially treated, since a wiki switched on mid-month has a cohort of
  newcomers split across both states

Every wiki in the panel is eventually treated, so comparisons are against the
**not-yet-treated** (§3). There is no never-treated group and none is
manufactured.

## 4. Estimation

Fixed in §6 of the pre-registration and restated only for implementation:

| | |
|---|---|
| Estimator | Callaway–Sant'Anna ATT(g,t), not-yet-treated comparisons |
| Aggregation | Overall ATT weighted by group size; event study by months since treatment |
| Inference | Multiplier bootstrap, 1,000 draws |
| Bands | **Simultaneous** for the event study, pointwise for the single ATT |
| α | 0.05, two-sided |

### Weighting of units

The pre-registered aggregation is **by group size** and units are otherwise
**unweighted**. `ptwiki` registers 9,542 accounts a month against `mlwiki`'s 200,
so their monthly rates differ in precision by roughly seven times, and an
unweighted estimator gives a noisy wiki the same say as a precise one.

Precision weighting is therefore reported as a **robustness check and not the
headline**, because §6 fixed the aggregation before the data and §10 did not
reserve the right to reweight. Choosing the weighting after seeing which is
tighter is exactly what the pre-registration removes.

### Two-way fixed effects, published and not believed

Naive TWFE with wiki and month fixed effects is estimated and reported beside
the ATT, with the Goodman-Bacon decomposition showing what share of it rests on
already-treated units serving as controls.

It is included because it is what most analyses would do. The gap is a finding.

## 5. Acceptance criteria

| # | Criterion |
|---|---|
| D-1 | Treatment months are excluded from the estimation sample, and the count dropped is reported |
| D-2 | ATT reported for all four outcomes with intervals and n |
| D-3 | Event study covers −12…+12 with simultaneous bands |
| D-4 | Naive TWFE and the Goodman-Bacon decomposition reported |
| D-5 | Estimates committed **before** any file references the trial's figures analytically |
| D-6 | Nothing in M3 describes the result as causal |
| D-7 | The R-8 alphabetical subset (20 wikis) is estimated alongside |

## 6. What M3 must not become

- A search across specifications for one that produces a significant result
- A comparison against the benchmark
- A claim. M3 produces a number; M4 decides whether it means anything

## 7. Estimated effort

One session. The panel is 2,046 rows; the estimator is the slow part and it is
seconds, not hours.
