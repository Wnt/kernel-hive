#!/usr/bin/env bash
# Fetches and builds what the Star's network needs, into one folder ready to install:
#   build.sh <out>
#     out/dodo.jar          Dodo's NetHub and server, from source at a fixed commit (BSD licence)
#     out/res/IPPROC.PS     Xerox's Interpress-to-PostScript procedures, 1993
#     out/res/pfb/*.PFB     Xerox's Classic and Modern printer fonts
# The last two are Xerox's: they come with GlobalView 2.1 for Windows, the Star's successor.
# They stay on the box and are never committed (docs/lab/ASSETS-MANIFEST.md).
set -euo pipefail
DODO_REPO=https://github.com/devhawala/dodo.git
DODO_COMMIT=83739e468e85a457ae1cd40ddc4de5536c2f0b16 # 2026-08-07
GV_URL=https://archive.org/download/win3_globalview_21/globalview.zip
GV_SHA=68bf5214a83171888d2c03f54b85d5b8804230dc82c505d7bc8d7ae1bd1495d6

[ $# = 1 ] || {
  sed -n '2,9p' "$0"
  exit 2
}
mkdir -p "$1"
OUT="$(cd "$1" && pwd)"
WORK="$(mktemp -d "${TMPDIR:-/var/tmp}/star-xns.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/dodo"
git -C "$WORK/dodo" fetch -q --depth 1 "$DODO_REPO" "$DODO_COMMIT"
git -C "$WORK/dodo" checkout -q FETCH_HEAD
S="$WORK/dodo/src"
# Dodo will not start without a mail and a file service. This network has none, and an entry
# for one would stand in the Star's Directory and answer nothing.
C="$S/dev/hawala/xns/level4/common/ChsDatabase.java"
sed -i '/resolve("missing mail service/d; /MachineIds.resolve(fsName);/d; s/"undefined file service => " + //' "$C"
if grep -q 'resolve(fsName)\|resolve("missing' "$C"; then
  echo "Dodo's ChsDatabase.java is not the one this was written for" >&2
  exit 1
fi
# Only what these two classes use: the pcap gateway and its library are left out.
javac --release 17 -encoding UTF-8 -nowarn -Xlint:none -d "$WORK/classes" -sourcepath "$S" \
  "$S/dev/hawala/hub/NetHub.java" "$S/dev/hawala/xns/DodoServer.java"
P=dev/hawala/xns/level4/printing/xerox-font-replacements.txt
cp "$S/$P" "$WORK/classes/$P"
jar -cf "$OUT/dodo.jar" -C "$WORK/classes" .

if ! echo "$GV_SHA  $OUT/globalview.zip" | sha256sum -c --quiet 2>/dev/null; then
  curl -fsSL --max-time 1800 -o "$OUT/globalview.zip" "$GV_URL"
  echo "$GV_SHA  $OUT/globalview.zip" | sha256sum -c --quiet
fi
unzip -q -o "$OUT/globalview.zip" GVWIN/IPPROC.PS 'PSFONTS/*' -d "$WORK/gv"
mkdir -p "$OUT/res/pfb"
cp "$WORK/gv/GVWIN/IPPROC.PS" "$OUT/res/"
cp "$WORK"/gv/PSFONTS/*.PFB "$OUT/res/pfb/"
echo "built: $OUT/dodo.jar, $OUT/res"
