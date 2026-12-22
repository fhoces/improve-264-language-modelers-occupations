# Improvement of "How will Language Modelers like ChatGPT Affect Occupations and Industries?" (Felten, Raj and Seamans)

Draft of 18 March 2023, arXiv 2303.01157, version 2.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted their
data and their code, but the code needs Stata. This work adds a Python translation of the code that scores each occupation, and a short
script that sorts the scores into the paper's list of the 20 occupations most exposed to language modeling. The list matches Table 1.
Everything is in `improved/`. It holds none of the authors' files. Two lists typed from the paper (CC BY 4.0) are the only text of the
authors' paper kept here.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2303.01157 (PDF of version 2: https://arxiv.org/pdf/2303.01157v2), CC BY 4.0.
- **The authors' repository**, with the data and the Stata code: https://github.com/AIOE-Data/AIOE. It states no license. The commit used is
  adca5fc, https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip. Unpack it.
- Every input is public and needs no sign-in. The files read and their checksums are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas, numpy, openpyxl and PyMuPDF. From `improved/`, with the unpacked package and the paper's PDF:

    sh run_all.sh <unpacked package folder> <paper pdf>
    python3 test/second_check.py <unpacked package folder>
    python3 test/original_score.py <unpacked package folder>

It takes a few seconds. The run makes the full lists of scores in `improved/out/`. They are not kept in this repository, because they equal
the authors' files, which carry no license, to several decimals.
