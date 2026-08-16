"""The falsification tests. Each is run and published whatever it shows.

R-1 is the kill criterion, not a robustness check: if the joint test that all
pre-treatment leads are zero rejects, no causal estimate is published and the
project reports the failure instead.

    python scripts/falsify.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import (  # noqa: E402
    NON_ALPHABETICAL,
    OUTCOMES,
    PRIMARY,
    Grid,
    _aggregate,
    att_gt,
    bootstrap,
    build_frame,
)

RESULTS = Path(__file__).resolve().parent.parent / "results"
DATA = Path(__file__).resolve().parent.parent / "data"


def event_draws(frame: pd.DataFrame, outcome: str, draws: int, seed: int):
    """Bootstrap distribution of each event-time coefficient."""
    grid = Grid(frame, outcome)
    rng = np.random.default_rng(seed)
    _, events = bootstrap(grid, draws, rng)
    rel, att, n = att_gt(grid)
    point = {}
    for r in np.unique(rel):
        mask = rel == r
        point[int(r)] = float(np.average(att[mask], weights=n[mask]))
    return point, events


def r1_pretrends(frame: pd.DataFrame, outcome: str, draws: int, seed: int, lo=-12, hi=-2) -> dict:
    """Joint test that every pre-treatment lead is zero. THE KILL CRITERION.

    A Wald statistic on the lead coefficients, with the covariance taken from the
    bootstrap draws, and a p-value from the bootstrap's own null: the draws are
    recentred on the point estimate, so the reference distribution is what the
    statistic looks like when the leads really are zero.

    Testing the leads one at a time instead would be the wrong test — eleven
    pointwise intervals produce roughly one excursion by chance, and a design is
    not condemned or acquitted by whichever lead happened to wander.
    """
    point, events = event_draws(frame, outcome, draws, seed)
    keys = [r for r in sorted(events) if lo <= r <= hi and r in point]
    if len(keys) < 2:
        return {"error": "too few leads"}

    matrix = np.array([events[r] for r in keys])          # leads x draws
    theta = np.array([point[r] for r in keys])
    centred = matrix - matrix.mean(axis=1, keepdims=True)
    cov = np.cov(centred)
    cov += np.eye(len(keys)) * 1e-12                       # numerical floor

    inv = np.linalg.pinv(cov)
    stat = float(theta @ inv @ theta)

    null = []
    for d in range(matrix.shape[1]):
        v = centred[:, d]
        null.append(float(v @ inv @ v))
    p = float(np.mean(np.array(null) >= stat))

    return {
        "leads": keys,
        "coefficients": [float(point[r]) for r in keys],
        "wald": stat,
        "p_value": p,
        "rejects_at_05": bool(p < 0.05),
        "draws": int(matrix.shape[1]),
    }


def r2_placebo_timing(frame: pd.DataFrame, outcome: str, draws: int, seed: int, shift=18) -> dict:
    """Shift every treatment date back 18 months and keep only the real pre-period.

    Nothing had happened yet. An effect here means the estimator finds effects
    where there are none.
    """
    fake = frame[frame["t"] < frame["g"]].copy()
    fake["g"] = fake["g"] - shift
    fake = fake[fake["g"] > fake["t"].min()]
    fake["treated"] = (fake["t"] > fake["g"]).astype(int)
    if fake["g"].nunique() < 2 or fake.empty:
        return {"error": "insufficient pre-period"}
    grid = Grid(fake, outcome)
    rel, att, n = att_gt(grid)
    if rel.size == 0:
        return {"error": "no cells"}
    rng = np.random.default_rng(seed)
    boot, _ = bootstrap(grid, draws, rng)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    att_hat = _aggregate(rel, att, n)
    return {
        "att": float(att_hat),
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "excludes_zero": bool(not (lo <= 0 <= hi)),
    }


def r4_leave_one_cohort_out(frame: pd.DataFrame, outcome: str) -> list[dict]:
    """Drop each treatment cohort in turn. A result resting on one cohort is one finding."""
    out = []
    for cohort in sorted(frame.loc[frame["g"] > 0, "g"].unique()):
        subset = frame[frame["g"] != cohort]
        if subset["g"].nunique() < 2:
            continue
        grid = Grid(subset, outcome)
        rel, att, n = att_gt(grid)
        if rel.size == 0:
            continue
        out.append(
            {
                "dropped_cohort": int(cohort),
                "wikis_dropped": int(frame.loc[frame["g"] == cohort, "wiki"].nunique()),
                "att": _aggregate(rel, att, n),
            }
        )
    return out


def r6_alphabetical_balance(frame: pd.DataFrame) -> dict:
    """Is treatment timing related to what a wiki looked like beforehand?

    Under §2 the answer should be no: position in the alphabet decides timing,
    and the alphabet knows nothing about newcomer retention. Three pre-treatment
    characteristics are regressed on the treatment month.
    """
    import statsmodels.api as sm

    rows = []
    for wiki, block in frame.groupby("wiki"):
        g = block["g"].iloc[0]
        pre = block[block["t"] < g]
        if len(pre) < 12:
            continue
        recent = pre.sort_values("t").tail(12)
        early = pre.sort_values("t").head(12)
        rows.append(
            {
                "wiki": wiki,
                "g": g,
                "level": recent[PRIMARY].mean(),
                "trend": recent[PRIMARY].mean() - early[PRIMARY].mean(),
                "volume": np.log1p(block["accounts"].mean()),
            }
        )
    table = pd.DataFrame(rows)
    result = {}
    for characteristic in ("level", "trend", "volume"):
        model = sm.OLS(table[characteristic], sm.add_constant(table["g"])).fit()
        result[characteristic] = {
            "slope_per_month": float(model.params["g"]),
            "p_value": float(model.pvalues["g"]),
            "significant_at_05": bool(model.pvalues["g"] < 0.05),
        }
    result["n_wikis"] = int(len(table))
    return result


def r7_anticipation(frame: pd.DataFrame, outcome: str, draws: int, seed: int) -> dict:
    """The three months before treatment, tested on their own."""
    return r1_pretrends(frame, outcome, draws, seed, lo=-3, hi=-1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20260816)
    args = parser.parse_args()

    frame = build_frame()
    samples = {
        "full": frame,
        "alphabetical_R8": frame[~frame["wiki"].isin(NON_ALPHABETICAL)].copy(),
        # Not one of the seven. Added in M4 to separate contamination from
        # sample size, and recorded as an addition rather than presented as
        # though it had always been planned.
        "excluded_eleven": frame[frame["wiki"].isin(NON_ALPHABETICAL)].copy(),
    }

    report: dict = {"draws": args.draws, "seed": args.seed, "samples": {}}

    for name, sample in samples.items():
        print(f"=== {name}: {sample['wiki'].nunique()} wikis, {sample['g'].nunique()} cohorts ===")
        block: dict = {"wikis": int(sample["wiki"].nunique())}

        r1 = r1_pretrends(sample, PRIMARY, args.draws, args.seed)
        block["R1_pretrends"] = r1
        if "error" in r1:
            print(f"  R-1  {r1['error']}")
        else:
            verdict = "REJECTS — kill criterion" if r1["rejects_at_05"] else "passes"
            print(f"  R-1  Wald {r1['wald']:.2f}  p={r1['p_value']:.3f}  {verdict}")

        r2 = r2_placebo_timing(sample, PRIMARY, args.draws, args.seed)
        block["R2_placebo_timing"] = r2
        if "error" in r2:
            print(f"  R-2  {r2['error']}")
        else:
            print(f"  R-2  placebo ATT {r2['att']:+.5f} [{r2['ci_lo']:+.5f}, {r2['ci_hi']:+.5f}]"
                  f"  {'FINDS AN EFFECT' if r2['excludes_zero'] else 'null, as it should be'}")

        r4 = r4_leave_one_cohort_out(sample, PRIMARY)
        block["R4_leave_one_out"] = r4
        if r4:
            atts = [x["att"] for x in r4]
            print(f"  R-4  ATT range across drops: {min(atts):+.5f} .. {max(atts):+.5f}")

        r7 = r7_anticipation(sample, PRIMARY, args.draws, args.seed)
        block["R7_anticipation"] = r7
        if "error" not in r7:
            print(f"  R-7  Wald {r7['wald']:.2f}  p={r7['p_value']:.3f}"
                  f"  {'ANTICIPATION' if r7['rejects_at_05'] else 'none'}")

        if name == "full":
            r6 = r6_alphabetical_balance(sample)
            block["R6_balance"] = r6
            for k in ("level", "trend", "volume"):
                v = r6[k]
                print(f"  R-6  {k:<7} slope {v['slope_per_month']:+.6f}/month  p={v['p_value']:.3f}"
                      f"  {'IMBALANCED' if v['significant_at_05'] else 'balanced'}")

        # The headline for this sample, repeated so the tests sit beside it.
        grid = Grid(sample, PRIMARY)
        rel, att, n = att_gt(grid)
        rng = np.random.default_rng(args.seed)
        boot, _ = bootstrap(grid, args.draws, rng)
        lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
        block["att"] = {"att": _aggregate(rel, att, n), "ci_lo": float(lo), "ci_hi": float(hi)}
        print(f"  ATT  {block['att']['att']:+.5f} [{lo:+.5f}, {hi:+.5f}]\n")

        report["samples"][name] = block

    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "falsification.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("-> results/falsification.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
