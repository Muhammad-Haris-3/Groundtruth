# Groundtruth — M1 Summary

**Completed:** 2026-08-16
**Specification:** [`Groundtruth_M1_Spec.md`](Groundtruth_M1_Spec.md)

---

## 1. The question M1 existed to answer

> Which wikis are in the study — decided entirely by rules fixed before any
> outcome exists, and committed before any outcome is downloaded?

**31 wikis, in 10 treatment cohorts, spanning 2022-05 to 2025-12.** Committed
with no `mediawiki_history` file downloaded.

The project continues to M2.

## 2. What was built

| Artefact | Contents |
|---|---|
| `scripts/fetch_volume.py` | Monthly new-account counts per wiki, cached |
| `scripts/select_wikis.py` | The pre-registered rules, applied in fixed order |
| `data/newcomer_volume.csv` | 19,398 wiki-months for 297 wikis |
| `data/wiki_panel.csv` | The 31 included wikis |
| `data/wiki_exclusions.csv` | The 269 excluded, each with the rule that removed it |

## 3. The panel

| Cohort | Wikis |
|---|---|
| 2022-05 | `ca` `he` `hi` `ko` `no` `pt` `simple` `sv` `uk` |
| 2022-06 | `az` |
| 2022-10 | `bg` `id` |
| 2023-03 | `it` |
| 2023-04 | `da` `el` `et` `fi` |
| 2023-05 | `hr` |
| 2023-08 | `ka` `kk` |
| 2023-09 | `ml` `mn` `ms` |
| 2023-11 | `sk` `sr` `ta` `th` `tr` `uz` |
| 2025-12 | `ja` `zh` |

Newcomer volume spans `pt` at 9,542 accounts/month down to `ml` at exactly 200 —
the pre-registered threshold, included on the boundary because the rule says
`≥ 200` and the rule was written first.

### Exclusions

| Rule | Count | What it removes |
|---|---|---|
| I-1 | 246 | Median < 200 new accounts/month before treatment |
| E-1 | 10 | Trial wikis |
| F-6 | 5 | Enabled then disabled |
| F-2 | 3 | Moved for community interest, or pilot wikis |
| I-2 | 2 | Too few pre-treatment months in the panel |
| I-4 | 2 | No volume series from the API |
| E-2 | 1 | English Wikipedia |

### I-1 sensitivity, reported before any estimate exists

| Threshold | Wikis |
|---|---|
| ≥ 100/month | 44 |
| **≥ 200/month** | **31** ← pre-registered |
| ≥ 400/month | 19 |

R-5 will re-estimate at 100 and 400. Noting now that 400 leaves 19 wikis — below
the M1 kill threshold of 20 — so that sensitivity check will be underpowered by
construction rather than by result.

## 4. Findings

### The Analytics API omits zeros (corrected before commit)

The first run attributed **158 exclusions to I-2**, "not enough pre-treatment
months in the panel". Almost none of them were that.

`guwwiki` returns eight months across seven years and not one is a zero. The
endpoint omits months in which nobody registered rather than returning 0, so a
month absent from the series means *no new accounts*, not *no data*. Reading
absence as missing blamed the panel-history rule for wikis with plenty of history
and no newcomers.

Zero-filling moved 156 exclusions from I-2 to I-1, where they belong. **The panel
was unchanged at 31 wikis** — the defect never touched the result, only the
audit. That is why it was worth fixing: the exclusion table is the artefact that
has to be believable, and one blaming the wrong rule for 158 wikis is not.

### Eleven panel wikis were not assigned by the alphabet (F-8)

Twenty of the 31 map to an alphabetical round, and the round number tracks the
treatment date monotonically — round 4 to 2022-06, round 7 to 2023-04, round 17
to 2023-11. The identifying assumption is visible in the data.

The other eleven are not. Nine (`ca`, `he`, `hi`, `ko`, `no`, `pt`, `simple`,
`sv`, `uk`) appear in no round; they are the Growth expansion set, chosen before
the alphabetical sweep began. `ja` and `zh` are listed in rounds 4 and 14 but
were not enabled until 2025-12 — held back for being large.

They are kept, because difference-in-differences is robust to selection on
levels and fails on selection on trends, and being an important mid-size wiki is
a level. **R-8 is added instead**: re-estimate on the alphabetically-assigned 20
and publish it beside the main result. If they disagree, the subset is the one to
believe.

## 5. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| B-1 | Every wiki appears once, included or excluded with a named rule | ✅ 31 + 269 = 300 |
| B-2 | No hyphenated wiki lost to identifier mismatch | ✅ Underscore/hyphen and the `wiki` suffix normalised; `be_x_old` and `pih` reported as I-4, not dropped |
| B-3 | Rule order fixed and deterministic | ✅ Eight rules, first match wins |
| B-4 | At least 2 distinct treatment cohorts | ✅ 10 |
| B-5 | Committed before any outcome download | ✅ No `mediawiki_history` file exists |
| B-6 | Panel size at 100, 200, 400 reported | ✅ 44 / 31 / 19 |

## 6. Kill criterion

Not met. The threshold was fewer than 20 wikis or fewer than 3 cohorts; the panel
has **31 and 10**.

Recorded plainly: 31 units is not a large panel, and the intervals will be wide.
That was foreseeable from the volume distribution and is why §7.3 of the
pre-registration already says an estimate indistinguishable from zero is a
publishable result.

## 7. What was deliberately not done

- **No outcome data was downloaded.** This was the last milestone that could run
  blind, and it did
- **The threshold was not moved.** 200 produces 31 wikis; 100 would have produced
  44 and a more comfortable panel. It stays at 200 because §4 says 200
- **The eleven non-alphabetical wikis were not quietly dropped.** Excluding them
  would leave exactly 20 — the kill threshold — which is a bad reason to make a
  methodological choice

## 8. Carried into M2

| # | Item |
|---|---|
| 1 | Download `mediawiki_history` for these 31 wikis only, one snapshot for all |
| 2 | Compute O-1 to O-4 per wiki-month to the §5 definitions, streaming with DuckDB |
| 3 | Carry the denominator for every cell; a rate without its n is not a rate |
| 4 | Panel window 2021-01 to 2026-06; drop each wiki's treatment month as partially treated |
| 5 | `pt` at 9,542 accounts/month against `ml` at 200 means outcome precision varies ~7× across the panel — check whether the estimator should weight by cohort size, and decide before estimating |
