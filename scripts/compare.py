"""The comparison against the trial. Permitted only now.

PREREGISTRATION.md §9 fixed the order: the estimate is committed first, in a
commit that precedes any file referencing the trial's figures analytically. That
happened at M3 (e71b6cc) and M4 (cb02699). The git history is the evidence.

The comparison is DESCRIPTIVE. §9 forbids a test on the difference, because
these are different estimands measured on different wikis over a different
period. Placing them side by side asks how close an honest observational design
gets. It does not assert they should be equal.

    python scripts/compare.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import NON_ALPHABETICAL, PRIMARY, build_frame  # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"

# The published randomised trial: 10 wikis, 130,179 accounts, 27 May - 14 Oct 2021.
TRIAL = {
    "activation": {"control": 0.207, "treated": 0.242},
    "retention": {"control": 0.029, "treated": 0.034},
    "edits_per_newcomer": {"control": 0.319, "treated": 0.378},
    "revert_rate": {"control": 0.267, "treated": 0.238},
}


def base_rate(frame: pd.DataFrame, outcome: str) -> float:
    """Mean outcome on treated wikis in the twelve months BEFORE treatment.

    The denominator for turning a percentage-point effect into a relative one.
    It must be the pre-treatment level, not the panel average: the panel average
    already contains whatever the treatment did.
    """
    pre = frame[(frame["rel"] < 0) & (frame["rel"] >= -12)]
    return float(pre[outcome].mean())


def main() -> int:
    estimates = json.loads((RESULTS / "estimates.json").read_text(encoding="utf-8"))
    frame = build_frame()

    rows = []
    for name, label in (
        ("full", "Full panel (31 wikis)"),
        ("alphabetical_R8", "Alphabetically-timed only (20 wikis)"),
    ):
        block = estimates["samples"][name]["outcomes"][PRIMARY]
        sample = frame if name == "full" else frame[~frame["wiki"].isin(NON_ALPHABETICAL)]
        base = base_rate(sample, PRIMARY)
        rows.append(
            {
                "sample": label,
                "att_pp": block["att"] * 100,
                "ci_lo_pp": block["ci_lo"] * 100,
                "ci_hi_pp": block["ci_hi"] * 100,
                "base_rate": base,
                "relative_pct": block["att"] / base * 100,
                "rel_lo_pct": block["ci_lo"] / base * 100,
                "rel_hi_pct": block["ci_hi"] / base * 100,
                "excludes_zero": not (block["ci_lo"] <= 0 <= block["ci_hi"]),
            }
        )

    t = TRIAL["activation"]
    trial_pp = (t["treated"] - t["control"]) * 100
    trial_rel = (t["treated"] - t["control"]) / t["control"] * 100

    print("=== Activation: the trial against this design ===\n")
    print(f"{'':<38}{'effect (pp)':>14}{'base':>9}{'relative':>11}")
    print(f"{'Randomised trial (10 wikis)':<38}{trial_pp:>+14.2f}{t['control']:>9.3f}{trial_rel:>+10.1f}%")
    for r in rows:
        mark = "" if r["excludes_zero"] else "   (includes zero)"
        print(f"{r['sample']:<38}{r['att_pp']:>+14.2f}{r['base_rate']:>9.3f}{r['relative_pct']:>+10.1f}%{mark}")

    print("\n=== The uncomfortable part ===")
    full = rows[0]
    subset = rows[1]
    print(f"  The CONTAMINATED estimate lands at {full['relative_pct']:+.1f}% against the trial's {trial_rel:+.1f}%")
    print(f"  The DEFENSIBLE estimate lands at   {subset['relative_pct']:+.1f}%, and cannot be distinguished from zero")
    print(f"  Gap, contaminated vs trial: {abs(full['relative_pct'] - trial_rel):.1f} points")
    print(f"  Gap, defensible   vs trial: {abs(subset['relative_pct'] - trial_rel):.1f} points")

    report = {
        "trial": {"effect_pp": trial_pp, "relative_pct": trial_rel, "control": t["control"]},
        "estimates": rows,
        "note": (
            "Descriptive comparison only. Different estimands, different wikis, "
            "different period. No test is applied to the difference (PREREGISTRATION.md §9)."
        ),
    }
    (RESULTS / "comparison.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("\n-> results/comparison.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
