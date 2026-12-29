#!/bin/bash
# =============================================================================
# tiles/nokia9300.sh — stage the host-native nokia9300 station: EKA2L1, the
# Symbian emulator (our fork github.com/Wnt/EKA2L1, branch s80-integration,
# GPL-3), running the Nokia 9300 Communicator's OWN firmware (RAE-6, fw 5.22
# of 2005-11-16: Symbian OS 7.0s, Series 80 v2) on the FULL ROM STACK — the
# fixture's NOKIA_EMU_ENV sets EKA2L1_ROM_WSERV=1 EKA2L1_ROM_FBS=1, so the
# firmware's own window server, font and bitmap server and Eikon paint the
# screen (operator decision 28, 2026-09-25). Three outputs, ONE combination
# with the launcher (streamhost/stations/nokia9300/x11-runtime.sh) and the
# fixture's emulator switches:
#
#   $OUT/eka2l1/      the emulator build: eka2l1_qt + compat/ patch/ resources/
#                     scripts/, made by scripts/build-guests/emulators/
#                     build-eka2l1.sh (pinned fork commit, a trixie build root
#                     under systemd-nspawn, the shared ccache, mold). This
#                     script only calls it with the station's paths.
#   $OUT/rootfs/      the container runtime root that builder makes with
#                     --rootfs (Qt 6 + Mesa runtime closure, Xvfb, xdotool,
#                     x11-utils), uid-shifted to the station's own base.
#   $STATION/golden/  the device data dir — EKA2L1/config.yml and
#                     EKA2L1/data/{devices.yml, roms/rae-6/SYM.ROM,
#                     drives/{c,d,e,z}} — hash-gated against the ledger below.
#                     NEVER in git (Nokia firmware); staged on the box under
#                     $MEDIA. The golden is agent F1's working data dir of
#                     2026-09-24 (the dev-box run that first painted Desk,
#                     Documents, Sheet and Web; agent I2's proof base) plus:
#                     C:\System\SharedData\10000865.ini — the ROM's own default
#                     with LanguageSelectionDone=1, so Startup's first-boot
#                     language wizard (which captures the application keys and
#                     Menu until it completes) never greets a visitor; the four
#                     Series 80 UI TrueType fonts (swabiu/swabru/swariu/swarru
#                     from the S80 DP2.0 SDK's Z: drive) in Z:\system\fonts —
#                     both dumps lack them and the UI falls back to a serif;
#                     machine-uid 0x101F8DDB (the 9300's own) in devices.yml;
#                     config.yml keyboard-layout-index 6 (Nordic, the keyboard
#                     the station's drawing shows) and UPnP off; agent B6's
#                     Desk first-boot state (Shortcuts.dat, desk.ini,
#                     SharedData 101f8e4f.ini); agent L1's Helsinki files in
#                     C:\System\Data (Wldsvr.dat home city Helsinki +120 min,
#                     LOCALE.D00 European date / 24 h / EU summer time,
#                     nitzlookup.db) — the guest wrote them after Clock ›
#                     Change city; without Wldsvr.dat the ROM's New York home
#                     city returns after the first Telephone/Calendar start.
#
# Usage — as root on labhost (debootstrap + systemd-nspawn), e.g. from CT950:
#   scripts/dev/labrun -c 'bash <repo>/scripts/build-guests/tiles/nokia9300.sh --build --rootfs --golden'
#   --build    build + install the emulator (incremental; a cold build is ~25 min
#              — run it detached and poll build-eka2l1.sh's log)
#   --rootfs   also create/top up the runtime root (implies --build)
#   --golden   install the golden data dir from $MEDIA after the hash gate
# env: OUT STATION MEDIA UIDBASE, plus build-eka2l1.sh's own (WORK, JOBS,
#   EKA2L1_FORK_BRANCH, EKA2L1_FORK_PIN). GOLDEN_OVERLAY (optional): a staged
#   dir laid over the gated golden before the swap, every file of it checked
#   against its own MANIFEST.sha256 (sha256sum format, paths relative to the
#   golden root). Default: the staged overlay that adds
#   C:\System\Programs\SysState.exe — tools/s80-sysstate built from the
#   pinned fork tree (state publisher + the ROM window bridge's snapshots),
#   which the ROM window server's STARTUP directive launches; without it
#   Desk still boots but `ekactl list/focus/switch` never answer. Set
#   GOLDEN_OVERLAY= (empty) for the bare ledger golden.
# =============================================================================
set -euo pipefail

OS_ID=nokia9300
HERE="$(cd "$(dirname "$0")" && pwd)"
EMU_BUILDER="$HERE/../emulators/build-eka2l1.sh"
OUT="${OUT:-/data/vms/streamhost/assets/nokia9300}"
STATION="${STATION:-/data/vms/streamhost/stations/nokia9300}"
MEDIA="${MEDIA:-/data/assets-staging/symbian-s80/nokia9300-golden/xdg}"
# 40 x 65536: `kh-claim uidbase 2621440`, clear of CT 950/951's subuid range
# and of every other contained station (lisa 200000, medley 1966080, ...).
UIDBASE="${UIDBASE:-2621440}"
GOLDEN_OVERLAY="${GOLDEN_OVERLAY-/data/assets-staging/symbian-s80/nokia9300-overlay}"
# The fork commit the station runs — ONE combination with the golden, the
# SysState overlay and the launch switches: s80-integration @ 5f91da86c
# (2026-12-29) = cad16c8cb + faxes (the ROM's message server, a fax line on a
# unix socket, the 7.0s icon sizes, KDefaultDrive); cad16c8cb (2026-12-23) = ddc13d3ab + the saved locale's summer time following the
# date; ddc13d3ab (2026-12-23) = d9bd13ac9 + s80-connmon (RConnection monitoring for the
# Connection manager, URL recognition for Desk web links); d9bd13ac9
# (2026-12-20) = 0c22e86bb (content wave, 2026-09-28: 0dd7cab29, agent I10's
# every Series 80 branch of the wave I2-I9 + the full ROM stack s80-rom-full
# @ 20ee52b11 + the sub-byte bitmap expander G4; s80-content @ 93df7a8fb,
# CB1; s80-opl-desk, CB3) + s80-open-doc (File manager opens what the device
# saves: the 7.0s StartDocument/recognition ops, native documents by their
# UIDs, RFs::NotifyChange; printing: an orderly TCP close, Write data copied
# on arrival, an empty Write completes, RComm::Open fails honestly).
export EKA2L1_FORK_BRANCH="${EKA2L1_FORK_BRANCH:-s80-integration}"
export EKA2L1_FORK_PIN="${EKA2L1_FORK_PIN:-5f91da86cd0784c6255daf42ffd4a4143c28d3e6}"

# The golden ledger (golden v6, measured 2026-12-29: v5 + the fax
# numbers in Contacts and language 10; docs/guests/nokia9300.md §Golden).
# TREE = sha256 of `find . -type f -print0 | LC_ALL=C sort -z | xargs -0
# sha256sum` run inside $MEDIA.
GOLDEN_FILES=3432
GOLDEN_BYTES=89967959
GOLDEN_TREE_SHA=1d99220abcf12644d1408610f4e0833759a069aab8f7981673a59906f5eb58d5
ROM_REL=EKA2L1/data/roms/rae-6/SYM.ROM
ROM_BYTES=17825792
ROM_SHA=ca4b0bc929519b046994c8501b0135b688d8d7910d6669f4791805e3ab373596

log() { printf '[build:%s] %s\n' "$OS_ID" "$*" >&2; }
die() {
  log "ERROR: $*"
  exit 1
}

BUILD=0
ROOTFS=0
GOLDEN=0
for a in "$@"; do
  case "$a" in
    --build) BUILD=1 ;;
    --rootfs)
      BUILD=1
      ROOTFS=1
      ;;
    --golden) GOLDEN=1 ;;
    *) die "unknown argument $a (usage: nokia9300.sh [--build] [--rootfs] [--golden])" ;;
  esac
done
[ "$BUILD$GOLDEN" != 00 ] || die "nothing to do — pass --build, --rootfs and/or --golden"

# ---------------------------------------------------------------------------
# the emulator (+ runtime root): delegated to the fork's builder
# ---------------------------------------------------------------------------
if [ "$BUILD" = 1 ]; then
  [ -f "$EMU_BUILDER" ] ||
    die "no $EMU_BUILDER — the EKA2L1 builder lands with agent D1's branch (eka2l1-builder)"
  args=()
  [ "$ROOTFS" = 1 ] && args+=(--rootfs)
  log "EKA2L1: OUT=$OUT RUNROOT=$OUT/rootfs UIDBASE=$UIDBASE ${args[*]}"
  RUNROOT="$OUT/rootfs"
  export OUT RUNROOT UIDBASE
  bash "$EMU_BUILDER" "${args[@]}"
  [ -x "$OUT/eka2l1/eka2l1_qt" ] || die "the builder finished but $OUT/eka2l1/eka2l1_qt is missing"
  if [ "$ROOTFS" = 1 ]; then
    [ "$(stat -c %u "$OUT/rootfs")" = "$UIDBASE" ] ||
      die "$OUT/rootfs is owned by uid $(stat -c %u "$OUT/rootfs"), not the station base $UIDBASE"
    for t in Xvfb xkbcomp xdotool xwininfo; do
      [ -x "$OUT/rootfs/usr/bin/$t" ] || die "the runtime root has no /usr/bin/$t"
    done
  fi
fi

# ---------------------------------------------------------------------------
# the golden data dir: hash gate, then an atomic swap that keeps the previous
# ---------------------------------------------------------------------------
if [ "$GOLDEN" = 1 ]; then
  [ -f "$MEDIA/$ROM_REL" ] || die "no golden data dir at $MEDIA (stage it on the box first)"
  [ "$(stat -c %s "$MEDIA/$ROM_REL")" = "$ROM_BYTES" ] || die "SYM.ROM size mismatch"
  [ "$(sha256sum "$MEDIA/$ROM_REL" | cut -d' ' -f1)" = "$ROM_SHA" ] || die "SYM.ROM sha256 mismatch"
  n="$(find "$MEDIA" -type f | wc -l)"
  b="$(find "$MEDIA" -type f -printf '%s\n' | awk '{s += $1} END {print s}')"
  t="$(cd "$MEDIA" && find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)"
  [ "$n" = "$GOLDEN_FILES" ] && [ "$b" = "$GOLDEN_BYTES" ] && [ "$t" = "$GOLDEN_TREE_SHA" ] ||
    die "golden ledger mismatch: $n files / $b B / tree $t (want $GOLDEN_FILES / $GOLDEN_BYTES / $GOLDEN_TREE_SHA)"
  log "golden gate ok: $n files, $b B, tree $t"
  mkdir -p "$STATION"
  rm -rf "$STATION/golden.new"
  cp -a "$MEDIA" "$STATION/golden.new"
  if [ -n "${GOLDEN_OVERLAY:-}" ]; then
    [ -f "$GOLDEN_OVERLAY/MANIFEST.sha256" ] || die "GOLDEN_OVERLAY=$GOLDEN_OVERLAY has no MANIFEST.sha256"
    (cd "$GOLDEN_OVERLAY" && sha256sum --quiet -c MANIFEST.sha256) || die "GOLDEN_OVERLAY hash mismatch"
    while read -r _ rel; do
      rel="${rel#\*}"
      mkdir -p "$STATION/golden.new/$(dirname "$rel")"
      cp "$GOLDEN_OVERLAY/$rel" "$STATION/golden.new/$rel"
    done <"$GOLDEN_OVERLAY/MANIFEST.sha256"
    log "overlay ok: $(wc -l <"$GOLDEN_OVERLAY/MANIFEST.sha256") file(s) from $GOLDEN_OVERLAY"
  fi
  chmod -R a+rX "$STATION/golden.new"
  if [ -d "$STATION/golden" ]; then
    rm -rf "$STATION/golden.prev"
    mv "$STATION/golden" "$STATION/golden.prev"
  fi
  mv "$STATION/golden.new" "$STATION/golden"
  log "installed $STATION/golden (previous kept as golden.prev when there was one)"
fi
