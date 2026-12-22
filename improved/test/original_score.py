"""Why the original score of this repository differs from Appendix A of the authors' 2021 data file.

Use: python3 test/original_score.py <package folder>        Writes out/original_score.txt (a summary, no score of the authors).

The authors have two Stata programs. The one for language modeling (Generative AI/Generative AI Master.do) keeps one row
per O*NET code before it averages the codes of an occupation. The one for Appendix A (Input/AIOE, AIIE, and AIGE
Construction.do) also marks cognitive and sensory abilities. Its step that removes repeated rows keeps the four marking
columns, so it leaves several rows per O*NET code, and the average that follows counts a code once for each row left (do-file
lines 93 to 134 and 166 to 174). This script computes the score both ways. The lists of marked abilities are read from the
authors' program at run time.
"""
import os
import re
import sys

import pandas as pd

pkg = sys.argv[1]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(pkg, "Input", "AIOE, AIIE, and AIGE Construction.do"), encoding="latin-1") as f:
    program = f.read()
flags = {k: set(re.findall(rf'replace {k}=1 if onet_element=="(\w+)"', program)) for k in ("cognitive", "sensory")}

matrix = pd.read_stata(os.path.join(pkg, "Input", "mturk_mapping_matrix.dta")).drop(columns=["application_id", "applications"])
exposure = matrix.astype("float64").sum()  # all ten applications with weight 1
a = pd.read_stata(os.path.join(pkg, "Input", "abilities_2020.dta"))
a["name"] = a["elementname"].str.lower().str.replace(r"[ -]", "", regex=True)
a = a.pivot(index=["onetsoccode", "name"], columns="scaleid", values="datavalue").reset_index()
# single precision, as Stata stores new variables: it decides which products are equal, so which rows count as duplicates
level = (a["LV"].astype("float64") / 7).astype("float32").astype("float64")
importance = (a["IM"].astype("float64") / 5).astype("float32").astype("float64")
a["scalar"] = (level * importance).astype("float32")
a["weighted"] = a["scalar"].astype("float64") * a["name"].map(exposure)
left = ["onetsoccode"]  # the columns that stay in the data at line 168 and differ between the rows of a code
for k, names in flags.items():
    a[k] = a["name"].isin(names)
    a[k + "_scalar"] = a["scalar"].where(a[k], 0)
    left += [k, k + "_scalar"]
rows = a.drop_duplicates(left).groupby("onetsoccode").size()
base = a.astype({"scalar": "float64"}).groupby("onetsoccode")[["weighted", "scalar"]].sum()
sheet = pd.read_excel(os.path.join(pkg, "AIOE_DataAppendix.xlsx"), sheet_name="Appendix A").set_index("SOC Code")["AIOE"]


def compare(counts):
    s = base.mul(counts, axis=0).groupby(base.index.str[:7]).sum()
    raw = s["weighted"] / s["scalar"]
    z = (raw - raw.mean()) / raw.std(ddof=1)
    gap = (z - sheet).abs()
    if len(gap) != 774 or gap.isna().any():
        raise SystemExit("the occupations do not match")
    order = list(z.sort_values(ascending=False).index) == list(sheet.sort_values(ascending=False).index)
    return gap.max(), int((gap > 0.0001).sum()), order


once, repeated = compare(rows * 0 + 1), compare(rows)
lines = [f"abilities marked in the authors' program: {len(flags['cognitive'])} cognitive, {len(flags['sensory'])} sensory",
         f"rows left per O*NET code after the authors' line 168: {rows.min()} to {rows.max()}"]
for what, r in (("each O*NET code counted once (the language modeling program)", once),
                ("each O*NET code counted once per row left (the Appendix A program)", repeated)):
    lines.append(f"{what}: largest difference from Appendix A {r[0]:.7f}; more than 0.0001 apart: {r[1]} of 774; same order of all 774: {r[2]}")
lines.append(f"the repeated rows explain the gap: {'passed' if repeated[0] < 0.0001 and repeated[2] else 'FAILED'}")
print("\n".join(lines))
with open(os.path.join(here, "out", "original_score.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
