#!/usr/bin/env bash
# The whole study for one session on one hardware type, one or two node pairs:
#   ./run_all.sh --session <name> --hardware <xl170|c6525> --pairs A[,B] [--data DIR]
# calibration (if missing), per-pair handler check and smoke, DESIGN.md 10's
# priority items split over the pairs, pickbench. Resumable: rerun the same
# command. Data: study/data/<session>/ (gitignored). Details: lib/orchestrate.py,
# README.md (Reproduce); ./run_all.sh --help.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$HERE/lib/orchestrate.py" "$@"
