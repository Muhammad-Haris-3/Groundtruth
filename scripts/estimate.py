"""Join treatment onto the outcome panel and estimate the effect.

Produces a number. Does NOT decide whether the number may be called causal —
that is M4, and R-1 can refuse it. Nothing here compares anything to the trial;
§9 of the pre-registration forbids that until the estimate is committed.

    python scripts/estimate.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
RESULTS = Path(__file__).resolve().parent.parent / "results"

OUTCOMES = ["o1_activation", "o2_retention", "o3_edits_per_account", "o4_revert_rate"]
PRIMARY = "o1_activation"

# FINDINGS F-8. The wikis whose treatment month was set by the alphabetical
# sweep, as against the Growth expansion set and the two held back for size.
NON_ALPHABETICAL = {
    "cawiki", "hewiki", "hiwiki", "kowiki", "nowiki", "ptwiki",
    "simplewiki", "svwiki", "ukwiki",   # expansion set, in no round
    "jawiki", "zhwiki",                  # enabled years after their nominal round
}


def month_index(series: pd.Series) -> pd.Series:
    """'2023-04' -> integer months since 2021-01, which the estimator wants."""
    year = series.str.slice(0, 4).astype(int)
    month = series.str.slice(5, 7).astype(int)
    return (year - 2021) * 12 + (month - 1)


def build_frame(outcomes_file: str = "outcomes.csv", panel_file: str = "wiki_panel.csv") -> pd.DataFrame:
    """The estimation frame. Defaults are the committed M2 panel and M1 wiki list.

    Parameterised for R-5, which re-runs the whole selection at other I-1
    thresholds, and for R-3, whose placebo outcome only exists in the second
    extraction pass.
    """
    outcomes = pd.read_csv(DATA / outcomes_file, dtype={"month": str})
    panel = pd.read_csv(DATA / panel_file, dtype={"treatment_month": str})
    outcomes = outcomes[outcomes["wiki"].isin(set(panel["wiki"]))]

    frame = outcomes.merge(
        panel[["wiki", "treatment_month"]], on="wiki", how="inner", validate="many_to_one"
    )
    frame["t"] = month_index(frame["month"])
    frame["g"] = month_index(frame["treatment_month"])

    # §3: the treatment month is partially treated — a wiki switched on mid-month
    # has that month's cohort of newcomers split across both states — so it is
    # dropped rather than assigned to either side.
    dropped = int((frame["t"] == frame["g"]).sum())
    frame = frame[frame["t"] != frame["g"]].copy()

    frame["treated"] = (frame["t"] > frame["g"]).astype(int)
    frame["rel"] = frame["t"] - frame["g"]
    frame.attrs["dropped_treatment_months"] = dropped
    return frame


class Grid:
    """The panel as a wiki x time matrix, so a bootstrap draw is an index.

    The first version rebuilt a DataFrame per draw with pd.concat and filtered
    it with boolean masks inside a double loop. It was correct and far too slow
    to reach the thousand draws §6 pre-registers — and quietly settling for
    fewer draws because the code is slow is a specification changed by
    convenience.
    """

    def __init__(self, frame: pd.DataFrame, outcome: str):
        wide = frame.pivot_table(index="wiki", columns="t", values=outcome, aggfunc="mean")
        self.wikis = wide.index.to_numpy()
        self.times = wide.columns.to_numpy()
        self.y = wide.to_numpy(dtype=float)                       # wiki x time
        self.t_pos = {int(t): i for i, t in enumerate(self.times)}
        g_map = frame.groupby("wiki")["g"].first()
        self.g = g_map.reindex(wide.index).to_numpy(dtype=float)  # per wiki


def att_gt(grid: Grid, rows: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Callaway–Sant'Anna ATT(g,t) against NOT-YET-TREATED comparisons.

    Every wiki here is eventually treated, so there is no never-treated group
    and none is manufactured by quietly dropping late adopters. For a cohort g
    at time t the comparison is every wiki not yet treated at t.

    Each cell is the 2x2 difference in differences: the change from g-1 to t for
    cohort g, minus the same change for the not-yet-treated.

    Returns (rel, att, n_treated) over the cells that could be formed.
    """
    y = grid.y if rows is None else grid.y[rows]
    g = grid.g if rows is None else grid.g[rows]

    rel_out, att_out, n_out = [], [], []
    for cohort in np.unique(g):
        base = int(cohort) - 1
        if base not in grid.t_pos:
            continue
        b = grid.t_pos[base]
        treated = g == cohort
        if not treated.any():
            continue
        for t_val, j in grid.t_pos.items():
            if t_val == base or t_val == cohort:
                continue
            control = g > max(t_val, base)
            if not control.any():
                continue
            dt = y[treated, j] - y[treated, b]
            dc = y[control, j] - y[control, b]
            dt = dt[~np.isnan(dt)]
            dc = dc[~np.isnan(dc)]
            if dt.size == 0 or dc.size == 0:
                continue
            rel_out.append(t_val - int(cohort))
            att_out.append(dt.mean() - dc.mean())
            n_out.append(dt.size)
    return np.array(rel_out), np.array(att_out), np.array(n_out, dtype=float)


def _aggregate(rel: np.ndarray, att: np.ndarray, n: np.ndarray) -> float:
    post = rel > 0
    if not post.any():
        return float("nan")
    return float(np.average(att[post], weights=n[post]))


def bootstrap(grid: Grid, draws: int, rng: np.random.Generator):
    """Bootstrap over WIKIS, which is the unit of treatment.

    Resampling wiki-months instead would treat one wiki's 66 months as 66
    independent observations, understate the standard error several-fold, and
    make everything look significant.
    """
    count = len(grid.wikis)
    overall = []
    events: dict[int, list[float]] = {}
    for _ in range(draws):
        rows = rng.integers(0, count, size=count)
        rel, att, n = att_gt(grid, rows)
        if rel.size == 0:
            continue
        overall.append(_aggregate(rel, att, n))
        for r in np.unique(rel):
            if -12 <= r <= 12:
                mask = rel == r
                events.setdefault(int(r), []).append(float(np.average(att[mask], weights=n[mask])))
    return np.array([v for v in overall if not np.isnan(v)]), events


def summarise(frame: pd.DataFrame, outcome: str, draws: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    grid = Grid(frame, outcome)
    rel, att, n = att_gt(grid)
    point = _aggregate(rel, att, n)
    n_post = int((rel > 0).sum())

    boot, events = bootstrap(grid, draws, rng)
    lo, hi = (np.percentile(boot, [2.5, 97.5]) if len(boot) else (float("nan"), float("nan")))

    # Simultaneous bands: one critical value covering the whole event study at
    # once. Twelve pointwise 95% intervals produce roughly one excursion by
    # chance, and that excursion gets read as a pre-trend.
    event_rows = []
    if events:
        centres = {r: float(np.mean(v)) for r, v in events.items()}
        scales = {r: float(np.std(v, ddof=1)) or 1e-12 for r, v in events.items()}
        rel_keys = sorted(events)
        draws_n = min(len(v) for v in events.values())
        sup = []
        for d in range(draws_n):
            sup.append(max(abs(events[r][d] - centres[r]) / scales[r] for r in rel_keys))
        crit = float(np.percentile(sup, 95)) if sup else float("nan")
        for r in rel_keys:
            event_rows.append(
                {
                    "rel": r,
                    "att": centres[r],
                    "se": scales[r],
                    "lo": centres[r] - crit * scales[r],
                    "hi": centres[r] + crit * scales[r],
                }
            )

    return {
        "outcome": outcome,
        "att": point,
        "ci_lo": float(lo),
        "ci_hi": float(hi),
        "n_cells": n_post,
        "n_wikis": int(frame["wiki"].nunique()),
        "bootstrap_draws": int(len(boot)),
        "event_study": event_rows,
    }


def goodman_bacon(frame: pd.DataFrame, outcome: str) -> dict:
    """Split the TWFE estimand into its 2x2 comparisons and weigh them.

    Two-way fixed effects is a variance-weighted average of every 2x2
    difference-in-differences the panel admits. Under staggered timing that set
    includes comparisons where an ALREADY-TREATED cohort serves as the control
    for a later-treated one — Goodman-Bacon's "forbidden" comparisons. If the
    effect changes over time those enter with the wrong sign, and enough of them
    can flip the headline.

    Each 2x2 gets weight proportional to (subsample share)^2 x Var(treated) in
    that subsample, which is the weighting TWFE actually applies. What is
    reported is the share of total weight sitting on forbidden comparisons.
    """
    g_by_wiki = frame.groupby("wiki")["g"].first()
    cohorts = sorted(g_by_wiki.unique())
    wide = frame.pivot_table(index="wiki", columns="t", values=outcome, aggfunc="mean")

    clean_w = forbidden_w = 0.0
    clean_num = forbidden_num = 0.0

    for i, k in enumerate(cohorts):
        for l in cohorts[i + 1 :]:
            wk = g_by_wiki[g_by_wiki == k].index
            wl = g_by_wiki[g_by_wiki == l].index
            if len(wk) == 0 or len(wl) == 0:
                continue

            # Window A — k already treated, l not yet: a CLEAN comparison.
            pre = [t for t in wide.columns if t < k]
            mid = [t for t in wide.columns if k < t < l]
            # Window B — l becomes treated while k is already treated: FORBIDDEN.
            post = [t for t in wide.columns if t > l]

            for window_a, window_b, forbidden in ((pre, mid, False), (mid, post, True)):
                if not window_a or not window_b:
                    continue
                treated_grp, control_grp = (wl, wk) if forbidden else (wk, wl)
                a_t = wide.loc[treated_grp, window_a].to_numpy(dtype=float)
                b_t = wide.loc[treated_grp, window_b].to_numpy(dtype=float)
                a_c = wide.loc[control_grp, window_a].to_numpy(dtype=float)
                b_c = wide.loc[control_grp, window_b].to_numpy(dtype=float)
                if np.isnan(a_t).all() or np.isnan(b_t).all():
                    continue
                did = (np.nanmean(b_t) - np.nanmean(a_t)) - (np.nanmean(b_c) - np.nanmean(a_c))

                n_sub = len(treated_grp) + len(control_grp)
                share = n_sub / frame["wiki"].nunique()
                d_bar = len(window_b) / (len(window_a) + len(window_b))
                weight = (share**2) * d_bar * (1 - d_bar)

                if forbidden:
                    forbidden_w += weight
                    forbidden_num += weight * did
                else:
                    clean_w += weight
                    clean_num += weight * did

    total = clean_w + forbidden_w
    return {
        "clean_weight": clean_w / total if total else float("nan"),
        "forbidden_weight": forbidden_w / total if total else float("nan"),
        "clean_estimate": clean_num / clean_w if clean_w else float("nan"),
        "forbidden_estimate": forbidden_num / forbidden_w if forbidden_w else float("nan"),
    }


def twfe(frame: pd.DataFrame, outcome: str) -> dict:
    """The estimator most analyses would reach for, reported and not believed."""
    import statsmodels.formula.api as smf

    model = smf.ols(f"{outcome} ~ treated + C(wiki) + C(t)", data=frame).fit(
        cov_type="cluster", cov_kwds={"groups": frame["wiki"]}
    )
    return {
        "coef": float(model.params["treated"]),
        "se": float(model.bse["treated"]),
        "ci_lo": float(model.conf_int().loc["treated", 0]),
        "ci_hi": float(model.conf_int().loc["treated", 1]),
        "p": float(model.pvalues["treated"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20260816)
    args = parser.parse_args()

    frame = build_frame()
    RESULTS.mkdir(exist_ok=True)

    print(f"panel      {len(frame):,} wiki-months, {frame['wiki'].nunique()} wikis")
    print(f"dropped    {frame.attrs['dropped_treatment_months']} treatment months (partially treated)")
    print(f"cohorts    {sorted(frame['g'].unique())}\n")

    report: dict = {
        "panel_rows": int(len(frame)),
        "wikis": int(frame["wiki"].nunique()),
        "dropped_treatment_months": int(frame.attrs["dropped_treatment_months"]),
        "bootstrap_draws": args.draws,
        "seed": args.seed,
        "samples": {},
    }

    samples = {
        "full": frame,
        "alphabetical_R8": frame[~frame["wiki"].isin(NON_ALPHABETICAL)].copy(),
    }

    for name, sample in samples.items():
        print(f"=== {name}: {sample['wiki'].nunique()} wikis ===")
        block: dict = {"wikis": int(sample["wiki"].nunique()), "outcomes": {}, "twfe": {}, "bacon": {}}
        for outcome in OUTCOMES:
            result = summarise(sample, outcome, args.draws, args.seed)
            block["outcomes"][outcome] = result
            mark = " (primary)" if outcome == PRIMARY else ""
            print(
                f"  {outcome:<24} ATT {result['att']:+.5f}"
                f"  [{result['ci_lo']:+.5f}, {result['ci_hi']:+.5f}]{mark}"
            )
            block["twfe"][outcome] = twfe(sample, outcome)
            block["bacon"][outcome] = goodman_bacon(sample, outcome)
        print(f"  naive TWFE {PRIMARY}: {block['twfe'][PRIMARY]['coef']:+.5f}"
              f"  [{block['twfe'][PRIMARY]['ci_lo']:+.5f}, {block['twfe'][PRIMARY]['ci_hi']:+.5f}]\n")
        report["samples"][name] = block

    (RESULTS / "estimates.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("-> results/estimates.json")
    print("\nNo interpretation here. M4 decides whether this may be called causal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
