# Groundtruth

**An effect estimated from observational data, and then checked against the
experiment that already measured it.**

Wikimedia switched a newcomer feature on for Wikipedia language editions at
different times between 2021 and 2025. Separately, they ran a randomised
controlled trial of the same feature on ten wikis and published the answer.

Groundtruth estimated the effect from the switch-on dates alone, then revealed
the trial's result.

**The careful analysis came out at +7% and could not be distinguished from zero.
The trial found +17%. The sloppy analysis came out at +19% — almost exactly
matching the trial, for reasons that had nothing to do with being right.**

---

## Power BI dashboard

The comparison on one page, built from [`powerbi/prepare.py`](powerbi/prepare.py), which reads the
committed `results/*.json`, so every figure matches the [decision memo](DECISION_MEMO.md): the trial
found +17%, the careful estimate on 20 alphabetically-timed wikis +7% (95% range -6% to +18%), the
obvious one on all 31 wikis +19%, the effect concentrates in the eleven wikis whose timing was chosen,
and two of the seven pre-registered checks fail. Open [`powerbi/GroundTruth Dashboard.pbix`](powerbi/)
in the free Power BI Desktop to explore it.

![Groundtruth dashboard](powerbi/groundtruth-dashboard.png)

## Why this exists

An analyst is asked *"did the thing we launched work?"* far more often than they
are handed an experiment. The launch already happened, to everyone, and
before-and-after is confounded by everything else that changed.

Methods exist for this. The problem is that their credibility is normally
**untestable** — nobody knows the true answer, so an estimate cannot be scored,
and the analysis is believed or not on presentation alone.

This is one of the rare cases where the answer is known. So the estimate can be
marked.

**The deliverable is not the estimate. It is the distance between the estimate
and the known answer, and an account of why that distance is what it is.**

---

## Status

**Complete.** The careful estimate missed the trial by 9.6 points. The
contaminated one missed by 2.4. That inversion is the finding.

Read the [decision memo](DECISION_MEMO.md) — two pages, no statistics required.

| Milestone | Question | State |
|---|---|---|
| **M0** | Can treatment be established, and is its timing defensible? | ✅ Complete |
| **M1** | Which wikis are in, by rules fixed before outcomes? | ✅ Complete |
| **M2** | Can the trial's four outcomes be rebuilt from public dumps? | ✅ Complete |
| **M3** | What is the effect? | ✅ Complete |
| **M4** | Does it survive attack? | ✅ Complete |
| **M5** | How close is it to the trial, and why? | ✅ Complete |

---

## What M0 found

**300 wikis, 20 distinct enable dates, 2021-01-25 to 2025-12-11**, recovered from
the git history of the feature flag itself and corroborated against Phabricator.

Three of the findings changed the design:

| | |
|---|---|
| **The deployment rounds are not the treatment** | Add a Link needs a trained model that passes evaluation, and four of sixteen wikis in round 14 failed it. Using the round lists — the obvious choice, and how this project was proposed — would have scored untreated wikis as treated |
| **Two wikis were treated early because they asked** | *"I moved Tumbuka Wikipedia (tum) to an earlier batch as they are interested by the feature."* That is selection on enthusiasm, which moves newcomer retention by itself. Excluded — unlike *"I moved akwiki to the next round, hopefully it won't be forgotten twice!"*, which is harmless |
| **Seven wikis were switched off again** | The estimator assumes treatment is absorbing. These are not, and no round task says so |

The full account, including two defects that would have produced confident wrong
answers, is in [`FINDINGS.md`](FINDINGS.md) and
[`Groundtruth_M0_Summary.md`](Groundtruth_M0_Summary.md).

---

## How it stays honest

| | |
|---|---|
| **Designed before the data** | [`PREREGISTRATION.md`](PREREGISTRATION.md) was committed **alone** — `git ls-tree` at that commit shows one file and nothing else. Outcome definitions, estimator, inclusion threshold and seven falsification tests, all fixed first |
| **The result is predicted in advance** | The estimate is expected to come out *smaller* than the trial's, because the trial measured newcomers given the feature while this measures every newcomer on a treated wiki. Written down beforehand, so a smaller number cannot be reported as a disappointment, nor a close match as a triumph |
| **It can fail** | If parallel trends fail, no causal estimate is published at all — the project reports the failure and stops. A pre-registration that cannot fail is decoration |
| **The wrong method is published too** | Naive two-way fixed effects is reported beside the correct estimator, with the Goodman-Bacon decomposition showing how much of it comes from forbidden comparisons. It is what most analyses would do; the gap is a finding |
| **Two sources, kept apart** | Treatment comes from configuration; the deployment discussion is an independent check. They are compared, not merged — two sources reconciled into agreement have stopped being two sources |
| **The pre-registration is never edited** | Deviations accumulate in [`FINDINGS.md`](FINDINGS.md), including an ambiguity found in its own wording |

---

## Data

All free, no authentication, no account.

| Source | Provides |
|---|---|
| [`operations/mediawiki-config`](https://github.com/wikimedia/operations-mediawiki-config) git history | When each wiki's feature flag was switched |
| [Phabricator T304110](https://phabricator.wikimedia.org/T304110) + round subtasks | Intended wiki lists, dates, documented exceptions |
| [`mediawiki_history` dumps](https://dumps.wikimedia.org/other/mediawiki_history/) | Per-revision history — ~25 GB, streamed not stored |
| [Wikimedia Analytics API](https://wikimedia.org/api/rest_v1/) | New registered accounts per wiki per month |
| [Trial analysis](https://www.mediawiki.org/wiki/Growth/Personalized_first_day/Structured_tasks/Add_a_link/Experiment_analysis,_December_2021) | The benchmark: 10 wikis, 130,179 accounts |

**Total infrastructure cost: zero**, and unlike the author's earlier projects
there is nothing to keep running. The events already happened, so there is no
scheduler and no server — which also means no cold start.

---

## Documents

| | |
|---|---|
| [`PREREGISTRATION.md`](PREREGISTRATION.md) | The rules, fixed before any data |
| [`Groundtruth_SRS_v1.0.md`](Groundtruth_SRS_v1.0.md) | Full specification |
| [`FINDINGS.md`](FINDINGS.md) | Deviations and discoveries, accumulating |
| `Groundtruth_M*_Spec.md` / `_Summary.md` | Per-milestone specification and findings |
| [`data/README.md`](data/README.md) | What is in `data/`, and what is deliberately not |

---

## Reproducing M0

```bash
python scripts/fetch_rounds.py
python scripts/parse_rounds.py

git clone https://github.com/wikimedia/operations-mediawiki-config.git
python scripts/extract_treatment_dates.py --repo operations-mediawiki-config
```

The clone must be **full**. A blobless clone re-fetches per commit and does not
finish.

---

## What this project does not claim

- Not that the finding is new. Wikimedia measured this properly and published it
- Not that the observational estimate should be believed over the trial
- Not that the two numbers should match. They are different estimands, and §7 of
  the pre-registration says so in advance

The claim is narrower: that an honest observational design, committed before the
data, can be marked against a known answer — and that this one was.

---

**Author:** Muhammad Haris Khokhar
