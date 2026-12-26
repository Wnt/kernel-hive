#!/bin/bash
# =============================================================================
# tiles/pdp7.sh — the museum's PDP-7 (docs/guests/pdp7.md).
#
# Builds, on this host, everything assets/pdp7 holds:
#   bin/pdp7        Open SIMH's PDP-7 with scripts/pdp7/patches/simh-graphic2.patch
#   bin/pdp7-glass  scripts/pdp7/glass, the window: paper, scope and card
#   image.fs        Unix of 1969 from DoctorWkt/pdp7-unix, laid out by scripts/pdp7/machine/proto
#   boot.rim, unixv0.simh, the licences
#
# The container's Debian tree is not here: the station reads that of the CDC 6600
# (tiles/cdc6600.sh --rootfs).
#
# Needs: gcc make patch perl libdatetime-perl libx11-dev, half a minute and 2 cores.
# usage: pdp7.sh [--build] [--stage]   (none: both)
# env:   WORK (the bench, default /data/vms/sandbox/pdp7-build) · JOBS (2) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$(cd "$HERE/../../pdp7" && pwd)"
WORK="${WORK:-/data/vms/sandbox/pdp7-build}"
export JOBS="${JOBS:-2}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/pdp7
SIMH_REV=87eb7d5e96f9ce0ee6ac183e20160e5c486b0712
UNIX_REV=555eb30fc76b8fa29095d32eca9a43e9b1638288

do_build=0 do_stage=0
[ $# -gt 0 ] || do_build=1 do_stage=1
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --stage) do_stage=1 ;;
    *) sed -n '2,18p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
log() { printf '[build:pdp7] %s\n' "$*" >&2; }

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK" && cd "$WORK"
  [ -d git-simh ] || git clone -q --bare --filter=blob:none https://github.com/open-simh/simh git-simh
  [ -d git-unix ] || git clone -q --bare https://github.com/DoctorWkt/pdp7-unix git-unix
  rm -rf "$OUT" tree && mkdir -p tree/simh tree/pdp7-unix
  git -C git-simh archive "$SIMH_REV" | tar -xf - -C tree/simh
  git -C git-unix archive "$UNIX_REV" | tar -xf - -C tree/pdp7-unix
  cp -r "$SRC"/{glass,machine,patches} tree/
  log "emulator, window and disk"
  (cd tree && nice -n 19 bash "$SRC/build.sh" "$OUT")
fi

if [ "$do_stage" = 1 ]; then
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -cf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf .new; mkdir .new; tar -xf - -C .new --no-same-owner
      rm -rf bin; mv -f .new/* .; rmdir .new; chmod -R a+rX bin *.simh boot.rim image.fs LICENSE.*
      sha256sum bin/* *.simh boot.rim image.fs >MANIFEST.sha256; cat MANIFEST.sha256"
fi
