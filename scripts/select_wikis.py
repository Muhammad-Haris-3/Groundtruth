"""Apply the inclusion and exclusion rules, and commit the panel.

Nothing here is a judgement. Every rule comes from PREREGISTRATION.md §4, fixed
before any data existed, or from FINDINGS.md, fixed before any outcome was
downloaded. This script only executes them, in a fixed order, and records which
rule removed each wiki.

The order matters for the audit, not the result: a wiki failing several rules is
attributed to the FIRST that catches it, so the exclusion table is deterministic
rather than depending on dict ordering.

    python scripts/fetch_volume.py && python scripts/select_wikis.py
"""

from __future__ import annotations

import csv
import statistics
import sys
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# PREREGISTRATION.md §3: the panel, and §4 I-2/I-3, the months either side.
PANEL_START = "2021-01"
PANEL_END = "2026-06"  # last complete month in the 2026-07 dump snapshot
MIN_PRE_MONTHS = 12
MIN_POST_MONTHS = 6
VOLUME_THRESHOLD = 200  # R-5 overrides via --threshold

# §4 E-1. The trial randomised within these ten, so their pre-period is already
# partly treated — and they are the benchmark this design predicts.
TRIAL = {"arwiki", "bnwiki", "cswiki", "viwiki", "ruwiki", "frwiki", "plwiki", "rowiki", "fawiki", "huwiki"}

# §4 E-2. Never fully deployed; a limited percentage test.
ENGLISH = {"enwiki"}

# FINDINGS F-2. Moved between rounds for reasons about their community, plus the
# Growth pilot wikis, which have staff attention by definition.
COMMUNITY_SELECTED = {"swwiki", "tumwiki", "eswiki"}


def months_between(start: str, end: str) -> int:
    """Whole months from `start` to `end`, both 'YYYY-MM'."""
    sy, sm = (int(x) for x in start.split("-"))
    ey, em = (int(x) for x in end.split("-"))
    return (ey - sy) * 12 + (em - sm)


def treatment_month(iso_date: str) -> str:
    return iso_date[:7]


def main() -> int:
    global VOLUME_THRESHOLD
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--threshold", type=int, default=VOLUME_THRESHOLD,
                    help="I-1 volume threshold; 200 is pre-registered, R-5 re-runs at 100 and 400")
    ap.add_argument("--panel-out", default="wiki_panel.csv")
    ap.add_argument("--exclusions-out", default="wiki_exclusions.csv")
    args = ap.parse_args()
    VOLUME_THRESHOLD = args.threshold

    treated = list(csv.DictReader((DATA / "treatment_dates.csv").open(encoding="utf-8")))

    volume: dict[str, dict[str, int]] = {}
    volume_path = DATA / "newcomer_volume.csv"
    if not volume_path.exists():
        print("run scripts/fetch_volume.py first", file=sys.stderr)
        return 1
    for row in csv.DictReader(volume_path.open(encoding="utf-8")):
        volume.setdefault(row["wiki"], {})[row["month"]] = int(row["new_accounts"])

    included: list[dict[str, str]] = []
    excluded: list[dict[str, str]] = []

    def drop(wiki: str, rule: str, detail: str = "") -> None:
        excluded.append({"wiki": wiki, "rule": rule, "detail": detail})

    # Panel size at the two sensitivity thresholds R-5 will re-estimate at,
    # counted alongside the pre-registered one so the dependence is visible now.
    survivors_at: dict[int, int] = {100: 0, 200: 0, 400: 0}

    for record in treated:
        wiki = record["wiki"]
        first_enabled = record["first_enabled"]

        if wiki in ENGLISH:
            drop(wiki, "E-2", "English Wikipedia, never fully deployed")
            continue
        if wiki in TRIAL:
            drop(wiki, "E-1", "trial wiki; pre-period already partly treated")
            continue
        if record.get("later_disabled") == "yes":
            drop(wiki, "F-6", "enabled then disabled; treatment not absorbing")
            continue
        if wiki in COMMUNITY_SELECTED:
            drop(wiki, "F-2", "moved for community interest or staff attention")
            continue
        if not first_enabled:
            drop(wiki, "I-4", "no treatment date")
            continue

        month = treatment_month(first_enabled)

        # §3: the deployment month itself is dropped as partially treated, so
        # the post-period starts the month after.
        pre_months = months_between(PANEL_START, month)
        post_months = months_between(month, PANEL_END)

        if pre_months < MIN_PRE_MONTHS:
            drop(wiki, "I-2", f"{pre_months} pre-treatment months in panel, need {MIN_PRE_MONTHS}")
            continue
        if post_months < MIN_POST_MONTHS:
            drop(wiki, "I-3", f"{post_months} post-treatment months in panel, need {MIN_POST_MONTHS}")
            continue

        series = volume.get(wiki)
        if not series:
            drop(wiki, "I-4", "no newcomer volume series from the Analytics API")
            continue

        # The twelve calendar months preceding the treatment month.
        #
        # A month absent from the API is ZERO, not unknown. The endpoint omits
        # months with no new accounts rather than returning 0 for them: guwwiki
        # returns eight months across seven years and not one of them is a zero,
        # because the other eighty-two had nobody register.
        #
        # Reading absence as missing data blamed I-2 — "not enough panel
        # history" — for 158 wikis that have plenty of history and no
        # newcomers. Those wikis should fail, and they should fail on I-1, which
        # is the rule about volume. The distinction costs nothing in the panel
        # and everything in the audit, which is the artefact that has to be
        # believable.
        window = []
        year, mon = (int(x) for x in month.split("-"))
        for step in range(1, MIN_PRE_MONTHS + 1):
            m = mon - step
            y = year
            while m <= 0:
                m += 12
                y -= 1
            window.append(series.get(f"{y:04d}-{m:02d}", 0))

        median = statistics.median(window)
        for threshold in survivors_at:
            if median >= threshold:
                survivors_at[threshold] += 1

        if median < VOLUME_THRESHOLD:
            drop(wiki, "I-1", f"median {median:.0f} new accounts/month, need {VOLUME_THRESHOLD}")
            continue

        included.append(
            {
                "wiki": wiki,
                "first_enabled": first_enabled,
                "treatment_month": month,
                "median_pre_new_accounts": f"{median:.0f}",
                "pre_months": str(pre_months),
                "post_months": str(post_months),
            }
        )

    included.sort(key=lambda r: (r["treatment_month"], r["wiki"]))
    with (DATA / args.panel_out).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "wiki",
                "first_enabled",
                "treatment_month",
                "median_pre_new_accounts",
                "pre_months",
                "post_months",
            ],
        )
        writer.writeheader()
        writer.writerows(included)

    excluded.sort(key=lambda r: (r["rule"], r["wiki"]))
    with (DATA / args.exclusions_out).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["wiki", "rule", "detail"])
        writer.writeheader()
        writer.writerows(excluded)

    cohorts: dict[str, int] = {}
    for row in included:
        cohorts[row["treatment_month"]] = cohorts.get(row["treatment_month"], 0) + 1

    print(f"candidates         {len(treated)}")
    print(f"INCLUDED           {len(included)}   -> data/{args.panel_out}")
    print(f"excluded           {len(excluded)}   -> data/wiki_exclusions.csv\n")

    by_rule: dict[str, int] = {}
    for row in excluded:
        by_rule[row["rule"]] = by_rule.get(row["rule"], 0) + 1
    for rule, count in sorted(by_rule.items()):
        print(f"  {rule}  {count:>4}")

    print(f"\ntreatment cohorts among the included: {len(cohorts)}")
    for month, count in sorted(cohorts.items()):
        print(f"  {month}  {count:>3} wikis")

    print("\nI-1 sensitivity (wikis clearing each threshold, other rules applied):")
    for threshold, count in sorted(survivors_at.items()):
        marker = "  <- pre-registered" if threshold == VOLUME_THRESHOLD else ""
        print(f"  >= {threshold:>3}/month   {count:>3}{marker}")

    # B-4, and the M1 kill criterion.
    if len(included) < 20 or len(cohorts) < 3:
        print(f"\nKILL CRITERION MET: {len(included)} wikis, {len(cohorts)} cohorts")
        print("A staggered design needs both. See Groundtruth_M1_Spec.md §5.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
