# Groundtruth — Pre-registration

**Committed:** 2026-08-15
**Status:** Fixed. Not to be revised.

---

## Why this document exists

Groundtruth estimates the effect of a feature from observational data, and then
checks that estimate against a randomised experiment that measured the same
feature and published its answer.

That check is only worth something if the estimate was not steered toward it.
Every definition, threshold, estimator and falsification test below is fixed
**before any outcome data has been downloaded**. No `mediawiki_history` dump has
been read as this is committed, and the repository at this commit contains no
outcome data of any kind — a reader can verify that from git history alone.

The benchmark numbers in §9 are already public and are recorded here precisely
*because* they are known. Knowing the answer is exactly what makes an unbound
analysis worthless, and exactly what makes a bound one worth doing.

If a threshold below proves badly chosen, the finding is recorded in the
analysis summary and **this document is left standing**. A record of a
commitment that turned out wrong is worth more than a document quietly edited to
match the outcome.

---

## 1. The question

In 2021–2026 the Wikimedia Foundation deployed a newcomer feature, **Add a
Link**, to Wikipedias in 18 staggered rounds.

> Using only the rollout timing — not the experiment — what was the effect of
> Add a Link on newcomer activation and retention?

And then, as a separate question answered only after the first is final:

> How close did that estimate come to the randomised result, and where it
> differs, is the difference explained?

## 2. Why the rollout timing is usable

Deployment rounds were assigned **alphabetically by language code**. Round 8
(12 April 2023) covered `ff, fi, fiu-vro, fj, fo, frp, frr, fur, ga, gag, gan,
gcr, gd, gl, glk, gn, gom, gor, got, gu, gv`. Round 9 (17 May 2023) covered
`ha, hak, haw, hif, hr, hsb, ht, ia, ie, ig, ik, ilo, inh, io, is, iu, jam,
jbo, jv`.

A wiki's position in the alphabet is not plausibly related to its newcomer
retention trend. This is the identifying assumption and it is unusually
defensible: in most rollouts the largest or most strategically important units
go first, which correlates with everything and destroys identification.

**It is an assumption, not a fact, and §8 is how it is attacked.**

The assumption is *not* claimed for rounds 1–7, which included pilot and
experiment wikis chosen deliberately. §4 excludes them.

## 3. Design

| | |
|---|---|
| **Unit** | wiki × calendar month |
| **Treatment** | Add a Link frontend enabled on that wiki, per the Phabricator round task |
| **Timing** | Month containing the deployment date; the deployment month itself is dropped as partially treated |
| **Panel** | 2021-01 through the last complete month in the `mediawiki_history` snapshot used |
| **Comparison group** | **Not-yet-treated** wikis |

Not-yet-treated rather than never-treated because there is no never-treated
group: by 29 January 2026 every supported Wikipedia had the feature. A design
requiring pure controls would have nothing to compare against, and pretending
otherwise is how a never-treated group gets manufactured by quietly dropping
late adopters.

## 4. Inclusion and exclusion

Fixed now, applied before any outcome is computed. Every criterion below is a
function of **pre-treatment** quantities or of administrative records — none is
a function of the outcome.

| # | Rule |
|---|---|
| I-1 | **Median monthly new registered accounts ≥ 200** over the 12 calendar months preceding the wiki's treatment month |
| I-2 | At least **12 complete months** of panel before treatment |
| I-3 | At least **6 complete months** of panel after treatment |
| I-4 | A deployment date recorded in a Phabricator round task, unambiguous to the calendar month |

| # | Excluded, and why |
|---|---|
| E-1 | **The ten experiment wikis** — Arabic, Bengali, Czech, Vietnamese, Russian, French, Polish, Romanian, Persian, Hungarian. They received the feature by randomisation from May 2021, so their pre-period is already partially treated. Including them would contaminate the panel *with the very benchmark being predicted* |
| E-2 | **English Wikipedia** — never fully deployed; a limited percentage test, still ongoing |
| E-3 | Wikis whose round task records a technical failure or a moved date, unless the corrected date is itself recorded (Gorontalo moves to round 9; Lojban and Inupiaq are excluded outright) |
| E-4 | Bot accounts, by `event_user_is_bot_by_historical` |
| E-5 | Non-article namespaces, by `page_namespace != 0` |

I-1 is the threshold that matters. Measured newcomer volume spans four orders of
magnitude — Gothic Wikipedia registers about **1** new account a month,
Indonesian about **3,873**. At a retention base rate near 3%, a wiki registering
ten accounts a month carries no information and would enter the estimator as
pure noise weighted equally with real evidence.

**200 is a judgement and it is arbitrary at the margin.** It is fixed here so it
cannot be tuned afterwards, and §8 R-5 re-runs the estimate at 100 and 400 to
show how much the answer depends on it.

## 5. Outcomes

Operationalised to follow the experiment's definitions as closely as the dumps
allow. Where the match is uncertain, that is stated here rather than discovered
later.

For accounts registered in month *m* on wiki *w*:

| # | Outcome | Definition |
|---|---|---|
| **O-1** | **Activation** *(primary)* | Share making ≥1 non-reverted namespace-0 edit within **24 hours** of registration |
| O-2 | Constructive retention | Share making ≥1 non-reverted namespace-0 edit **between 24 hours and 15 days** after registration |
| O-3 | Edit volume | Mean non-reverted namespace-0 edits per registered account within 15 days |
| O-4 | Revert rate | Share of namespace-0 edits by these accounts within 15 days that are reverted |

"Non-reverted" is `revision_is_identity_reverted = false`, matching the
experiment's "constructive" edits.

**O-1 is the primary outcome.** O-2 to O-4 are secondary and are reported with
**Holm–Bonferroni** correction across the four. Designating a primary now is
what stops the largest of four effects becoming the headline afterwards.

### Known divergence

The experiment measured activation over its own observation window and defined
return within a period this document fixes at 15 days. The dumps do not record
which users were shown the feature, only who registered and what they edited.
**These are therefore reconstructions of the experiment's outcomes, not the
experiment's own series**, and a difference in the resulting numbers may be a
definitional artefact rather than a finding. §9 treats that as a hypothesis to
be examined, not as a discrepancy to be explained away.

## 6. Estimator

**Callaway & Sant'Anna (2021)** group-time average treatment effects
ATT(g,t), with not-yet-treated comparisons, aggregated two ways:

- a single **overall ATT**, weighted by group size — the headline
- an **event-study** by months since treatment, from −12 to +12

Inference by the **multiplier bootstrap, 1,000 draws**, with **simultaneous**
confidence bands for the event study. Simultaneous rather than pointwise because
an event study is read as a whole: twelve pointwise 95% intervals will show
roughly one excursion by chance, and that excursion will be read as a pre-trend.

α = 0.05 throughout, two-sided.

### Two-way fixed effects is reported, and is not the answer

Naive TWFE with unit and time fixed effects is computed and published alongside.
Under staggered timing with effects that vary over time, it makes **forbidden
comparisons** — already-treated units serve as controls for later-treated ones —
and the resulting estimate is a weighted average with weights that can be
negative, capable of carrying the wrong sign entirely (Goodman-Bacon 2021;
de Chaisemartin & D'Haultfœuille 2020; Sun & Abraham 2021).

It is reported **because** it is what most analyses would do. The gap between it
and the ATT above is a finding of this project, not an embarrassment to hide.

The **Goodman-Bacon decomposition** is published, showing what share of the TWFE
estimate comes from forbidden comparisons.

## 7. What is expected, recorded before looking

Written now so it cannot be adjusted afterwards.

1. **The effect is expected to be positive but smaller than the experiment's.**
   The experiment measured newcomers who were *given* the feature. This design
   measures *every* newcomer on a treated wiki, most of whom never encountered
   it. This is an intention-to-treat estimate against a treatment-on-treated
   one, and it should be diluted roughly by the share who ever saw it.

2. **A smaller number is therefore the predicted result, not a failure.** If the
   estimate instead matches the experiment closely, that is *surprising* and is
   to be treated with suspicion rather than relief.

3. **The estimate may not be distinguishable from zero.** Diluting a 16% relative
   effect on a 20.7% base across all newcomers may leave something this panel
   cannot resolve. A wide interval around a small positive number is an honest
   outcome and will be published as the headline if that is what appears.

## 8. Falsification — fixed in advance

Each is run and published whatever it shows.

| # | Test | What failure means |
|---|---|---|
| R-1 | **Pre-trends.** Joint test that all event-study leads −12…−2 are zero | **p < 0.05 kills the design.** See below |
| R-2 | **Placebo timing.** All treatment dates shifted back 18 months, pre-period only | A significant "effect" means the design detects things that did not happen |
| R-3 | **Placebo outcome.** Same estimator on total namespace-0 edits by accounts older than one year | Newcomer features should not move established editors |
| R-4 | **Leave-one-round-out.** Re-estimate dropping each deployment round in turn | The result rests on one round |
| R-5 | **Threshold sensitivity.** I-1 re-run at 100 and 400 | The answer is an artefact of §4 |
| R-6 | **Alphabetical balance.** Regress pre-treatment newcomer volume, retention level and 12-month trend on treatment round | Timing is not as-good-as-random after all |
| R-7 | **Anticipation.** Leads −3…−1 tested separately | Wikis changed before deployment |

### R-1 is a kill criterion

If the parallel-trends test fails, **the causal estimate is not published as a
causal estimate.** The project then reports the failure, the event-study plot
showing it, and stops — rather than reaching for a specification that survives.

A pre-registration that cannot fail is decoration.

## 9. The benchmark

Published results of the randomised trial (10 wikis, 130,179 accounts,
27 May – 14 October 2021):

| Outcome | Control | Treated | Relative effect |
|---|---|---|---|
| Activation | 20.7% | 24.2% | **+16.6%** |
| Constructive retention | 2.9% | 3.4% | **+16.2%** |
| Edits per newcomer | 0.319 | 0.378 | **+18.7%** |
| Revert rate | 26.7% | 23.8% | **−11.0%** |

**The comparison is made once, after the estimate in §6 is final and committed.**
The estimate is written to the repository, with its interval, in a commit that
precedes any file referencing these numbers in an analytical context. The git
history is the evidence that the order was respected.

The comparison is **descriptive, not a hypothesis test**. These are different
estimands on different wikis in a different period (§7.1, §5). Placing them side
by side asks how close an honest observational design gets — it does not assert
they should be equal, and no p-value will be attached to their difference.

## 10. What is deliberately not pre-registered

- Covariates. The estimator is unconditional; adding covariates is a robustness
  check reported as such, never as the headline.
- Plotting, colour and layout.
- Which `mediawiki_history` snapshot is used, beyond it being a single snapshot
  for all wikis, named in the output.
- Software versions, fixed at first run and recorded then.

## 11. Amendments

None permitted. Deviations discovered later are recorded in the analysis
summary, alongside what was committed here and why the original was wrong.

---

## Sources

- Deployment rounds — [T304110](https://phabricator.wikimedia.org/T304110) and
  its round subtasks, e.g. [T308133](https://phabricator.wikimedia.org/T308133),
  [T308134](https://phabricator.wikimedia.org/T308134)
- Experiment results —
  [Add a link: experiment analysis, December 2021](https://www.mediawiki.org/wiki/Growth/Personalized_first_day/Structured_tasks/Add_a_link/Experiment_analysis,_December_2021)
- Outcome data — [`mediawiki_history` dumps](https://dumps.wikimedia.org/other/mediawiki_history/),
  per-wiki, per-year, no authentication
- Newcomer volume — [Wikimedia Analytics API](https://wikimedia.org/api/rest_v1/),
  `metrics/registered-users/new`
