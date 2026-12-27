#!/bin/bash
# Builds the PDP-1's program on Debian: build.sh <pidp1 checkout> <output folder>
# Needs gcc patch libx11-dev libxext-dev libfreetype-dev libpng-dev, and the
# checkout with its submodule src/blincolnlights.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$1" && pwd)" OUT="$2"
B="$SRC/src/blincolnlights"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
mkdir -p "$OUT/bin" "$OUT/tapes" "$T/pdp1"
cp "$B"/pdp1/pdp1.[ch] "$B"/pdp1/dbg.h "$T/pdp1/"
patch -s -d "$T" -p1 <"$HERE/src/pdp1-type30.patch"
cc=("${CC:-gcc}" -std=gnu11 -O3 "${MARCH:--march=x86-64-v2}" -DTYPE30 -I"$T/pdp1" -I"$B" -I/usr/include/freetype2)
"${cc[@]}" -w -c -o "$T/pdp1.o" "$T/pdp1/pdp1.c"
"${cc[@]}" -Wall -Wextra -Wno-parentheses -Wno-sign-compare -Wno-unused-result -Wno-pointer-sign \
  -Wno-missing-field-initializers -o "$OUT/bin/pdp1view" "$HERE/src/pdp1view.c" "$T/pdp1.o" \
  -lX11 -lXext -lfreetype -lpng16 -lm
cp "$SRC"/tapes/{spacewar48.rim,snowflake_sa-100.bin,et.rim} "$OUT/tapes/"
# The project's tapes/minskytron.rim has no program at its start address; this is Peter Samson's tape.
cp "$B/pdp1/tapes/minskytron.rim" "$OUT/tapes/"
cp "$SRC/src/pdp1_periph/DejaVuSansMono.ttf" "$OUT/font.ttf"
cp "$HERE/LICENSE.dejavu" "$OUT/"
cp "$SRC/LICENSE" "$OUT/LICENSE.pidp1"
cp "$B/LICENSE" "$OUT/LICENSE.blincolnlights"
