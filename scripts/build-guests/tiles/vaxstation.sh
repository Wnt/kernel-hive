#!/bin/bash
# =============================================================================
# tiles/vaxstation.sh — VMS on a VAXstation II/GPX (docs/guests/vaxstation.md).
#
#   --build  the simulator: microvax2 of github.com/tenox7/simh with two patches,
#            into $WORK/assets/bin. Two cores, about a minute.
#   --kit    the disk with VMS 5.5-2, fetched, checked and unpacked into $WORK/kit
#   --stage  $WORK/assets to labhost
#
# The saved desktop, assets/desk.sav with its disk assets/desk.dsk, is made by hand from
# the kit: docs/guests/vaxstation.md, "The saved desktop". The container's Debian tree is
# the PERQ's (tiles/perq.sh).
#
# Needs: gcc make patch python3 libsdl2-dev libpng-dev.
# usage: vaxstation.sh [--build] [--kit] [--stage]
# env:   WORK (default /data/vms/sandbox/vaxstation-build) · JOBS (2) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "$HERE/../vaxstation" && pwd)"
IDLE_PATCH="$(cd "$HERE/../patches" && pwd)/simh-idle-after-host-stop.patch"
WORK="${WORK:-/data/vms/sandbox/vaxstation-build}"
JOBS="${JOBS:-2}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/vaxstation
SIMH_REV=7a3e8e2
KIT=vaxstation2gpx-vms552-simh
KIT_URL="${VAXSTATION_KIT_URL:-http://osarchive.dmtr.ru/os/vms/Virtual/$KIT.tar.lz}"
KIT_SHA=ead19df8909dc21194949125bad4441eb0793c6169ddd992d646e693ea5a3d54

do_build=0 do_kit=0 do_stage=0
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --kit) do_kit=1 ;; --stage) do_stage=1 ;;
    *) sed -n '2,20p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
[ $# -gt 0 ] || do_build=1 do_kit=1
log() { printf '[build:vaxstation] %s\n' "$*" >&2; }

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK" "$OUT/bin" && cd "$WORK"
  [ -d simh.git ] || git clone -q --bare --filter=blob:none https://github.com/tenox7/simh simh.git
  rm -rf simh && mkdir simh
  git -C simh.git archive "$SIMH_REV" | tar -xf - -C simh
  cd simh
  patch -p1 --binary <"$SRC/simh-vaxstation.patch"
  # The source has CRLF line endings, the shared patch has not.
  sed 's/$/\r/;s/^\(---.*\|+++.*\|@@.*\)\r$/\1/' "$IDLE_PATCH" | patch -p1 --binary
  log "simulator"
  nice -n 19 make -j"$JOBS" microvax2 >"$WORK/make.log" 2>&1 || {
    tail -n 30 "$WORK/make.log" >&2
    exit 1
  }
  install -m 0755 BIN/microvax2 "$OUT/bin/microvax2"
  strip "$OUT/bin/microvax2"
  cp LICENSE.txt "$OUT/LICENSE.simh"
fi

if [ "$do_kit" = 1 ]; then
  mkdir -p "$WORK/kit" && cd "$WORK"
  [ -s "$KIT.tar.lz" ] || curl -fL -o "$KIT.tar.lz" "$KIT_URL"
  echo "$KIT_SHA  $KIT.tar.lz" | sha256sum -c - >&2
  python3 -I "$SRC/lunzip.py" "$KIT.tar.lz" | tar -xf - -C "$WORK/kit" --strip-components=1
  log "kit in $WORK/kit; boot it from there with $SRC/boot.ini"
fi

if [ "$do_stage" = 1 ]; then
  cp "$SRC/station.ini" "$OUT/"
  for f in bin/microvax2 desk.sav desk.dsk nvram.bin; do
    [ -s "$OUT/$f" ] || {
      log "missing $OUT/$f"
      exit 1
    }
  done
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -S -czf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf .new; mkdir .new; tar -xzf - -C .new --no-same-owner
      rm -rf bin; mv -f .new/* .; rmdir .new; chmod -R a+rX .
      sha256sum bin/* station.ini desk.sav desk.dsk nvram.bin >MANIFEST.sha256; cat MANIFEST.sha256"
fi
