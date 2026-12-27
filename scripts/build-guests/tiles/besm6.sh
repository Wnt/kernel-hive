#!/bin/bash
# =============================================================================
# tiles/besm6.sh — the museum's BESM-6 (docs/guests/besm6.md).
#
# Builds, on this host, everything assets/besm6 holds:
#   bin/besm6   SIMH's BESM-6 (github.com/besm6/simh) with scripts/besm6/patches
#   bin/glass   scripts/besm6/glass, the screen of the Videoton-340 terminal
#   disks/      five disk images of DISPAK's system, as the project publishes them;
#               on that of the KRAB system the programs of scripts/besm6/machine/decks
#   besm6.ini, boot_dispak.b6
#
# The licence of the disk images and of the VT-340 font is not stated at their
# source: neither they nor glass/font.h, made from the font, are in this repo.
# The container's Debian tree is not here: the station reads that of the PERQ
# (tiles/perq.sh --rootfs).
#
# Needs: gcc patch git curl python3-pil libsdl2-dev, under four minutes, most of it to type the programs in.
# usage: besm6.sh [--build] [--stage]   (none: both)
# env:   WORK (the bench, default /data/vms/sandbox/besm6-build) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "$HERE/../../besm6" && pwd)"
WORK="${WORK:-/data/vms/sandbox/besm6-build}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/besm6
SIMH_REV=9f456069554cd87fc8821da91b75f6ecdc13cbb6
PAGES=https://raw.githubusercontent.com/besm6/besm6.github.io/88f05f355586bb68dad646b28e5a58048c7c02a9/download

do_build=0 do_stage=0
[ $# -gt 0 ] || do_build=1 do_stage=1
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --stage) do_stage=1 ;;
    *) sed -n '2,23p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
log() { printf '[build:besm6] %s\n' "$*" >&2; }

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK/dl" && cd "$WORK"
  [ -d git-simh ] || git clone -q --bare --filter=blob:none https://github.com/besm6/simh git-simh
  for d in sbor2053 sbor2048 krab2063 svs2048 alt2048; do
    [ -f "dl/$d.bin" ] || curl -fsSL -o "dl/$d.bin" "$PAGES/disks/$d.bin"
  done
  [ -f dl/VT-340-0513.ttf ] || curl -fsSL -o dl/VT-340-0513.ttf "$PAGES/fonts/VT-340-0513.ttf"
  (cd dl && sha256sum -c --quiet) <<'SUMS'
a9bdbbdd0f0eaf517fd09c86b30ad1917c41c06f9986cb9d50c3704fd9c60342  sbor2053.bin
844919c089de8afad8f2adbf428a2013f780b2679f377e9506f834d03433dc51  sbor2048.bin
e3bb28e4bb816eefac2b2513758d843c05ef6bd4b66e447f11e637c7c7d3f6fc  krab2063.bin
75617c04fee7d90dfce12d7ea82fe8c5ae88897825508094313f970ace59b69b  svs2048.bin
45ecfa45bb6d75829ec0690c6b47994aabbb238778a6714375044dab8c220a80  alt2048.bin
a6cc5df24542315f03fcf9fd031c56b8f12fbebb1974c84782703e9b0f755b9f  VT-340-0513.ttf
SUMS
  rm -rf "$OUT" tree && mkdir -p tree/simh tree/glass "$OUT"/{bin,disks}
  git -C git-simh archive "$SIMH_REV" | tar -xf - -C tree/simh
  patch -s -d tree/simh -p1 <"$SRC/patches/0001-lamps-for-a-front-end.patch"
  log "emulator"
  nice -n 19 bash "$SRC/build-besm6.sh" "$WORK/tree/simh" "$OUT/bin/besm6"
  log "window"
  cp "$SRC/glass/glass.c" tree/glass/
  python3 "$SRC/glass/mkfont.py" dl/VT-340-0513.ttf >tree/glass/font.h
  gcc -O2 -Wall -D_GNU_SOURCE -o "$OUT/bin/glass" tree/glass/glass.c -lSDL2
  strip "$OUT/bin/glass"
  cp dl/*.bin "$OUT/disks/"
  cp "$SRC/machine/besm6.ini" tree/simh/BESM6/demo/boot_dispak.b6 "$OUT/"
  log "the programs, typed in at the terminal"
  nice -n 19 python3 "$SRC/machine/seed-krab.py" "$OUT" "$SRC/machine/decks" "$WORK/krab.bin"
  mv -f "$WORK/krab.bin" "$OUT/disks/krab2063.bin"
fi

if [ "$do_stage" = 1 ]; then
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -cf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf .new; mkdir .new; tar -xf - -C .new --no-same-owner
      rm -rf bin decks disks; mv -f .new/* .; rmdir .new; chmod -R a+rX bin disks besm6.ini boot_dispak.b6
      sha256sum bin/* disks/* besm6.ini boot_dispak.b6 >MANIFEST.sha256; cat MANIFEST.sha256"
fi
