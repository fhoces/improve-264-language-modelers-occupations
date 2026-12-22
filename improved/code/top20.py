"""Our code: the sort of the scores into a ranked list. No script of the authors does this step.

Use: python3 code/top20.py <scores csv> <output csv> <output csv of the top 20>
The top 20 file holds rank, SOC code, title and the score to 3 decimals, as printed in the paper; the full list keeps the unrounded score.
The sort uses the unrounded score, highest first; an exact tie would be ordered by SOC code.
"""
import sys

import pandas as pd

src, out_all, out_top = sys.argv[1:4]
d = pd.read_csv(src).sort_values(["score", "occ_code"], ascending=[False, True]).reset_index(drop=True)
d.insert(0, "rank", d.index + 1)
d["score_3_decimals"] = d["score"].round(3)
d = d[["rank", "occ_code", "occ_title", "score_3_decimals", "score"]]
d.to_csv(out_all, index=False)
d.head(20).drop(columns="score").to_csv(out_top, index=False)  # the 20 names and the 3-decimal scores printed in the paper
print(f"exact ties: {int(d['score'].duplicated().sum())}")
