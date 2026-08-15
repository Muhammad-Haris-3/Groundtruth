# Findings

Deviations and discoveries, recorded as [`PREREGISTRATION.md`](PREREGISTRATION.md)
§11 requires. That document is not edited; this one accumulates.

Everything below was established **before any outcome data was downloaded**. The
`mediawiki_history` dumps remain untouched.

---

## F-1 — Round 14 is not out of alphabetical order

Recorded as Q-3 in [`data/README.md`](data/README.md) and now resolved.

The rounds appeared to run `a`, `b`, `c`, `d–e`, `f–g`, `h–j`, `k`, `l`, `m`,
`n–o`, then jump to `s, w, x, y, z` in round 14 before returning to `q–r` in
round 15.

Round 14 is `sw, wa, war, wo, wuu, xal, xh, xmf, yi, yo, za, zea, zh,
zh-min-nan, zh-yue, zu` — the **tail of the alphabet**. Rounds 15, 16 and 17
then filled the gap: `q–sl`, `sm–st`, `t`.

So the rounds were **reordered**, but membership within a round is still decided
by language code. Which wikis travel together is alphabetical; only the order
the groups were taken in was permuted. Since a language code is unrelated to
newcomer retention either way, §2 survives this.

**But it does not survive F-2.**

## F-2 — Individual wikis were moved between rounds, and some for reasons that select on the outcome

Searching every round page for reordering language turns up seven statements.
They are not all the same kind of thing.

**Moved earlier because the community wanted it:**

> "I moved Swahili Wikipedia from a later group as we plan to collaborate with
> them." — T308139
>
> "I moved Swahili Wikipedia (sw) to an earlier group." — T308142
>
> "I moved Tumbuka Wikipedia (tum) to an earlier batch as they are interested by
> the feature." — T308143

**Moved later, administratively:**

> "I moved akwiki to the next round, hopefully it won't be forgotten twice! ;)"
> — T304548
>
> "Will it be ready for next week? If not, it is not a big deal: we can move the
> two wikis impacted to the next round." — T304542

The second group is harmless. A wiki forgotten and picked up a round later has
timing unrelated to its newcomers.

**The first group is the problem.** `tum` was treated earlier *because its
community was interested in the feature*, and `sw` earlier *because the team
planned to work with that community*. That is selection on enthusiasm and on
staff attention — and both plausibly move newcomer retention on their own,
in the same direction as the treatment. A wiki whose community is actively
excited about a newcomer feature is not exchangeable with one that was reached
in alphabetical turn.

This is precisely the failure §2 claims the alphabetical ordering rules out. It
does not rule it out for these wikis.

### Consequence, fixed now and before any outcome exists

`sw` and `tum` are **excluded**, as is any further wiki found to have been moved
for a stated reason relating to its community, its staff attention, or its
interest in the feature.

Wikis moved for administrative or technical reasons are **retained**: being
forgotten for a round is not a function of newcomer behaviour.

This is a new exclusion and it is not in §4. It is recorded here, with the
sentences that motivate it, in a commit that precedes any download of outcome
data — which is the only property that made §4's exclusions worth anything
either.

## F-3 — Round membership is not treatment

> "15/16 models were trained successfully in the 14th round of wikis." — T308139
>
> "we published datasets for all 12/16 models that passed the evaluation in this
> round" — T308139
>
> "the models' evaluation ... suggested we exclude [wikis]" — T304549

A wiki can be listed in a round and not receive the feature, because Add a Link
needs a trained link-recommendation model and the model has to pass evaluation
first. In round 14, **four of sixteen did not pass**.

So `data/round_wikis.csv` is a list of *intended* wikis. Treating it as the
treatment assignment would mark untreated wikis as treated from the round date
onward — measuring an effect on wikis that never had the feature, which biases
the estimate toward zero.

This settles the open question in `data/README.md`: the treatment variable must
come from `wgGELinkRecommendationsFrontendEnabled` in mediawiki-config, which
records what was actually switched on. The Phabricator rounds become a
**cross-check** on that, not the source.

## F-4 — Treatment intensity varies with wiki size

> "the models produce few results in the mentioned wikis because those languages
> have few articles ... and those articles possibly have fewer links for the
> models to learn and make predictions from" — T308139

Even among wikis that were switched on, small wikis got a model that surfaces
fewer suggestions. Treatment is not a constant dose: a newcomer on a small wiki
may see the feature offer nothing.

This runs the same way as the I-1 volume threshold — small wikis have both the
noisiest outcomes and the weakest treatment — so §4's threshold already removes
much of it. It is recorded because it means the estimate is an average over
varying intensity, and the honest description of the result is an effect of
*deploying the feature*, not of *a newcomer using it*.

It also reinforces §7.1: another reason to expect a number below the trial's.

## F-6 — Treatment dates: committer date, not author date

Recovered from `wgGELinkRecommendationsFrontendEnabled` across both config files:
**300 wikis, 20 distinct enable dates, 2021-01-25 to 2025-12-11.**

The first attempt used git's **author** date and was wrong by up to two years.
Twenty-three wikis came out enabled in early 2020, before the flag existed at
all, on commits like

| commit | authored | landed | subject |
|---|---|---|---|
| `368e27930` | 2020-02-27 | **2022-01-19** | Drop the 'cloudadmin' user group |
| `675a801f6` | 2020-04-29 | **2022-05-23** | Drop CodeReview, Part II |

Neither has anything to do with Growth. They are long-lived patches that
happened to be the commit at which those wikis were first observed.

An author date is when somebody wrote a patch; a committer date is when it
entered the branch, which is when it deployed. The visible symptom was a
nonsense date, but the damaging one was silent: the state machine sorts commits
into order, so a mis-sorted history compares every state against the wrong
predecessor. Switching to `%cd` and sorting by `%ct` took the event count from
2,755 to **331** — the surplus was the machine thrashing between out-of-order
states.

With the fix, the earliest enable is **2021-01-25**, five days after the flag was
introduced on 2021-01-20. That agreement is the check that the dates are real.

### Seven wikis were enabled and then disabled

`arwiki`, `aswiki`, `dewiki`, `ganwiki`, `hywwiki`, `krcwiki`, `ruwiki`.

Callaway–Sant'Anna assumes treatment is **absorbing** — once treated, always
treated. These seven are not, and nothing in the round tasks says so. `arwiki`
and `ruwiki` are already excluded as trial wikis (E-1) and `dewiki` is round 18,
but `aswiki`, `ganwiki`, `hywwiki` and `krcwiki` would otherwise have entered the
panel as ordinary staggered adopters and quietly violated the assumption.

They are excluded. Reversal is recorded in `data/treatment_dates.csv` as
`later_disabled`, so the exclusion is checkable rather than asserted.

## F-7 — The two sources agree, including on their own exceptions

The config history and the Phabricator rounds are independent: one is the switch,
the other is the discussion. They were compared before either was trusted.

**Round 8, documented as 12 April 2023.** 18 of 22 listed wikis are enabled in
the config on exactly that date. Every one of the four that is not has a
documented reason:

- `gor` — "except for gorwiki which will be deployed within T308134 on May 17th".
  The config enables `gor` on **2023-05-17**, the round 9 date, exactly as stated
- `fy` — T325521, "UnicodeEncodeError thrown by Add-A-Link training pipeline for
  fywiki model". The model failed, so the wiki was never switched on (F-3)
- `gan` — in the enabled-then-disabled set (F-6)
- `fiu-vro` — present, under the database name `fiu_vro`

**Round 9, documented as 17 May 2023.** 17 of 21 match, plus `gor` arriving from
round 8. The four absent are `hy`, `hyw`, and — `ik` and `jbo`, the two the task
itself records as excluded for technical issues.

Two independent records agreeing on the dates, and on which wikis did *not*
follow them, is the strongest evidence available here that the treatment variable
is right. It also confirms F-2 from the other direction: `tum`, described as
"moved to an earlier batch as they are interested by the feature", is enabled on
the round 8 date rather than round 17's.

### A naming difference that must be normalised

Phabricator writes language codes (`fiu-vro`, `zh-min-nan`); the config writes
database names (`fiu_vro`, `zh_min_nanwiki`). Hyphen against underscore, and a
`wiki` suffix. Joining the two sources without normalising drops exactly the
hyphenated wikis and does so silently.

## F-8 — Eleven of the thirty-one panel wikis were not assigned by the alphabet

The panel is 31 wikis in 10 treatment cohorts. Cross-referencing each against the
deployment rounds shows the identifying assumption working for most of them —
and not for the rest.

**Twenty wikis map to an alphabetical round, and the round number tracks the
treatment date monotonically:**

| round | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 | 15–17 |
|---|---|---|---|---|---|---|---|---|---|
| cohort | 2022-06 | 2022-10 | 2023-03 | 2023-04 | 2023-04 | 2023-05 | 2023-08 | 2023-09 | 2023-11 |

That is what §2 claims, visible in the data: position in the alphabet determines
position in time.

**Eleven do not.**

- **Nine wikis** — `ca`, `he`, `hi`, `ko`, `no`, `pt`, `simple`, `sv`, `uk` — all
  treated 2022-05-19 and appearing in **no round at all**. They are the Growth
  team's expansion set, chosen deliberately before the alphabetical sweep began.
- **`ja` and `zh`** are listed in rounds 4 and 14 but were not enabled until
  2025-12, years after those rounds ran. Their round did not determine their
  treatment; being large did.

### Why they are kept, and what is added instead

They are **not** excluded, and the reasoning is worth stating because the
opposite decision is defensible.

Difference-in-differences is robust to selection on **levels** and fails on
selection on **trends**. Being picked as an important mid-size wiki, or held back
for being large, is selection on level: it says these wikis differ from the
others in size and activity, which unit fixed effects absorb. It would only break
identification if they were chosen for where their newcomer retention was
*heading* — and nothing in the record suggests that.

This is different in kind from F-2, where `tum` was moved because its community
wanted the feature. Enthusiasm about a newcomer feature plausibly moves newcomer
behaviour; being the ninth-largest Wikipedia does not.

Excluding them would also cost a third of the panel and leave exactly 20 wikis,
the M1 kill threshold, which is a bad reason to make a methodological choice and
a worse one to make it after seeing the number.

So instead, fixed here and before any outcome exists:

> **R-8 — Alphabetical subset.** Re-estimate on the 20 wikis whose treatment was
> assigned by the alphabetical sweep, excluding the nine expansion wikis and the
> two held-back large ones. Published alongside the main estimate whatever it
> shows.

If the two disagree materially, the disagreement is the finding, and the
alphabetical subset is the one to believe.

## F-5 — An ambiguity in the pre-registration's own wording

§2 says "The assumption is not claimed for rounds 1–7 ... §4 excludes them." §4
does not exclude rounds 1–7; it excludes the ten trial wikis, English, and
technical failures. Read strictly, "them" refers to the pilot and trial wikis
rather than the rounds.

The narrower reading is taken: **rounds 1–7 are not excluded wholesale.** Their
wikis are subject to the same §4 rules as any other. The Spanish Wikipedia is a
Growth pilot wiki and is *not* covered by E-1, so it is excluded here under the
F-2 rule instead — a pilot wiki has staff attention by definition.

Recorded rather than fixed, because §11 does not permit amendments.
