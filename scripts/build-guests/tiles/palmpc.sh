#!/bin/bash
# scripts/build-guests/tiles/palmpc.sh — start the PalmPilot's PC from the win95 station's disk.
#
# It copies the Windows 95 disk, packs PalmPilot Desktop's setup and the pointer agent on a CD
# image, and stops there: the rest is done by hand in Windows, in the order of
# docs/guests/palmpc.md ("How it was made").
#   PILOT_SETUP  the folder PILOTSFW/WINDOWS/VERS2P0/DISK1 of the "PalmPilot Personal Edition
#                (USA)" CD (archive.org item redump-id-140199)
set -euo pipefail

HERE="$(cd "$(dirname "$0")/../../.." && pwd)"
SRC="${WIN95_DISK:-/data/vms/streamhost/stations/win95/win95-golden.qcow2}"
SETUP="${PILOT_SETUP:-/data/assets-staging/palmpc/DISK1}"
OUT="${WORK:-/data/vms/build-palmpc}"

log() { printf '[build:palmpc] %s\n' "$*" >&2; }
die() {
  log "ERROR: $*"
  exit 1
}

[ -f "$SETUP/SETUP.EXE" ] || die "no SETUP.EXE in $SETUP (see the head of this file)"
[ ! -e "$OUT/palmpc-golden.qcow2" ] || die "$OUT/palmpc-golden.qcow2 exists; not overwritten"
mkdir -p "$OUT/cd"
make -C "$HERE/streamhost/guest-agents" win9x-serial
cp "$HERE/streamhost/guest-agents/win9x/warpcom.exe" "$OUT/cd/WARPCOM.EXE"
cp -r "$SETUP" "$OUT/cd/PILOT"
genisoimage -quiet -J -r -o "$OUT/pilot.iso" "$OUT/cd"
qemu-img convert -U -l golden -O qcow2 "$SRC" "$OUT/palmpc-golden.qcow2"
log "OK: $OUT/palmpc-golden.qcow2 and $OUT/pilot.iso; go on with docs/guests/palmpc.md"
