#!/bin/bash
# =============================================================================
# build-guests/tiles/msx2.sh — stage the msx2 station's disk: a word processor and a drawing program.
#
# The disk is Philips' Compor with Aackodraw & Paint added (lib/msx_apps_disk.sh). This also
# stages the nms8250 BIOS romset MAME needs to run the machine at all.
#
# HOST-NATIVE: no chroot, no bridge base, no QEMU. The emulator plane is
# scripts/build-guests/emulators/build-mame-native.sh msx2 (a separate step,
# not run by this script) — this file touches media only.
#
# Usage: msx2.sh [--force]
# =============================================================================
set -euo pipefail

TILE=msx2
STAGING=/data/assets-staging/msx2
ASSETS=/data/vms/streamhost/assets/msx2
ROMS_ZIP="$STAGING/roms/nms8250.zip"
ROMS_ZIP_URL="https://archive.org/download/mame-0.264-roms-non-merged/MAME%200.264%20ROMs%20%28non-merged%29/nms8250.zip"
ROMS_ZIP_SHA256=42905515ecc08f11f5927697c091465207816f8849dc6fe104d277ba2dd77a42

COMPOR_ZIP="$STAGING/media/compor.zip"
COMPOR_URL="https://archive.org/download/MSX_MSX_TOSEC_2012_04_23/MSX_MSX_TOSEC_2012_04_23.zip/MSX%20MSX%20%5BTOSEC%5D/MSX%20MSX%20-%20Applications%20-%20%5BDSK%5D%20%28TOSEC-v2012-04-15_CM%29/Compor%20-%20procesador%20de%20textos%20%281985%29%28Philips%29%28NL%29%28en%29.zip"
COMPOR_SHA256=2368fe09fcce14ae0d958cc16c9cd0e030c6cfae5dbedbf896192ae8f6997a86
DRAW_ZIP="$STAGING/media/aackodp.zip"
DRAW_URL="https://archive.org/download/MAME_0.228_Software_List_ROMs_merged/MAME_0.228_Software_List_ROMs_merged.zip/msx1_flop%2Faackodp.zip"
DRAW_SHA256=4bd77eeabefe05aabbee7766b509f87e8ac71548c7695f033cc579ee9fd5648c
DISK_SHA256=c4120bf0691507d4698562b0b425b0c40a7c3e4f13a5b009ed19bfc0c7d5fb38

FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

log() { printf '[msx2 %s] %s\n' "$(date +%H:%M:%S)" "$*"; }
die() {
  echo "[msx2] ERROR: $*" >&2
  exit 1
}

fetch_verify() {
  local dest="$1" url="$2" sha="$3"
  if [ "$FORCE" -eq 1 ] || [ ! -s "$dest" ] || [ "$(sha256sum "$dest" | awk '{print $1}')" != "$sha" ]; then
    log "fetching $(basename "$dest")"
    mkdir -p "$(dirname "$dest")"
    curl -sL -A "Mozilla/5.0" -o "$dest.tmp" "$url" || die "could not fetch $url"
    mv "$dest.tmp" "$dest"
  fi
  [ "$(sha256sum "$dest" | awk '{print $1}')" = "$sha" ] ||
    die "$(basename "$dest") sha256 mismatch (expected $sha)"
}

fetch_verify "$ROMS_ZIP" "$ROMS_ZIP_URL" "$ROMS_ZIP_SHA256"
fetch_verify "$COMPOR_ZIP" "$COMPOR_URL" "$COMPOR_SHA256"
fetch_verify "$DRAW_ZIP" "$DRAW_URL" "$DRAW_SHA256"
log "roms + disk zips staged and hash-verified"

mkdir -p "$ASSETS/media"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
unzip -p "$COMPOR_ZIP" '*.dsk' >"$tmp/compor.dsk"
unzip -p "$DRAW_ZIP" '*.dsk' >"$tmp/draw.dsk"
bash "$(dirname "${BASH_SOURCE[0]}")/../lib/msx_apps_disk.sh" "$tmp/compor.dsk" "$tmp/draw.dsk" "$tmp/out.dsk"
[ "$(sha256sum "$tmp/out.dsk" | awk '{print $1}')" = "$DISK_SHA256" ] || die "composed disk sha256 mismatch"
install -m 444 "$tmp/out.dsk" "$ASSETS/media/msx2-apps.dsk.new"
mv -f "$ASSETS/media/msx2-apps.dsk.new" "$ASSETS/media/msx2-apps.dsk"
log "disk staged at $ASSETS/media/msx2-apps.dsk (hash-verified)"

log "romset ($ROMS_ZIP) is staged for build-mame-native.sh's native_stage_roms"
log "PASS: msx2 media staged; run build-mame-native.sh msx2 to build/prove the emulator"
