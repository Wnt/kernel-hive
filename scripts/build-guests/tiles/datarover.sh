#!/bin/bash
# scripts/build-guests/tiles/datarover.sh — check the staged DataRover 840 ROM.
#
# The station has no disk: Magic Cap 3.1.2 lives in the machine's 8 MB ROM. This
# script checks the staged image and stops there; the emulator is built by
#   scripts/build-guests/emulators/build-mame-native.sh datarover <work> <out>
# whose native.d/datarover.sh puts this same file in the rompath.
set -euo pipefail

ROM="${DATAROVER_ROM_DIR:-/data/assets-staging/datarover/roms}/magiccap-usa.image"
SHA256=94785cb334f14eac00ed200af014c35972b4f25694103bc6a49b3afa280a6f1b

log() { printf '[build:datarover] %s\n' "$*" >&2; }
die() {
  log "ERROR: $*"
  exit 1
}

[ -f "$ROM" ] || die "missing $ROM (where it comes from: docs/guests/datarover.md)"
GOT="$(sha256sum "$ROM" | cut -d' ' -f1)"
[ "$GOT" = "$SHA256" ] || die "$ROM is $GOT, expected $SHA256"
log "OK: $ROM"
