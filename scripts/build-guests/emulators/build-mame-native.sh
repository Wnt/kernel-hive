#!/bin/bash
# =============================================================================
# build-guests/emulators/build-mame-native.sh <station> — HOST-NATIVE MAME for
# a de-bridged station: the spike's build-mame-atarist.sh, generalized per the
# conversion brief (docs/lab/DEBRIDGE-CONVERSION-BRIEF.md §4 step 2).
#
# One engine, per-station stanzas under native.d/<station>.sh. A stanza sets:
#
#   NATIVE_DRIVER         machine the exhibit runs (dragon32)
#   NATIVE_SUBTARGET      MAME SUBTARGET= — also names the emitted binary
#   NATIVE_SOURCES        SOURCES= for the narrow driver build
#   NATIVE_GEOM           the station's published surface (WxH); the drawshm
#                         gate publishes at THIS size, because a converted
#                         station keeps its registry geometry — mind the
#                         800x600 stations when their stanzas arrive
#   NATIVE_MAME_ARGS      array; flags the machine needs to reach its scene
#                         (dragon32: -ext "" — DRAGONDOS otherwise)
#   NATIVE_EXTRA_PATCHES  array; e.g. mame-irix-skip-warnings.patch for
#                         MACHINE_NOT_WORKING drivers whose nag panel would
#                         otherwise BE the exhibit. dragon32 is status=good
#                         and takes none.
#   native_stage_roms <romdir>                 populate the rompath, hash-gated
#   native_boot_gate <bin> <romdir> <gatedir>  FRAMEBUFFER proof the machine
#                                              reaches its documented scene
#
# Base patches are the conversion planes and nothing else: ctlsock (input +
# checkpoint verbs; its module object is created unconditionally and is inert
# without MAME_CTL_SOCK) and drawshm (frames; inert without MAME_SHM_PATH).
# The spike-only pointer patches (ptr-tags, st-fastmouse) are NOT here — all
# nine campaign stations are keyboard-only, and the ST keeps its own builder.
#
# NO CHROOT, NO SUITE ASSERTION, unlike the bridge-era per-tile builders: the
# binary this emits runs on the host and only on the host. That is the whole
# point — mpf2/kc854's bookworm ABI chroots are exactly what conversion
# retires. The ccache is the trixie chroot's, shared with every other MAME
# build on this box (host gcc-14 and the chroot's are byte-identical, so
# objects interchange; mame-ccache.sh explains why the hash survives the
# tree name).
#
# PIN: tag mame0289 == the commit every MAME station ships. A version bump
# re-opens romset revalidation fleet-wide; it is not this script's call.
#
# Usage:
#   build-mame-native.sh <station> [work-dir] [output-binary]
#   MAME_CCACHE=0 ... # cold compile   JOBS=8 ... # cap parallelism
# Concurrent agents: pass your own work-dir; the default is stable on purpose
# so a rebuild is incremental.
# =============================================================================
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
. "$HERE/../lib/bridge-suite.sh"
# shellcheck disable=SC1091
. "$HERE/mame-ccache.sh"

say() { printf '\n== %s\n' "$*"; }
die() {
  echo "$*" >&2
  exit 1
}

# Shared smoke gate for stanzas (the operator batch-validates the scene, so
# per the 2026-08-12 directive most stanzas only prove "the machine draws
# SOMETHING on the published surface"): run the machine on drawshm for a few
# emulated seconds, count pixels with any channel above 40/255, assert a floor.
#   native_gate_nonblack <bin> <romdir> <gatedir> <floor> <emulated-secs>
native_gate_nonblack() {
  local bin="$1" roms="$2" gate="$3" floor="$4" secs="$5" lit
  rm -rf "$gate"
  mkdir -p "$gate/cfg" "$gate/nvram"
  [ "${NATIVE_SKIP_WARNINGS:-0}" = 1 ] && printf 'skip_warnings 1\n' >"$gate/ui.ini"
  (cd "$gate" && MAME_SHM_PATH="$gate/fb.shm" MAME_SHM_SIZE="$NATIVE_GEOM" \
    "$bin" "$NATIVE_DRIVER" -rompath "$roms" "${NATIVE_MAME_ARGS[@]}" \
    -video shm -sound none -nothrottle -str "$secs" -skip_gameinfo \
    -homepath . -cfg_directory ./cfg -nvram_directory ./nvram -inipath . \
    >"$gate/mame.log" 2>&1) || die "gate MAME exited non-zero; see $gate/mame.log"
  lit=$(
    python3 - "$gate/fb.shm" <<'PY'
import struct
import sys

b = open(sys.argv[1], "rb").read()
magic, _v, w, h, stride, _bpp = struct.unpack_from("<6I", b, 0)
if magic != 0x31424649:
    sys.exit("bad drawshm magic")
n = 0
for y in range(h):
    row = b[64 + y * stride : 64 + y * stride + w * 4]
    for x in range(0, w * 4, 4):
        if row[x] > 40 or row[x + 1] > 40 or row[x + 2] > 40:
            n += 1
print(n)
PY
  ) || die "drawshm mapping unreadable; see $gate/mame.log"
  [ "$lit" -ge "$floor" ] ||
    die "smoke gate: only $lit lit pixel(s) on the drawshm frame (floor $floor); see $gate/mame.log"
  echo "  smoke gate PASSED: $lit lit pixels on the published surface (floor $floor)"
}

STATION="${1:?usage: build-mame-native.sh <station> [work-dir] [output-binary]}"
STANZA="$HERE/native.d/$STATION.sh"
[ -f "$STANZA" ] || die "no conversion stanza for '$STATION': $STANZA"
NATIVE_EXTRA_PATCHES=()
NATIVE_MAME_ARGS=()
NATIVE_MAKE_ARGS=() # extra make variables, e.g. USE_SLIRP=0
# shellcheck disable=SC1090
. "$STANZA"
for v in NATIVE_DRIVER NATIVE_SUBTARGET NATIVE_SOURCES NATIVE_GEOM; do
  [ -n "${!v:-}" ] || die "$STANZA does not set $v"
done
declare -F native_stage_roms >/dev/null || die "$STANZA does not define native_stage_roms"
declare -F native_boot_gate >/dev/null || die "$STANZA does not define native_boot_gate"

WORK="${2:-/data/vms/sandbox/BUILD-native-$STATION}"
OUT="${3:-/data/vms/streamhost/assets/$STATION/mame-native/$NATIVE_SUBTARGET}"
ROMS="$(dirname "$OUT")/roms"
# A machine that only a fork of MAME emulates names it with NATIVE_MAME_GIT, and
# pins it with NATIVE_MAME_TAG = NATIVE_MAME_BASE = the commit (datarover).
UPSTREAM="${MAME_GIT_URL:-${NATIVE_MAME_GIT:-https://github.com/mamedev/mame.git}}"
JOBS="${JOBS:-$(nproc)}"
# PIN: tag mame0289 == the commit every MAME station ships, UNLESS a stanza
# overrides it. A stanza sets NATIVE_MAME_TAG + NATIVE_MAME_BASE together
# (never one without the other) when the fleet pin cannot boot its machine —
# domainos is the first: 0.289's DN3500 Normal-mode keyboard self-test hangs
# forever (docs/lab/DOMAINOS-WAVE.md "wall 1"), 0.276 boots fine. Every
# station that does not set these gets exactly the fleet pin, byte-identical
# to before this override existed.
MAME_TAG="${NATIVE_MAME_TAG:-mame0289}"
MAME_BASE="${NATIVE_MAME_BASE:-f34f02505e32c1993c6a782b6814232cbfc74e36}"
PATCHDIR="$HERE/../patches"
# mame-kiosk-no-ui: a station streams the guest's framebuffer and NOTHING
# else — no savestate popmessage, no FPS overlay, no menus (env-gated on
# MAME_NO_UI, which the shared launcher sets).
# A stanza pinned to a different MAME_TAG needs its own base-patch variants
# (same behaviour, different hunk context — see the *-0276.patch headers for
# why a straight reuse of the 0289 hunks cannot apply) via NATIVE_BASE_PATCHES;
# every other station keeps this exact trio, unchanged.
if [ -z "${NATIVE_BASE_PATCHES+set}" ]; then
  NATIVE_BASE_PATCHES=(mame-ctlsock.patch mame-drawshm.patch mame-kiosk-no-ui.patch)
fi
PATCHES=(
  "${NATIVE_BASE_PATCHES[@]}"
  "${NATIVE_EXTRA_PATCHES[@]}"
)
for p in "${PATCHES[@]}"; do
  [ -f "$PATCHDIR/$p" ] || die "missing patch: $PATCHDIR/$p"
done

# ---------------------------------------------------------------------------
# 1. source tree, pinned and patched
# ---------------------------------------------------------------------------
mkdir -p "$WORK"
cd "$WORK"
if [ ! -d mame/.git ]; then
  say "cloning MAME (--filter keeps a big repo bearable)"
  git clone -q --filter=blob:none "$UPSTREAM" mame
fi
cd mame
# A station whose stanza overrides NATIVE_MAME_TAG gets its own WORK dir by
# convention (callers pass one, e.g. BUILD-native-domainos), but the default
# WORK dir is keyed on $STATION alone — so if this station's own tag ever
# changes, or a tree gets reused across a manual experiment, refuse to build
# an incremental rebuild against build objects (kept on purpose, "git clean
# -fd" NOT "-x") left over from a DIFFERENT MAME version rather than silently
# mixing object files across tags.
if EXISTING_TAG="$(git describe --tags --exact-match 2>/dev/null)"; then
  [ "$EXISTING_TAG" = "$MAME_TAG" ] ||
    die "$WORK/mame is checked out at $EXISTING_TAG, not $MAME_TAG — remove it or pass a different work-dir (stale build objects from a different MAME version must not be reused)"
fi
git fetch -q --tags origin
git checkout -q "$MAME_TAG"
git reset -q --hard "$MAME_TAG"
git clean -qfd # NOT -x: keeps build objects, so a rebuild is minutes
[ "$(git rev-parse HEAD)" = "$MAME_BASE" ] ||
  die "tag $MAME_TAG is not commit $MAME_BASE (upstream tag moved?)"
# Dry-run each patch IMMEDIATELY BEFORE applying it, never all-then-all: a
# stack may be dependent, so a dry-run of the whole list against the unpatched
# tree would report failures that are not real (irix-mame-stack.sh's rule).
for p in "${PATCHES[@]}"; do
  patch -p1 --dry-run -f <"$PATCHDIR/$p" >/dev/null 2>&1 ||
    die "$p does not apply to $MAME_TAG (after the patches before it)"
  patch -p1 -f <"$PATCHDIR/$p" >/dev/null
  echo "  applied $p"
done

# ---------------------------------------------------------------------------
# 2. build
# ---------------------------------------------------------------------------
CACHE="${MAME_CCACHE_DIR:-/var/cache/kh-ccache}"
mame_ccache_prepare_host "$CACHE" "$WORK"
CC_BEFORE="$(mame_ccache_counters "$CACHE")"

say "building MAME $MAME_TAG (SUBTARGET=$NATIVE_SUBTARGET) on the host with $JOBS jobs"
nice -n 5 make SUBTARGET="$NATIVE_SUBTARGET" SOURCES="$NATIVE_SOURCES" \
  NOWERROR=1 USE_QTDEBUG=0 REGENIE=1 "${NATIVE_MAKE_ARGS[@]}" "${MAME_MAKE_CC_ARGS[@]}" -j"$JOBS"

[ -x "$WORK/mame/$NATIVE_SUBTARGET" ] || die "build completed without a $NATIVE_SUBTARGET binary"
mame_ccache_report "$CC_BEFORE" "$(mame_ccache_counters "$CACHE")"

mkdir -p "$(dirname "$OUT")"
install -m 755 "$WORK/mame/$NATIVE_SUBTARGET" "$OUT"
"$OUT" -listxml "$NATIVE_DRIVER" >/dev/null 2>&1 ||
  die "the built binary does not know driver $NATIVE_DRIVER"

# ---------------------------------------------------------------------------
# 3. rompath, then the two framebuffer gates
# ---------------------------------------------------------------------------
say "staging the $STATION rompath"
native_stage_roms "$ROMS"

say "boot gate: the machine must reach its documented scene on the framebuffer"
native_boot_gate "$OUT" "$ROMS" "$WORK/gate"

# The generic size gate stays even though a stanza's boot gate may already read
# the mapping: every stanza gets the byte-count discipline (64 + w*h*4 at the
# station's PUBLISHED geometry) whether or not its scene proof does.
say "drawshm gate: -video shm must publish $NATIVE_GEOM"
SHMDIR="$WORK/shmgate"
rm -rf "$SHMDIR"
mkdir -p "$SHMDIR"
printf 'skip_warnings 1\n' >"$SHMDIR/ui.ini"
(cd "$SHMDIR" && MAME_SHM_PATH="$SHMDIR/fb.shm" MAME_SHM_SIZE="$NATIVE_GEOM" \
  "$OUT" "$NATIVE_DRIVER" -rompath "$ROMS" "${NATIVE_MAME_ARGS[@]}" \
  -video shm -sound none -nothrottle -str 8 -skip_gameinfo \
  -homepath . -cfg_directory ./cfg -nvram_directory ./nvram -inipath . \
  >"$SHMDIR/mame.log" 2>&1) || die "MAME -video shm exited non-zero; see $SHMDIR/mame.log"
GW="${NATIVE_GEOM%x*}"
GH="${NATIVE_GEOM#*x}"
SHMBYTES="$(stat -c %s "$SHMDIR/fb.shm" 2>/dev/null || echo 0)"
[ "$SHMBYTES" = "$((64 + GW * GH * 4))" ] ||
  die "drawshm published $SHMBYTES bytes, expected $((64 + GW * GH * 4)); see $SHMDIR/mame.log"

say "done"
sha256sum "$OUT"
cat <<EOF

Station: $STATION (host-native conversion)
Binary:  $OUT
Source:  MAME $MAME_TAG ($MAME_BASE), SOURCES=$NATIVE_SOURCES
Patches: ${PATCHES[*]}
Rompath: $ROMS
Shm:     $SHMDIR/fb.shm — $SHMBYTES bytes = 64 + ${GW}x${GH}x4
Run it:  $OUT $NATIVE_DRIVER -rompath $ROMS ${NATIVE_MAME_ARGS[*]} -video shm
         with MAME_SHM_PATH/MAME_SHM_SIZE + MAME_CTL_SOCK for the daemon
EOF
