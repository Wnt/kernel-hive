#!/usr/bin/env bash
# =============================================================================
# tiles/amiga.sh — media and golden for the Amiga 500 + Workbench 1.3 station.
#
# Host-native FS-UAE (no QEMU, no kiosk, no X): the emulator is built by
# build-fsuae-native.sh (FSUAE_STATION=amiga) and started by
# streamhost/stations/fsuae-native/x11-runtime.sh. docs/guests/amiga500.md.
#
#   amiga.sh          stage the Kickstart ROM and the Workbench boot ADF into
#                     the station's assets dir, hash-verified. The bits are
#                     copyrighted: they come from the media archive or their
#                     preservation mirrors and are NEVER committed.
#   amiga.sh --bake   make the golden: cold-boot the pristine floppy in the
#                     station dir, wait for the desktop, save the machine and
#                     the floppy as it was at that moment. Station STOPPED.
#
# The golden is three things that belong together:
#   disk/workbench13.adf               the floppy (Workbench writes to it while
#                                      it boots, so not the pristine image)
#   sta/Default/Saved State 1.uss      the machine; names the floppy by its
#                                      absolute path, so bake in the real dir
#   FS_UAE_MOUSEHACK_ADDR              in station.env.fixture; --bake prints it
# --bake keeps the previous pair as *.prev.
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
# shellcheck disable=SC1091
. "$HERE/../lib/media-cache.sh"
set -e

ASSETS="${ASSETS:-/data/vms/streamhost/assets/amiga}"
BASE="${BASE:-/data/vms/streamhost/stations/amiga}"
# sha256, not md5: the archive finds a sha256 at once and hashes every blob it
# holds for an md5.
KICK_SHA=ee05862d8102a08436ac4056da7d549db31625c7d47b24dfb7b3c9a5c113ca53 # Kickstart 1.3 rev 34.005, 256 KiB
WB_SHA=3610df193fdbbfbd88da695732a5c3ed63e77ed3de20e187201289e3915bb2c2   # Workbench 1.3 (34.20) boot disk, 880 KiB
KICK_URL="https://archive.org/download/commodore-amiga-firmware/Kickstart%20v1.3%20r34.005%20%281987-12%29%28Commodore%29%28A500-A1000-A2000-CDTV%29%5B%21%5D.zip"
WB_URL="https://amigamuseum.emu-france.info/Fichiers/ADF/Installation,%20Kickstars,%20Workbench%20Tutorials%20&%20Promotional/Workbench%201.3%20%2834.20%29%20-%20Boot%20%28Commodore%29%20%281988%29.zip"

log() { printf '[build:amiga] %s\n' "$*" >&2; }
die() {
  log "ERROR: $*"
  exit 1
}
sha_ok() { [ -f "$1" ] && [ "$(sha256sum "$1" | cut -d' ' -f1)" = "$2" ]; }

# stage <sha256> <dest> <label> <zip url>: archive first, mirror (a zip) second.
stage() {
  local sha="$1" dest="$2" label="$3" url="$4" tmp f
  sha_ok "$dest" "$sha" && return 0
  media_cache_require "sha256:$sha" "$dest" "$label" 2>/dev/null && return 0
  tmp="$(mktemp -d)"
  curl -fSL --retry 3 -o "$tmp/m.zip" "$url" || die "cannot fetch $label from $url"
  python3 -m zipfile -e "$tmp/m.zip" "$tmp/x"
  while IFS= read -r f; do
    sha_ok "$f" "$sha" || continue
    media_cache_put "$f" "$label" "amiga station" "$url" >/dev/null
    install -m 0644 "$f" "$dest"
  done < <(find "$tmp/x" -type f)
  rm -rf "$tmp"
  sha_ok "$dest" "$sha" || die "$label: the mirror no longer serves sha256 $sha"
}

bake() {
  local pid addr sta="$BASE/sta/Default"
  systemctl is-active --quiet streamhost@amiga && [ "$BASE" = /data/vms/streamhost/stations/amiga ] &&
    die "stop streamhost@amiga first"
  sha_ok "$ASSETS/workbench13.adf" "$WB_SHA" || die "stage the media first"
  mkdir -p "$BASE/disk" "$sta"
  [ -f "$BASE/disk/workbench13.adf" ] && cp -a "$BASE/disk/workbench13.adf" "$BASE/disk/workbench13.adf.prev"
  [ -f "$sta/Saved State 1.uss" ] && mv "$sta/Saved State 1.uss" "$sta/Saved State 1.uss.prev"
  install -m 0644 "$ASSETS/workbench13.adf" "$BASE/disk/workbench13.adf"
  SH_STATION=amiga FSUAE_NATIVE_BASE="$BASE" SH_IDLE_PAUSE_SECS=0 \
    FSUAE_NATIVE_BIN="$ASSETS/fsuae-native/bin/fs-uae" FSUAE_NATIVE_KICK="$ASSETS/kick13.rom" \
    FSUAE_NATIVE_MODEL=A500 FSUAE_NATIVE_FLOPPIES=workbench13.adf SH_AUDIO_FIFO="$BASE/audio.fifo" \
    FSUAE_NATIVE_MEM_ARGS="--floppy_drive_volume=100 --floppy_drive_volume_empty=100" \
    FSUAE_NATIVE_EXTRA_ARGS="--writable_floppy_images=1 --save_states_dir=$BASE/sta" \
    bash "$REPO/streamhost/stations/fsuae-native/x11-runtime.sh" </dev/null
  # The boot sits on an unchanging AmigaDOS window for half a minute, so wait
  # for the orange label of the disk icon, not for a still picture; then let the
  # drive stop.
  python3 - "$REPO/scripts/shmshot.py" "$BASE/fb.shm" "$BASE/work/bake.ppm" <<'PY' || die "no desktop within 150 s"
import subprocess
import sys
import time

from PIL import Image

t0 = time.time()
while time.time() - t0 < 150:
    subprocess.run([sys.executable, *sys.argv[1:4]], stdout=subprocess.DEVNULL, check=True)
    im = Image.open(sys.argv[3]).convert("RGB")
    if im.size == (640, 512) and im.getpixel((600, 450))[2] > 120:
        box = im.crop((570, 85, 615, 120)).getcolors(4096)
        if sum(n for n, (r, g, _) in box if r > 240 and 100 < g < 200) > 10:
            print(f"desktop after {time.time() - t0:.0f} s")
            break
    time.sleep(1)
else:
    sys.exit(1)
time.sleep(8)
PY
  python3 "$REPO/streamhost/guest-agents/irix/mctl.py" "$BASE/ctl.sock" --timeout 60 SAVEST "$sta/bake.uss"
  cp "$BASE/work/workbench13.adf" "$BASE/disk/workbench13.adf"
  mv "$sta/bake.uss" "$sta/Saved State 1.uss"
  addr="$(sed -n 's/.*mousehack registered at \([0-9a-f]*\).*/\1/p' "$BASE/fs-uae.log" | tail -1)"
  pid="$(cat "$BASE/mame.pid")"
  [ "$(readlink "/proc/$pid/exe")" = "$(readlink -f "$ASSETS/fsuae-native/bin/fs-uae")" ] && kill "$pid"
  log "golden baked in $BASE; station.env.fixture must say FS_UAE_MOUSEHACK_ADDR=$addr"
}

case "${1:-}" in
  "")
    mkdir -p "$ASSETS"
    stage "$KICK_SHA" "$ASSETS/kick13.rom" "amiga/kick13.rom" "$KICK_URL"
    stage "$WB_SHA" "$ASSETS/workbench13.adf" "amiga/workbench13.adf" "$WB_URL"
    log "media staged in $ASSETS"
    ;;
  --bake) bake ;;
  *) die "usage: amiga.sh [--bake]" ;;
esac
