#!/bin/sh
# Pack the submission archive from committed state.
#
#   ./make_artifact.sh OUTDIR
#
# Writes OUTDIR/hint-study-artifact/ and OUTDIR/hint-study-artifact.tar.gz:
#   paper.pdf, README.md (from ARTIFACT-README.md), SUBMODULES.txt,
#   caladan/            git archive of HEAD (source; submodules are pinned, not included)
#   caladan/study/data/ main/ and calibration-xl170.json (the raw data; gitignored in the repo)
#   caladan.bundle      the same commit as a git repository
# The login user name in the data is replaced by "user", as in the data release.
set -eu
OUT=${1:?usage: make_artifact.sh OUTDIR}
cd "$(dirname "$0")"
REPO=$(git rev-parse --show-toplevel)
STUDY=$REPO/study
if ! git -C "$REPO" diff --quiet HEAD -- .; then
	echo "make_artifact.sh: uncommitted changes; commit first" >&2
	exit 1
fi
[ -f paper.pdf ] || { echo "make_artifact.sh: build paper.pdf first (./build.sh)" >&2; exit 1; }
STAGE=$OUT/hint-study-artifact
rm -rf "$STAGE" "$OUT/hint-study-artifact.tar.gz"
mkdir -p "$STAGE"

git -C "$REPO" archive --prefix=caladan/ HEAD | tar -x -C "$STAGE"
mkdir -p "$STAGE/caladan/study/data"
cp -a "$STUDY/data/main" "$STUDY/data/calibration-xl170.json" "$STAGE/caladan/study/data/"
grep -rlI -e 'mpawagi' "$STAGE/caladan/study/data" | while IFS= read -r f; do
	sed -i -e 's#mpawagi@#user@#g' -e 's#/home/mpawagi/#/home/user/#g' \
	    -e 's#/z/mpawagi/#/home/user/#g' "$f"
done
cp paper.pdf "$STAGE/paper.pdf"
cp ARTIFACT-README.md "$STAGE/README.md"
git -C "$REPO" submodule status > "$STAGE/SUBMODULES.txt"
git -C "$REPO" bundle create "$STAGE/caladan.bundle" HEAD "$(git -C "$REPO" rev-parse --abbrev-ref HEAD)" 2>/dev/null

left=$(grep -rlI 'mpawagi' "$STAGE/caladan/study/data" || true)
[ -z "$left" ] || { echo "make_artifact.sh: user name left in: $left" >&2; exit 1; }
tar -C "$OUT" -czf "$OUT/hint-study-artifact.tar.gz" hint-study-artifact
echo "make_artifact.sh: $OUT/hint-study-artifact.tar.gz ($(du -h "$OUT/hint-study-artifact.tar.gz" | cut -f1))"
