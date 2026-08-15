# data/

Nothing in here is an outcome. Everything is administrative: which wiki was
treated, and when. Outcome data (`mediawiki_history`) has not been downloaded —
see the top of [`../PREREGISTRATION.md`](../PREREGISTRATION.md).

| Path | What it is |
|---|---|
| `raw/phabricator/*.html` | The nineteen deployment task pages, exactly as fetched |
| `round_wikis.csv` | Which wikis each deployment round names |
| `round_date_candidates.csv` | Sentences from those pages that propose a date |

The raw HTML is committed rather than ignored. Phabricator pages accumulate
comments, so re-fetching next month gives different bytes; a parser can only be
checked against the input it actually read.

## Status: the wiki list is usable, the dates are not

`round_wikis.csv` holds **276 distinct wikis across rounds 4–18**, extracted from
the checkbox list in each task description. That part is mechanical and
verifiable.

**No treatment dates have been established.** Only 13 date-bearing sentences were
recovered across eighteen rounds, and most rounds yield none. The dates live in
prose, among scheduling questions that were never acted on and pasted log
output. `round_date_candidates.csv` is evidence to read, not an answer.

Treatment timing *is* the design. A wiki dated a month late has its first
treated month scored as untreated. Nothing here will be promoted to a treatment
date on the strength of a regex.

## The dates come from the configuration, not the discussion

`wmf-config/ext-GrowthExperiments.php` in
[operations/mediawiki-config](https://github.com/wikimedia/operations-mediawiki-config)
holds `wgGELinkRecommendationsFrontendEnabled` as a per-wiki map:

```php
'wgGELinkRecommendationsFrontendEnabled' => [
    'default' => false,
    'abwiki' => true,
    'aswiki' => false, // T344319
```

This is the switch itself rather than a description of it, and its git history
dates every flip. Two things make it the better source:

1. **It records reversals.** `aswiki => false` means Assamese had the feature and
   then had it taken away. A unit that is treated and then untreated breaks the
   staggered-adoption assumption the estimator rests on, and no round task says
   so.
2. **It is per-wiki**, so wikis deployed off-schedule are not hidden inside a
   round's summary.

### What blocks it

The setting was moved into its own file on 2023-05-20 ("Migrate GrowthExperiments
config to its own file"), so `git log --follow` on that file reports every wiki
as changed on that single date. The real history before it is in
`wmf-config/InitialiseSettings.php` — 13,388 commits — and recovering it needs a
pickaxe (`git log -S`) over a **full** clone. A blobless clone has to fetch blobs
per commit and does not finish.

Both files must be read, and the two histories joined at the migration commit.

## Open questions, recorded rather than resolved

| # | Question |
|---|---|
| Q-1 | **Three wikis appear in two rounds each** — `as` (4, 5), `hy` (9, 11), `ky` (10, 11). Each has two candidate treatment dates and at least one is wrong |
| Q-2 | **Rounds 2 and 3 yield no wikis.** Their descriptions are not the checkbox list every later round uses |
| Q-3 | **Round 14 breaks the alphabet.** Rounds run `a…`, `b…`, `c…`, `d–e`, `f–g`, `h–j`, `k`, `l`, `m`, `n–o`, then round 14 is `s, w, x, y` before round 15 returns to `q–r`. The alphabetical ordering is the identifying assumption of §2, so this needs an explanation, not a patch |
| Q-4 | **T371600** deploys `novwiki, nrmwiki, nvwiki` outside the numbered rounds, in prose only |
| Q-5 | Round 18 is `de` and `en`. English is excluded by E-2; German is not, and was deployed alongside it |

Q-3 is the one that matters. If round 14 was ordered by something other than the
alphabet — model readiness, wiki size, a team's convenience — then timing is not
as-good-as-random for those wikis, and §8 R-6 is the test that has to catch it.
