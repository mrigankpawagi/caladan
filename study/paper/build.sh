#!/bin/sh
# Rebuild every figure and number from the data, then the PDF.
#
#   ./build.sh [--data DIR]      (default data: ../data, session main)
#
# figures.py writes figs/*.pdf and numbers.tex from the per-run data files;
# latexmk then builds paper.pdf. No hardware is needed. Takes a few minutes,
# one CPU core.
set -eu
cd "$(dirname "$0")"
export MPLBACKEND=Agg PYTHONHASHSEED=0 SOURCE_DATE_EPOCH=0 STUDY_STRICT=1
python3 figures.py --session main "$@"
latexmk -pdf -interaction=nonstopmode -halt-on-error paper.tex >/dev/null
echo "build.sh: $(pwd)/paper.pdf"
