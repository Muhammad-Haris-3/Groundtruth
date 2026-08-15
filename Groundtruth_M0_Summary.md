# Groundtruth — M0 Summary

**Completed:** 2026-08-16
**Specification:** [`Groundtruth_M0_Spec.md`](Groundtruth_M0_Spec.md)

---

## 1. The question M0 existed to answer

> Can it be established, for each wiki, that Add a Link was switched on — and on
> exactly which date — from a source that does not depend on the outcome?

**Yes.** 300 wikis, 20 distinct dates, 2021-01-25 to 2025-12-11, each traceable
to a named commit, and independently corroborated.

The project continues to M1.

## 2. What was built

| Artefact | Contents |
|---|---|
| `PREREGISTRATION.md` | The design, committed alone, before any data existed |
| `scripts/fetch_rounds.py` | Caches the 19 Phabricator pages; fetch separated from parse |
| `scripts/parse_rounds.py` | Round membership and date-bearing sentences |
| `scripts/extract_treatment_dates.py` | Flag state reconstructed at 4,677 commits |
| `data/treatment_dates.csv` | Per wiki: first enabled, commit, whether later disabled |
| `data/flag_events.csv` | Every state change, with its commit and subject |
| `data/round_wikis.csv` | 276 wikis, intended, by round |
| `FINDINGS.md` | Seven findings, F-1 to F-7 |

## 3. Findings that changed the design

Four of the seven changed what the project will do.

### The rounds are not the treatment (F-3)

> "15/16 models were trained successfully in the 14th round of wikis."
> "we published datasets for all 12/16 models that passed the evaluation."

A wiki can be listed in a round and never receive the feature, because Add a Link
needs a trained model that passes evaluation. **Four of sixteen did not.**

Had round membership been used as the treatment variable — the obvious choice,
and the one the project was proposed with — untreated wikis would have been
scored as treated from the round date onward, biasing the estimate toward zero
with nothing to indicate it.

### Two wikis were treated early because they wanted it (F-2)

> "I moved Tumbuka Wikipedia (tum) to an earlier batch as they are interested by
> the feature."
> "I moved Swahili Wikipedia from a later group as we plan to collaborate with
> them."

against the harmless kind:

> "I moved akwiki to the next round, hopefully it won't be forgotten twice! ;)"

Being forgotten is unrelated to a wiki's newcomers. Being moved up because the
community is enthusiastic, or because staff plan to work with them, is selection
on something that moves newcomer retention by itself and in the same direction as
the treatment.

`sw` and `tum` are excluded. Administrative moves are retained.

### Seven wikis were switched off again (F-6)

`ar`, `as`, `de`, `gan`, `hyw`, `krc`, `ru`.

Callaway–Sant'Anna assumes treatment is absorbing. These are not, and no round
task mentions it. Four would otherwise have entered the panel as ordinary
staggered adopters.

### Treatment intensity varies with wiki size (F-4)

> "the models produce few results in the mentioned wikis because those languages
> have few articles"

Even where switched on, small wikis got a model surfacing fewer suggestions. The
result is an effect of *deploying* the feature, not of a newcomer *using* it —
another reason to expect a figure below the trial's.

## 4. What was measured

### Treatment dates

| | |
|---|---|
| Wikis ever enabled | 300 |
| Distinct enable dates | 20 |
| Range | 2021-01-25 … 2025-12-11 |
| Flag state changes | 331 |
| Enabled then disabled | 7 |
| Config commits examined | 4,677 |

### The two sources against each other (A-4)

**Round 8, task states 12 April 2023.** 18 of 22 listed wikis enabled on exactly
that date. All four exceptions documented:

| Wiki | Why it differs |
|---|---|
| `gor` | Task: "except for gorwiki which will be deployed within T308134 on May 17th" — config enables it 2023-05-17 |
| `fy` | T325521: model training threw `UnicodeEncodeError`; never switched on |
| `gan` | Enabled then disabled |
| `fiu-vro` | Present, under database name `fiu_vro` |

**Round 9, task states 17 May 2023.** 17 of 21 match, plus `gor` arriving from
round 8. Two of the four absent — `ik` and `jbo` — are recorded in that task as
excluded for technical issues.

Two independent records agreeing on the dates, and on which wikis departed from
them, is the strongest evidence available that the treatment variable is right.

### Order of treatment (M0-T5)

Rounds are assigned by **alphabetical position of the language code**. Round 8 is
`ff…gv`, round 9 is `ha…jv`. Round 14 looked like a violation and is not: it is
the tail of the alphabet, `sw…zu`, taken before rounds 15–17 filled `q`–`t`.
Group membership stays alphabetical; only the order of groups was permuted.

The identifying assumption survives at round level. It fails for the two
individual wikis in F-2, which is why they are excluded.

## 5. Two defects, and what each nearly cost

### Author date instead of committer date

The first extraction reported 23 wikis enabled in early 2020 — before the flag
existed. The dates came from commits like `368e27930` ("Drop the 'cloudadmin'
user group", authored 2020-02-27, **landed 2022-01-19**) and `675a801f6` ("Drop
CodeReview, Part II", authored 2020-04-29, **landed 2022-05-23**). Long-lived
patches, unrelated to Growth, that happened to be where those wikis were first
observed.

The visible symptom was an impossible date. The dangerous one was silent: the
state machine sorts commits into order, so a mis-sorted history compares every
state against the wrong predecessor. Event count fell from **2,755 to 331** once
sorted by committer timestamp — the surplus was thrash.

Cost had it survived: treatment dates wrong by up to two years, on large wikis,
with no error raised.

### Parsing tables that were not tables

The first round parser matched HTML `<table>` elements and returned two rows in
total, one of which was a git branch called `master`. The lists are checkbox
items with a literal tab, formatted inconsistently across a decade — tab in most
rounds, space in round 18, `[x]` prefixes in round 7, a trailing note after the
code in round 17, database names in rounds 4 and 5.

Cost had it gone unnoticed: silent under-collection, and no cross-check on the
treatment dates at all.

## 6. What was deliberately not done

- **No outcome data was downloaded.** The `mediawiki_history` dumps remain
  untouched, and `.gitignore` names their directory before it exists
- **The pre-registration was not edited.** An ambiguity found in its own §2/§4
  wording is recorded as F-5 and resolved by taking the narrower reading
- **The disagreements were not reconciled away.** `data/round_wikis.csv` remains
  the intended list and `data/treatment_dates.csv` the actual one; they are
  compared, not merged

## 7. Acceptance criteria

| # | Criterion | Result |
|---|---|---|
| A-1 | Pre-registration commit contains no other file | ✅ `git ls-tree` at `0ba9b80` shows one file |
| A-2 | Every enable date traceable to a commit | ✅ Commit column in `treatment_dates.csv` |
| A-3 | Reversals identified | ✅ 7 wikis, `later_disabled` column |
| A-4 | Two sources compared, disagreements explained | ✅ Rounds 8 and 9 above |
| A-5 | No date precedes the flag | ✅ Earliest 2021-01-25; flag introduced 2021-01-20 |
| A-6 | Community-motivated moves excluded | ✅ `sw`, `tum` |

## 8. Carried into M1

| # | Item |
|---|---|
| 1 | Normalise `fiu-vro` ↔ `fiu_vro` and the `wiki` suffix before joining sources (F-7) |
| 2 | Apply exclusions: E-1 to E-5, plus F-2 (`sw`, `tum`, Spanish as a pilot wiki) and F-6 (7 reversals) |
| 3 | Resolve `as`, `hy`, `ky` appearing in two rounds each — `as` is already excluded as a reversal |
| 4 | Rounds 2 and 3 yield no wikis from Phabricator; the config covers them, so this is a cross-check gap, not a treatment gap |
| 5 | `T371600` adds `nov`, `nrm`, `nv` outside the numbered rounds |
| 6 | Apply I-1 (median ≥200 new accounts/month) and commit the wiki list **before** any outcome download |
