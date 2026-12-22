#!/bin/sh
# Use: sh run_all.sh <unpacked package folder> <paper pdf, arXiv 2303.01157 version 2>
set -e
[ $# -eq 2 ] || { echo "use: sh run_all.sh <package folder> <paper pdf>"; exit 1; }
cd "$(dirname "$0")"
mkdir -p out
rm -f out/lm_aioe.csv out/orig_aioe.csv out/table1_*.csv out/compare_sheet.txt out/match.txt out/checks.txt out/run.txt
{
python3 code/aioe_translation.py "$1" only_languagemodeling out/lm_aioe.csv
python3 code/top20.py out/lm_aioe.csv out/table1_right.csv out/table1_right_top20.csv
python3 code/aioe_translation.py "$1" binary_all out/orig_aioe.csv
python3 code/top20.py out/orig_aioe.csv out/table1_left.csv out/table1_left_top20.csv
} > out/run.txt
cat out/run.txt
python3 code/compare.py "$1" "$2"
