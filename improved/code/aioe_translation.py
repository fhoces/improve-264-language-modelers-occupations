"""Our Python translation of the authors' Stata code for the occupation scores. The comments give the lines of the authors' do-file
(Generative AI/Generative AI Master.do, 7 to 124) that each step follows.

Use: python3 code/aioe_translation.py <package folder> <weights column> <output csv>
The package folder is the unpacked repository github.com/AIOE-Data/AIOE. The weights columns used here are
only_languagemodeling (the paper's score) and binary_all (the original score, all ten applications).
Every step is in double precision; Stata stored new variables in single precision.
Numbers in this file: 5 and 7 (the tops of the O*NET scales) and 7 (the length of a SOC code), all from the do-file.
"""
import os
import sys

import pandas as pd


def clean_name(s):
    """Ability names in lower case, with no spaces and no hyphens (do-file lines 47 to 51)."""
    return s.str.lower().str.replace(" ", "", regex=False).str.replace("-", "", regex=False)


def ability_scores(pkg, sample):
    """One exposure score per ability, the weighted sum over the ten applications (do-file lines 9 to 38)."""
    w = pd.read_stata(os.path.join(pkg, "Generative AI", "application_variations.dta"))
    w = w[["applications", sample]].rename(columns={sample: "score"})  # lines 11 to 15
    m = pd.read_stata(os.path.join(pkg, "Input", "mturk_mapping_matrix.dta"))
    d = w.merge(m, on="applications", how="outer", validate="1:1", indicator=True)  # line 17
    if not (d["_merge"] == "both").all():
        raise SystemExit("an application does not match between the weights and the matrix")
    abil = d.loc[:, "oralcomprehension":"writtenexpression"].astype("float64")
    if abil.isna().any().any() or d["score"].isna().any():
        raise SystemExit("a missing value in the weights or the matrix")
    s = abil.mul(d["score"].astype("float64"), axis=0).sum(axis=0)  # lines 22 to 24, 27 to 33
    return s.rename("onet_score").rename_axis("onet_element").reset_index()  # line 36


def occupation_abilities(pkg):
    """Level times importance for each O*NET code and ability, both scaled to a top of 1 (do-file lines 42 to 68)."""
    a = pd.read_stata(os.path.join(pkg, "Input", "abilities_2020.dta"))
    a["onet_element"] = clean_name(a["elementname"])  # lines 45 to 51
    a["datavalue"] = a["datavalue"].astype("float64")
    a["importance_scaled"] = (a["datavalue"] / 5).where(a["scaleid"] == "IM")  # line 54
    a["level_scaled"] = (a["datavalue"] / 7).where(a["scaleid"] == "LV")  # line 56
    g = a.groupby(["onetsoccode", "elementid", "onet_element"], as_index=False, observed=True)[
        ["importance_scaled", "level_scaled"]].max()  # lines 58, 60, 64 and 66
    g["scalar"] = g["level_scaled"] * g["importance_scaled"]  # line 62
    return g


def aioe(pkg, sample, report=print):
    """The score of every occupation, before and after standardizing."""
    s = ability_scores(pkg, sample)
    report(f"abilities with a score: {len(s)}")
    g = occupation_abilities(pkg)
    per = g.groupby("onetsoccode").size()
    report(f"O*NET codes: {len(per)}; abilities per code, lowest and highest: {per.min()} and {per.max()}")
    if g["scalar"].isna().any():
        raise SystemExit("a missing level or importance")
    d = g.merge(s, on="onet_element", how="outer", validate="m:1", indicator=True)  # line 73
    if not (d["_merge"] == "both").all():
        raise SystemExit("an ability name does not match")
    d["wtd_element_impact"] = d["scalar"] * d["onet_score"]  # line 79
    o = d.groupby("onetsoccode", as_index=False).agg(
        ability_base=("scalar", "sum"),  # line 68
        total_weighted_impact=("wtd_element_impact", "sum"))  # line 84
    o["occ_code"] = o["onetsoccode"].str[:7]  # line 94
    c = o.groupby("occ_code", as_index=False)[["total_weighted_impact", "ability_base"]].mean()  # lines 97 and 100
    c["raw_score"] = c["total_weighted_impact"] / c["ability_base"]  # line 107
    t = pd.read_stata(os.path.join(pkg, "Input", "occ_title_2020.dta"))
    n = len(c)
    c = c.merge(t, on="occ_code", how="inner", validate="1:1")  # lines 112 to 115
    report(f"SOC codes: {n}; kept after the match with the occupation list: {len(c)}; "
           f"listed occupations with no O*NET abilities, left out: {len(t) - len(c)}")
    c["score"] = (c["raw_score"] - c["raw_score"].mean()) / c["raw_score"].std(ddof=1)  # line 118
    report(f"mean of the score: {c['score'].mean():.1e}; standard deviation (n minus 1): {c['score'].std(ddof=1):.10f}")
    return c[["occ_code", "occ_title", "raw_score", "score"]]


if __name__ == "__main__":
    pkg, sample, out = sys.argv[1:4]
    print(f"weights column: {sample}")
    aioe(pkg, sample).to_csv(out, index=False)
