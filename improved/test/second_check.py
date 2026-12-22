"""The same score computed a second way, with plain Python loops and no code shared with aioe_translation.py.

Use: python3 test/second_check.py <package folder>
It also shows what the order of averaging changes (the paper's equation 2 against the authors' code).
"""
import os
import sys
from collections import defaultdict
from statistics import mean, stdev

import pandas as pd

pkg = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
read = lambda *p: pd.read_stata(os.path.join(pkg, *p)).to_dict("records")

# weight 1 on language modeling and 0 on the others, as the paper states: the ability scores are that row of the matrix
row = [r for r in read("Input", "mturk_mapping_matrix.dta") if r["applications"] == "language modeling"]
assert len(row) == 1
x = {k: float(v) for k, v in row[0].items() if k not in ("application_id", "applications")}
top = {"IM": 5.0, "LV": 7.0}
v = defaultdict(lambda: 1.0)
for r in read("Input", "abilities_2020.dta"):
    name = "".join(ch for ch in r["elementname"].lower() if ch not in " -")
    v[r["onetsoccode"], name] *= float(r["datavalue"]) / top[r["scaleid"]]
num, den = defaultdict(float), defaultdict(float)
for (code, name), s in v.items():
    num[code] += s * x[name]
    den[code] += s
soc = defaultdict(list)
for code in num:
    soc[code[:7]].append(code)
listed = {r["occ_code"] for r in read("Input", "occ_title_2020.dta")}


def standard(raw):
    raw = {k: r for k, r in raw.items() if k in listed}
    m, s = mean(raw.values()), stdev(raw.values())
    return {k: (r - m) / s for k, r in raw.items()}


a = standard({k: mean(num[c] for c in cs) / mean(den[c] for c in cs) for k, cs in soc.items()})
b = standard({k: mean(num[c] / den[c] for c in cs) for k, cs in soc.items()})
main = pd.read_csv(os.path.join(here, "out", "table1_right.csv")).set_index("occ_code")["score"]
big = max(abs(a[k] - main[k]) for k in main.index)
same = sorted(a, key=a.get, reverse=True) == list(main.index)
lines = [f"second computation against the main one: {'passed' if len(a) == len(main) and big < 1e-9 and same else 'FAILED'}, "
         f"{len(a)} occupations, largest difference {big:.1e}, same order: {same}"]
rb = sorted(b, key=b.get, reverse=True)
lines.append(f"average of ratios instead of ratio of averages: largest change of a score {max(abs(a[k] - b[k]) for k in a):.4f}; "
             f"same top 20 in the same order: {rb[:20] == list(main.index[:20])}; "
             f"occupations with more than one O*NET code: {sum(len(c) > 1 for c in soc.values())}")
print("\n".join(lines))
with open(os.path.join(here, "out", "second_check.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
