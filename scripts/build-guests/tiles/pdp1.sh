#!/bin/bash
# =============================================================================
# tiles/pdp1.sh — the museum's PDP-1 (docs/guests/pdp1.md).
#
# Builds, on this host, everything assets/pdp1 holds:
#   bin/pdp1view  Angelo Papenhoff's PDP-1 with scripts/pdp1/src/pdp1view.c, the
#                 tube, the typewriter and the console in one X11 window
#   tapes/        the four paper tapes
#   font.ttf      the typewriter's letters
#
# The container's Debian tree is not here: the station reads that of the CDC 6600
# (tiles/cdc6600.sh --rootfs).
#
# Needs: gcc patch libx11-dev libxext-dev libfreetype-dev libpng-dev, a few seconds.
# usage: pdp1.sh [--build] [--stage]   (none: both)
# env:   WORK (the bench, default /data/vms/sandbox/pdp1-build) · LAB (lab)
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PDP1="$(cd "$HERE/../../pdp1" && pwd)" # build.sh and src/
WORK="${WORK:-/data/vms/sandbox/pdp1-build}"
LAB="${LAB:-lab}"
OUT="$WORK/assets"
ASSETS=/data/vms/streamhost/assets/pdp1
REPO=https://github.com/obsolescence/pidp1
REV=47fec76c74e14deb180ee8753f656ebe167e829e # its submodule blincolnlights: 412c1427

do_build=0 do_stage=0
[ $# -gt 0 ] || do_build=1 do_stage=1
for a in "$@"; do
  case "$a" in
    --build) do_build=1 ;; --stage) do_stage=1 ;;
    *) sed -n '2,18p' "${BASH_SOURCE[0]}" && exit 2 ;;
  esac
done
log() { printf '[build:pdp1] %s\n' "$*" >&2; }

if [ "$do_build" = 1 ]; then
  mkdir -p "$WORK" && cd "$WORK"
  [ -d pidp1/.git ] || git clone -q "$REPO" pidp1
  git -C pidp1 checkout -q -f "$REV"
  git -C pidp1 submodule update -q --init src/blincolnlights
  rm -rf "$OUT"
  nice -n 19 "$PDP1/build.sh" pidp1 "$OUT"
fi

if [ "$do_stage" = 1 ]; then
  log "staging $ASSETS"
  # shellcheck disable=SC2029 # the paths are this script's
  tar -C "$OUT" -cf - . |
    ssh "$LAB" "set -e; umask 022; mkdir -p $ASSETS; cd $ASSETS; rm -rf .new; mkdir .new; tar -xf - -C .new --no-same-owner
      rm -rf bin tapes; mv .new/* .; rmdir .new; chmod -R a+rX bin tapes font.ttf
      sha256sum bin/* tapes/* font.ttf >MANIFEST.sha256; cat MANIFEST.sha256"
fi
