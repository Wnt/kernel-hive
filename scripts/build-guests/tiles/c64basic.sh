#!/bin/bash
# =============================================================================
# build-guests/tiles/c64basic.sh — the Commodore 64 at its BASIC V2 READY
# prompt, host-native VICE x64sc. Runs ON LABHOST as root.
#
#   c64basic.sh stage            copy the c64 station's x64sc + C64 data tree
#   c64basic.sh bake [--force]   capture sta/golden.vsf from a cold boot and
#                                prove it restores, then install it atomically
#   c64basic.sh all  [--force]   both (also what no argument does, which is
#                                how build-all.sh calls it; an existing golden
#                                is kept unless --force)
#
# ONE BINARY, TWO STATIONS. `c64` (GEOS) and `c64basic` run the SAME x64sc,
# byte for byte: stage copies it from the c64 asset tree and refuses unless
# the sha256 matches. The copy is not optional — the shared launcher reaps
# every process whose /proc/<pid>/exe lives under the station's OWN asset
# dir, so two stations pointing at one binary path would kill each other on
# every reset. To rebuild from source instead: build-vice-native.sh c64basic
# (stanza vice-native.d/c64basic.sh), which compiles the same fork pin.
#
# THE GOLDEN is captured and proven by the shared vice-bake.sh.
# =============================================================================
set -euo pipefail
# labrun runs under umask 077; the station and asset trees are 755 like every other.
umask 022

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ID=c64basic
SRC=/data/vms/streamhost/assets/c64/vice-native
OUT=/data/vms/streamhost/assets/$ID/vice-native

say() { printf '\n== %s\n' "$*"; }
die() {
  echo "c64basic: $*" >&2
  exit 1
}

stage() {
  say "stage: x64sc + C64 data from the c64 station"
  local want
  want="$(sha256sum "$SRC/bin/x64sc" | cut -d' ' -f1)"
  rm -rf "$OUT.new"
  mkdir -p "$OUT.new/bin" "$OUT.new/share/vice"
  install -m 755 "$SRC/bin/x64sc" "$SRC/bin/petcat" "$OUT.new/bin/"
  for d in common DRIVES C64; do
    cp -a "$SRC/share/vice/$d" "$OUT.new/share/vice/"
  done
  [ "$(sha256sum "$OUT.new/bin/x64sc" | cut -d' ' -f1)" = "$want" ] ||
    die "staged x64sc does not match the c64 station's ($want)"
  for f in C64/kernal-901227-03.bin C64/basic-901226-01.bin C64/chargen-901225-01.bin C64/gtk3_sym.vkm; do
    [ -s "$OUT.new/share/vice/$f" ] || die "missing $f after staging"
  done
  rm -rf "$OUT.old"
  [ -d "$OUT" ] && mv "$OUT" "$OUT.old"
  mv "$OUT.new" "$OUT"
  rm -rf "$OUT.old"
  echo "  x64sc sha256 $want (== c64)"
}

# The checkpoint: cold boot, SAVEST, restore proof, install (vice-bake.sh).
bake() {
  if [ "${1:-0}" = 1 ]; then bash "$HERE/vice-bake.sh" "$ID" --force; else bash "$HERE/vice-bake.sh" "$ID"; fi
}

force=0
[ "${2:-}" = --force ] && force=1
case "${1:-}" in
  stage) stage ;;
  bake) bake "$force" ;;
  all | "")
    stage
    bake "$force"
    ;;
  *)
    sed -n '2,30p' "$0"
    exit 2
    ;;
esac
