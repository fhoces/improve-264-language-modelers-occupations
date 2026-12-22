# Improvement report: Language Modelers like ChatGPT

| | |
|---|---|
| Study | How will Language Modelers like ChatGPT Affect Occupations and Industries? |
| Authors | Ed Felten, Manav Raj and Robert Seamans, 2023 |
| Version used | Draft of 18 March 2023, arXiv version 2 (the latest), https://arxiv.org/abs/2303.01157v2 |
| Census score before | 4 of 7: licensed software, needs Stata |
| Census score after | 6 of 7: runs from the processed data the authors posted and the main output matches; marks "our translation" and "our code" (the sort) |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (searches, code, checks), checked by a second agent of the same model, from a plan by Claude Fable 5.2, under the census project's improvement protocol |
| Cost | 3.01 dollars at API list prices: 1.57 for the translation, the code and its checks and 1.44 for the second check, both of 22 December |

## 1. Summary
The authors posted their data and code, but the code needs Stata, a paid program, and no script makes the ranked list in
the paper. This work adds a Python translation of the code that scores each occupation, and a short script that sorts the
scores. It gives the paper's 20 occupations most exposed to language modeling in the same order (Table 1, right column),
which moves the study from 4 to 6 of 7.

## 2. What the authors published
- **GitHub**, https://github.com/AIOE-Data/AIOE, last change 3 June 2024 (commit adca5fc), no license stated: two Stata
  scripts, the data they read, and three Excel files of results. The folder "Generative AI" holds the code for this
  paper's score. The other script makes the 2021 scores.
- **One author's page on the measure**, https://robertseamans.com/ai-exposure/: says the data and the code for all the
  measures, the language modeling score included, are in that repository. It names no other package.

Other places searched on 22 December 2026, to see if a later version or a fuller package exists:

- arXiv: two versions, 2 and 18 March 2023. No journal version is listed there, in Crossref or in OpenAlex.
- Zenodo: 18 results for the three names. The 10 on the first page are by other people. The other 8 were not looked at.
- OSF and Hugging Face: nothing.
- Harvard Dataverse: no answer (error 504), so not searched.
- openICPSR: error 500, so not searched.
- The other pages of the authors that opened (NYU Stern, Wharton, Princeton, two personal sites): no other package.
- SSRN, where the paper is also posted, was not opened.

## 3. What was improved
- **The score, translated from Stata** (`code/aioe_translation.py`). It gives language modeling a weight of 1 and the
  nine other AI applications a weight of 0. It then combines the authors' matrix, which links applications to 52 human
  abilities, with how much each occupation uses each ability (O*NET). The result is standardized over 774 occupations.
- **The ranked list, our code** (`code/top20.py`). It sorts the scores and takes the first 20. No script of the authors
  does this.
- **The checks** (`code/compare.py`, `test/second_check.py` and `test/original_score.py`).

## 4. How it was checked
The agent that wrote the code ran the first checks. A second agent then ran everything again in a clean copy and got
identical files. It read the translation line by line against the Stata program and found no error in the scores. It
removed the Excel files of results and got the same scores, so none is read from a file that already holds it.

- **Main output: matches.** The 20 occupations are the same and in the same order as in Table 1, right column (page 14).
  Each score is within 0.001 of the one printed in the appendix (page 17). This rule was set before the work. The first two
  and last two lines:

| Rank | Occupation | Printed score | This work, at the printed digits |
|---|---|---|---|
| 1 | Telemarketers | 1.926 | 1.926 |
| 2 | English Language and Literature Teachers, Postsecondary | 1.857 | 1.857 |
| 19 | Library Science Teachers, Postsecondary | 1.626 | 1.626 |
| 20 | Clinical, Counseling, and School Psychologists | 1.626 | 1.626 |

- **The authors' Excel file of scores: passed.** All 774 scores agree. The largest difference is 0.0000012.
- **The whole printed list (pages 17 to 36): passed.** All 774 ranks are the same. 773 scores are equal at the printed
  digits. The other is printed as -0.158 and is -0.1585000 here, a matter of rounding.
- **Correlation with the authors' original score: passed.** Printed 0.979 (page 5), here 0.97898.
- **Table 1, left column, the original top 20: passed.** All 20 names are in the same order.
- **A second computation that shares no code with the first: passed.** Same scores, same order.
- **The authors' 2021 data file of original scores: not equal, and the second check found why.** It is not part of the main
  output. The top 20 is the same, but scores differ by up to 0.038, mostly among the 96 occupations that combine several
  O*NET codes. The authors' program for that file leaves 20 to 34 repeated rows per O*NET code, so some codes count more
  than others in the average. The program for language modeling leaves one row. With the repeated rows
  (`test/original_score.py`), all 774 scores agree with the 2021 file within 0.0000021.
- **Wrong rule on purpose: caught.** With the ratios averaged instead (section 6), the checks fail as they should.

## 5. What it does not do
- It does not start from raw data. The matrix that links AI applications to abilities is an average of survey answers,
  and the answers are not published. The O*NET file is the authors' extract, not a new download. This is why the level
  is 6 and not 7.
- It scores 774 of the 841 occupations in the authors' list. The other 67 have no O*NET abilities. The authors' code
  leaves them out too.
- It does not make the industry ranking (Table 2) or the plots (Figures 1 to 3).
- It says nothing on whether exposure means jobs lost or helped. The paper does not measure that.
- Stata itself was not run.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. They were fixed before the scores were computed. Two notes were added later and change no
choice. The ones that matter most:

- **Occupations with several O*NET codes.** The authors' code averages the top and the bottom of the ratio first, then
  divides. Equation 2 (page 4) reads as one ratio per occupation. The code is followed. Averaging the ratios instead
  moves scores by up to 0.11 and makes ranks 19 and 20 change places.
- **Standardizing.** The code sets the mean to 0 and the standard deviation to 1 over the 774 occupations. The paper does
  not say so.
- **Ties.** Ranks 7 and 8, and ranks 19 and 20, have the same printed score. The sort uses unrounded scores.
- **Precision.** Python keeps more digits than Stata did. The effect is in the sixth decimal.

## 7. How to get the data
All inputs are public and need no sign-in. Download the authors' repository at the commit used:
https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip. The paper is at
https://arxiv.org/pdf/2303.01157v2. The files read and their checksums are in `inputs/SOURCES.tsv`. This repository holds
no file of the authors. Their repository states no license. The paper on arXiv is under CC BY 4.0, and the lists typed
from it are used on those terms.

## 8. How to run it
Run the commands below from the folder `improved/`.
Python 3 with pandas, numpy, openpyxl and PyMuPDF. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4, openpyxl 3.1.5 and
PyMuPDF 1.27.2. It takes a few seconds.

```
sh run_all.sh <unpacked package folder> <paper pdf>
python3 test/second_check.py <unpacked package folder>
python3 test/original_score.py <unpacked package folder>
```

## 9. Files
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts and two lists typed from Table 1
  and the appendix of the paper (arXiv version 2, CC BY 4.0); `test/`, the second computation and the test of the 2021
  scores; `out/`, the top 20, the checks and the choices (the full lists of scores are made by the run and not held here);
  `inputs/SOURCES.tsv`, the files to download; `log/`, the versions and the time the choices were frozen.
