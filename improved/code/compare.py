"""Checks against the authors' score sheets and the lists printed in the paper.

Use: python3 code/compare.py <package folder> <paper pdf>      (after aioe_translation.py and top20.py)
Writes out/checks.txt, out/compare_sheet.txt and out/match.txt. The comparison with the authors' sheet is a summary: a list of
differences beside our scores would give their scores back. out/match.txt holds the 20 scores printed in the paper and ours at the same 3 decimals.
"""
import os
import re
import sys

import fitz
import numpy as np
import pandas as pd

pkg, pdf = sys.argv[1:3]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(here, "out")
lines = []


def say(s):
    print(s)
    lines.append(s)


def ok(b):
    return "passed" if b else "FAILED"


lm = pd.read_csv(os.path.join(out, "table1_right.csv"))
orig = pd.read_csv(os.path.join(out, "table1_left.csv"))

# 1. the authors' score sheet
sh = pd.read_excel(os.path.join(pkg, "Language Modeling AIOE and AIIE.xlsx"), sheet_name="LM AIOE")
sh = sh.rename(columns={"SOC Code": "occ_code", "Language Modeling AIOE": "sheet"})
m = lm.merge(sh[["occ_code", "sheet"]], on="occ_code", how="outer", indicator=True)
both = (m["_merge"] == "both").all()
m["difference"] = m["score"] - m["sheet"]
big = m["difference"].abs().max()
say(f"1. Language modeling score against the authors' sheet: {ok(both and len(m) == 774 and big < 0.0001)}")
say(f"   occupations: {len(m)}; all in both: {both}; largest absolute difference: {big:.2e} (tolerance 0.0001)")
gap = m["difference"].abs()
with open(os.path.join(out, "compare_sheet.txt"), "w") as f:
    f.write("Our language modeling score against the authors' sheet, 774 occupations by SOC code (summary only)\n"
            f"largest absolute difference: {gap.max():.2e}\nmedian absolute difference: {gap.median():.2e}\n")
    for cut in (1e-6, 1e-5, 1e-4):
        f.write(f"occupations more than {cut:.0e} apart: {int((gap > cut).sum())}\n")
    f.write(f"same order of all occupations: {list(m.sort_values('rank')['occ_code']) == list(m.sort_values('sheet', ascending=False)['occ_code'])}\n")

# 2. the main output: ranks 1 to 20 as typed from the paper's appendix list
p = pd.read_csv(os.path.join(here, "code", "printed_top20.csv"))
t = lm.head(20)
rows, good = [], 0
for i in range(20):
    a, b = p.iloc[i], t.iloc[i]
    same = a["occ_code"] == b["occ_code"]
    diff = b["score"] - a["score"]
    yes = same and abs(diff) <= 0.001
    good += yes
    rows.append(f"{a['rank']:>2}  {a['occ_code']}  {b['occ_code']}  {a['score']:.3f}  {b['score_3_decimals']:.3f}  {'yes' if yes else 'NO'}  {a['occ_title']}")
say(f"2. Main output, top 20 of Table 1's right column (same order, each score within 0.001): {ok(good == 20)}, {good} of 20")
with open(os.path.join(out, "match.txt"), "w") as f:
    f.write("rank, printed SOC code, our SOC code, printed score, our score, match, occupation\n" + "\n".join(rows) + "\n")

# 3. the whole printed list, read from the text of the PDF
doc = fitz.open(pdf)
text = "\n".join(page.get_text() for page in doc)
text = text[text.index("SORTED BY LANGUAGE MODELING EXPOSURE SCORE"):]
pr = re.findall(r"\n(\d{1,3}) ?\n(\d\d-\d{4}) (.*?)\n(-?\d\.\d{3})(?= ?\n|$)", text, re.S)
pr = pd.DataFrame(pr, columns=["rank", "occ_code", "occ_title", "printed"]).astype({"rank": int, "printed": float})
say(f"3. Whole printed list: {len(pr)} rows read, ranks 1 to {pr['rank'].max()}, no gap: {list(pr['rank']) == list(range(1, 775))}")
j = pr.merge(lm, on="occ_code", how="left", suffixes=("_printed", ""))
d_rank = j[j["rank"] != j["rank_printed"]]
far = int((((j["score"] - j["printed"]).abs() > 0.001) | j["score"].isna()).sum())
eq = int((j["score_3_decimals"].sub(j["printed"]).abs() < 1e-9).sum())
say(f"   rows at another rank: {len(d_rank)}; scores more than 0.001 apart: {far}; equal at the printed digits: {eq}")
for _, r in j[(j["score_3_decimals"] - j["printed"]).abs() > 1e-9].iterrows():
    say(f"   {r['occ_code']} {r['occ_title']}: printed {r['printed']:.3f}, ours {r['score']:.7f}")
for _, r in d_rank.iterrows():
    say(f"   {r['occ_code']} {r['occ_title']}: printed rank {r['rank_printed']}, ours {r['rank']}, score {r['score']:.7f}")

# 4. the original score and the printed correlation
c = lm.merge(orig, on="occ_code", suffixes=("_lm", "_orig"))
r = np.corrcoef(c["score_lm"], c["score_orig"])[0, 1]
say(f"4. Correlation with the original score, printed 0.979: {ok(round(r, 3) == 0.979)}, {r:.5f} over {len(c)} occupations")

# 5. the original score against Appendix A of the 2021 data appendix
ap = pd.read_excel(os.path.join(pkg, "AIOE_DataAppendix.xlsx"), sheet_name="Appendix A")
ap = ap.rename(columns={"SOC Code": "occ_code", "AIOE": "sheet"})
q = orig.merge(ap[["occ_code", "sheet"]], on="occ_code", how="outer", indicator=True)
big = (q["score"] - q["sheet"]).abs().max()
say(f"5. Original score against the authors' Appendix A: {'passed' if (q['_merge'] == 'both').all() and big < 0.0001 else 'NOT EQUAL'}, "
    f"{len(q)} occupations, largest absolute difference {big:.2e}")
ab = pd.read_stata(os.path.join(pkg, "Input", "abilities_2020.dta"), columns=["onetsoccode"])["onetsoccode"].drop_duplicates()
several = q["occ_code"].map(ab.str[:7].value_counts()) > 1
gap = (q["score"] - q["sheet"]).abs()
say(f"   occupations with one O*NET code: {int((~several).sum())}, largest difference {gap[~several].max():.5f}; "
    f"with several: {int(several.sum())}, largest difference {gap[several].max():.5f}")
z = q.sort_values("sheet", ascending=False)["occ_code"].head(20)
say("   cause: the authors' program for Appendix A counts some O*NET codes more than others (test/original_score.py)")
say(f"   top 20 of Appendix A equal to ours, same order: {list(z) == list(orig['occ_code'].head(20))}")

# 6. the left column of Table 1 (an image in the paper; names typed from it)
f = os.path.join(here, "code", "printed_left20.csv")
if os.path.exists(f):
    L = pd.read_csv(f)
    n = sum(a == b for a, b in zip(L["occ_title"], orig.head(20)["occ_title"]))
    say(f"6. Table 1, left column, names in the same order: {ok(n == 20)}, {n} of 20")
    for a, b in zip(L.itertuples(), orig.head(20).itertuples()):
        if a.occ_title != b.occ_title:
            say(f"   rank {a.rank}: printed '{a.occ_title}', ours '{b.occ_title}'")

with open(os.path.join(out, "checks.txt"), "w") as fh:
    fh.write("\n".join(lines) + "\n")
