Full account of what was improved and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

# Occupations most exposed to language modeling: a Python translation of the authors' Stata code

Felten, Raj and Seamans, "How will Language Modelers like ChatGPT Affect Occupations and Industries?", draft of 18 March
2023, https://arxiv.org/abs/2303.01157 (version 2). The authors posted their data and Stata code at
https://github.com/AIOE-Data/AIOE. This folder translates the part that scores the 774 occupations into Python and adds
the sort that gives the top 20 of Table 1. The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Get the inputs

No file of the authors is copied here. The lists typed from the paper come from its arXiv version 2 (Felten, Raj and
Seamans, CC BY 4.0). Download and unpack
https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip and download
https://arxiv.org/pdf/2303.01157v2. The files used and their sha256 are in `inputs/SOURCES.tsv`.

## Run

    sh run_all.sh <unpacked package folder> <paper pdf>
    python3 test/second_check.py <unpacked package folder>
    python3 test/original_score.py <unpacked package folder>

Python 3 with pandas, numpy, openpyxl and PyMuPDF (versions in `log/environment.txt`). It takes a few seconds.

## Files

- `code/aioe_translation.py`: our translation into Python of the authors' Stata code that scores the occupations (the comments give the lines of their do-file that each step follows).
- `code/top20.py`: our code, the sort into a ranked list. No script of the authors does it.
- `code/compare.py`: the checks. `code/printed_top20.csv` and `code/printed_left20.csv` are typed from the paper (the appendix list and Table 1 of
  arXiv 2303.01157 version 2, CC BY 4.0).
- `test/second_check.py`: the same score computed a second way, sharing no code with the first.
- `test/original_score.py`: why the original score differs a little from the authors' 2021 data file.
- `out/table1_right_top20.csv`: the main output, the 20 occupations of Table 1 (right column) with the score at the printed 3 decimals.
- Made by the run and not held here, because they equal the authors' files, which carry no license, to several decimals:
  `out/table1_right.csv` (all 774 occupations), `out/table1_left.csv` and `out/table1_left_top20.csv` (the original score),
  `out/lm_aioe.csv` and `out/orig_aioe.csv` (scores before the sort).
- `out/checks.txt`, `out/match.txt`, `out/compare_sheet.txt`, `out/second_check.txt`, `out/original_score.txt`: results of
  the checks, as summaries. `out/run.txt`: counts of the run.
- `out/choices.tsv`: every choice. `log/`: tool versions, and the time the choices were frozen.
