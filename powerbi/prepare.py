"""Turn results/*.json into small CSVs for the Power BI dashboard.
Run from the repo root: python powerbi/prepare.py  ->  powerbi/data/*.csv
"""
import csv, json, os

R = "results"
OUT = "powerbi/data"
os.makedirs(OUT, exist_ok=True)
cmp = json.load(open(f"{R}/comparison.json"))
est = json.load(open(f"{R}/estimates.json"))["samples"]


def write(name, header, rows):
    with open(f"{OUT}/{name}", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


trial = cmp["trial"]["relative_pct"]
full, alpha = cmp["estimates"]
base = full["base_rate"]
twfe = est["full"]["twfe"]["o1_activation"]["coef"] / base * 100

# 1. Four answers to the same question, as relative change in activation.
write("answers.csv", ["method", "method_order", "kind", "effect"], [
    ["The randomised trial", 1, "Benchmark", round(trial, 1)],
    ["Obvious: all 31 wikis", 2, "Contaminated", round(full["relative_pct"], 1)],
    ["Standard method (TWFE)", 3, "Biased method", round(twfe, 1)],
    ["Careful: 20 wikis", 4, "Careful", round(alpha["relative_pct"], 1)],
])

# 2. Event study: effect by month since switch-on, in percentage points.
rows = []
for key, label in [("full", "All 31 wikis"), ("alphabetical_R8", "20 alphabetical wikis")]:
    for e in est[key]["outcomes"]["o1_activation"]["event_study"]:
        rows.append([e["rel"], label, round(e["att"] * 100, 2)])
write("event.csv", ["month", "sample", "effect_pts"], rows)

# 3. Where the effect lives (Groundtruth_M4_Summary.md section 4), points.
write("where.csv", ["group", "group_order", "effect_pts"], [
    ["11 wikis, timing chosen", 1, 3.90],
    ["20 wikis, alphabetical", 2, round(alpha["att_pp"], 2)],
    ["All 31 wikis", 3, round(full["att_pp"], 2)],
])

# 4. The seven pre-registered checks (Groundtruth_M4_Summary.md section 3).
write("tests.csv", ["test_order", "check", "result", "colour"], [
    [1, "No trend before switch-on", "Pass", "#13806A"],
    [2, "Fake dates, 18 months early", "Fail", "#D23B3B"],
    [3, "Placebo: established editors", "Pass", "#13806A"],
    [4, "Drop one rollout round", "Fragile", "#C98A0B"],
    [5, "Inclusion cut 100 / 200 / 400", "Fragile", "#C98A0B"],
    [6, "Early and late wikis alike", "Fail", "#D23B3B"],
    [7, "No effect before launch", "Pass", "#13806A"],
])

write("facts.csv", ["trial", "obvious", "careful", "careful_lo", "careful_hi", "twfe"], [[
    round(trial, 1), round(full["relative_pct"], 1), round(alpha["relative_pct"], 1),
    round(alpha["rel_lo_pct"], 1), round(alpha["rel_hi_pct"], 1), round(twfe, 1)]])
print(f"trial {trial:.1f}  obvious {full['relative_pct']:.1f}  careful {alpha['relative_pct']:.1f} "
      f"[{alpha['rel_lo_pct']:.1f}, {alpha['rel_hi_pct']:.1f}]  twfe {twfe:.1f}")
