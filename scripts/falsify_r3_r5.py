"""R-3 and R-5 — the two tests that needed the second extraction pass.

R-3 asks whether the design finds an effect where there cannot be one: on the
editing of accounts more than a year old, who are not offered the feature.

R-5 asks how much the answer depends on I-1, the volume threshold that
PREREGISTRATION.md §4 fixed at 200 and described as arbitrary at the margin.

    python scripts/falsify_r3_r5.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import (  # noqa: E402
    NON_ALPHABETICAL,
    PRIMARY,
    Grid,
    _aggregate,
    att_gt,
    bootstrap,
    build_frame,
)

RESULTS = Path(__file__).resolve().parent.parent / "results"

# The second pass carries every wiki that clears the loosest threshold, so all
# three arms read one extraction and differ only in which wikis they keep.
OUTCOMES_FILE = "outcomes_t100.csv"


def estimate(frame, outcome: str, draws: int, seed: int) -> dict:
    grid = Grid(frame, outcome)
    rel, att, n = att_gt(grid)
    if rel.size == 0:
        return {"error": "no cells"}
    rng = np.random.default_rng(seed)
    boot, _ = bootstrap(grid, draws, rng)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    return {
        "att": _aggregate(rel, att, n),
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "excludes_zero": bool(not (lo <= 0 <= hi)),
        "wikis": int(frame["wiki"].nunique()),
        "cohorts": int(frame["g"].nunique()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20260816)
    args = parser.parse_args()

    report: dict = {"draws": args.draws, "seed": args.seed}

    # ---- R-3 -------------------------------------------------------------
    # The pre-registration says "total namespace-0 edits by accounts older than
    # one year" and does not name a transformation. Counts here span orders of
    # magnitude across wikis, so both the raw count and log1p are reported —
    # picking one after seeing which is null would be choosing the answer.
    print("=== R-3 placebo outcome: editors more than a year old ===")
    frame = build_frame(OUTCOMES_FILE, "wiki_panel.csv")
    frame["r3_log"] = np.log1p(frame["r3_established_edits"])
    r3: dict = {}
    for name, sample in (
        ("full", frame),
        ("alphabetical_R8", frame[~frame["wiki"].isin(NON_ALPHABETICAL)].copy()),
    ):
        r3[name] = {}
        for label, column in (("count", "r3_established_edits"), ("log1p", "r3_log")):
            result = estimate(sample, column, args.draws, args.seed)
            r3[name][label] = result
            verdict = "FINDS AN EFFECT" if result.get("excludes_zero") else "null, as it should be"
            print(
                f"  {name:<16} {label:<6} ATT {result['att']:+.4f}"
                f"  [{result['ci_lo']:+.4f}, {result['ci_hi']:+.4f}]  {verdict}"
            )
    report["R3_placebo_outcome"] = r3

    # ---- R-5 -------------------------------------------------------------
    print("\n=== R-5 sensitivity to the I-1 volume threshold ===")
    r5: dict = {}
    for threshold, panel_file in ((100, "wiki_panel_t100.csv"), (200, "wiki_panel.csv"), (400, "wiki_panel_t400.csv")):
        sample = build_frame(OUTCOMES_FILE, panel_file)
        result = estimate(sample, PRIMARY, args.draws, args.seed)
        subset = sample[~sample["wiki"].isin(NON_ALPHABETICAL)].copy()
        result_r8 = estimate(subset, PRIMARY, args.draws, args.seed)
        r5[str(threshold)] = {"full": result, "alphabetical_R8": result_r8}
        mark = "  <- pre-registered" if threshold == 200 else ""
        note = "  (19 wikis, below the M1 kill threshold of 20 — underpowered by construction)" if threshold == 400 else ""
        print(f"  threshold {threshold:>3}  {result['wikis']:>2} wikis, {result['cohorts']:>2} cohorts{mark}{note}")
        print(f"     full   ATT {result['att']:+.5f} [{result['ci_lo']:+.5f}, {result['ci_hi']:+.5f}]"
              f"  {'excludes 0' if result['excludes_zero'] else 'includes 0'}")
        print(f"     R-8    ATT {result_r8['att']:+.5f} [{result_r8['ci_lo']:+.5f}, {result_r8['ci_hi']:+.5f}]"
              f"  {'excludes 0' if result_r8['excludes_zero'] else 'includes 0'}")
    report["R5_threshold"] = r5

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "falsification_r3_r5.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("\n-> results/falsification_r3_r5.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
