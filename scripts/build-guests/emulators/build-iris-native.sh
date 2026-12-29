#!/bin/bash
# =============================================================================
# build-guests/emulators/build-iris-native.sh — HOST-NATIVE Iris for the
# de-bridged `indyr4400` station (docs/lab/IRIS-DEBRIDGE-BRIEF.md, stream A).
#
# WHAT CHANGES FROM THE BRIDGE BUILDER. scripts/build-guests/tiles/indyr4400.sh
# builds iris to be COPIED INTO A DEBIAN KIOSK, which is why it has two paths:
# a bookworm debootstrap chroot (so the binary links against the frozen kiosk's
# glibc 2.36) and, on the trixie suite, a direct host build. This script has one
# path and no chroot at all, because the binary it emits runs ON THE HOST and
# only on the host — deleting the kiosk is the whole point of the conversion
# (AGENTS.md rule 13). It also retires one of the last bookworm ABI chroot
# customers.
#
# WHAT THE FORK ADDS. `Wnt/iris` is `techomancer/iris` (BSD-3) plus the
# knob-gated planes a host-native station needs, none of which upstream has:
#
#   frames   src/shmpub.rs — a rex3::Renderer installed on the NO-WINDOW branch
#            that composites with the CPU SwCompositor and publishes IFB1 into
#            $IRIS_SHM_PATH. Upstream installs a renderer in exactly one place
#            (src/ui.rs, windowed only), so with no window nothing composites
#            at all and `--ci`'s "rendering to offscreen buffer" banner is not
#            true.
#   input    a mamectl/1 listener on $IRIS_CTL_SOCK driving Ps2::push_kb /
#            push_mouse_input (stream C).
#   reset    the snapshot stack's ci_rollback/ci_restore exposed on that same
#            socket (stream D).
#   audio    a file: audio backend that plays bare s16le into a FIFO, and HAL2's
#            registers in the snapshot (without them a restore is mute).
#
# Every one is gated on its own env knob, so with the knobs unset this binary
# is behaviourally identical to upstream at $IRIS_COMMIT and the live station
# can keep running off it until cutover.
#
# THE ENV THE STATION MUST SET (measured on the iris-a rig, 2026-09-10):
#
#   IRIS_SHM_PATH=<station>/run/fb.shm   frames; unset = no frame plane at all
#   IRIS_SHM_GEOMETRY=1280x1024          REQUIRED. The VC2 decode settles at
#                                        1282x1024 and the registry declares
#                                        1280x1024; the consumer has no crop
#                                        knob, so the crop is decided here.
#                                        The two discarded columns are real
#                                        right-edge overscan, NOT black padding.
#   IRIS_CTL_SOCK=<station>/run/ctl.sock input (mamectl/1)
#   SH_SHM_DAMAGE=0                      station-side: the producer publishes a
#                                        REAL scanline band, so the daemon must
#                                        not re-derive one
#
# And the flag: --no-window, NOT --ci. --ci also swaps the SCC serial backends
# and redirects every overlay=true disk to /tmp/iris-ci-<pid>-scsiN.overlay,
# which makes EVERY launch a cold first boot -- on IRIX that is the ~7-minute
# autoconfig relink and the reboot after it, every single time. Measured: 247 s
# from the relink notice to the graphical login on the first launch, and 0 s on
# the next one once the COW overlay was station-local. The ci control socket is
# still available alongside --no-window by naming it with --ci-socket.
#
# THE TOOLCHAIN IS PINNED ON THE FORK, NOT HERE. Upstream's rust-toolchain.toml
# says `channel = "nightly"` with no date — a MOVING input, and in this lab the
# emulator binary is one third of every checkpoint (golden + binary + device set
# are ONE combination, rule 6), so an unpinned compiler makes a rebuild
# unreproducible and can orphan saved state. The fork pins a dated nightly and
# rustup honours it automatically from the checkout; this script only records
# which one it actually used.
#
# FEATURES: lightning,jitv2,gpujit,idle-pause.
#   jitv2       the CPU JIT: about five times the interpreter on CPU loops, and
#               about twice the MAME `irix` sibling (docs/guests/indyr4400.md
#               "Measured cost"). At the previous base (0540991, 2026-09) it
#               miscompiled 4Dwm and fm into SIGSEGV and had to stay off; at
#               9c3e10b4 the desktop comes up and stays up. That failure looks
#               like a bare Toolchest over a flat root with no icon column, so
#               after ANY base bump score the boot against the station's
#               fixture text, not against "something is painted".
#   gpujit      the same for REX3's drawing.
#   idle-pause  the CPU thread parks in IRIX's idle loop. The fork carries the
#               fix that makes it recognise the IP22 loop at all.
#
# This is part of the provenance triple: iris's own snapshot records the cargo
# feature list and REFUSES a restore that does not match it, so changing this
# line invalidates every golden (`CKPT` prints the list it is holding you to).
#
# HYGIENE: touches only its own work dir and the output path. No chroot, no
# mounts, no station directory, no kills. Idempotent; --force re-clones.
#
# Usage:
#   build-iris-native.sh [output-binary] [work-dir]
#   IRIS_COMMIT=<sha> ...   # build another commit than the pinned one
#                           # (records what it built either way)
#   FORCE=1 ...             # re-clone instead of fetching into an existing tree
#   JOBS=8 ...              # cap parallelism
# Concurrent agents: pass your own work-dir; the default is stable on purpose so
# a rebuild is incremental.
# =============================================================================
set -euo pipefail

# THE HOUSE PIN SHAPE, and not a matter of taste: `<PREFIX>FORK_URL` +
# `<PREFIX>FORK_BRANCH` is what scripts/release_notes_pins.py scans for, and its
# drift gate fails a fork that registry/release-notes/sources.json declares but
# no build file pins. The one branch serves all five Iris stations (indyr4400, indigo2,
# o2, octane, fuel); IRIS_FORK_PIN is the commit to build.
IRIS_FORK_URL="${IRIS_FORK_URL:-https://github.com/Wnt/iris}"
IRIS_FORK_BRANCH="${IRIS_FORK_BRANCH:-kernel-hive}"
IRIS_FORK_PIN="${IRIS_FORK_PIN:-cf3d285aeb901d064636d6ad0c98c4cef0263208}"
IRIS_REPO="$IRIS_FORK_URL"
# Bump deliberately, never by drift: the binary is one third of every checkpoint.
IRIS_COMMIT="${IRIS_COMMIT:-$IRIS_FORK_PIN}"
IRIS_FEATURES="${IRIS_FEATURES:-lightning,jitv2,gpujit,idle-pause}"

OUT="${1:-/data/vms/streamhost/assets/indyr4400/iris}"
WORK="${2:-/data/vms/sandbox/iris-native-build}"
FORCE="${FORCE:-0}"

say() { printf '\n== [iris-native %s] %s\n' "$(date +%H:%M:%S)" "$*"; }
die() {
  echo "build-iris-native: $*" >&2
  exit 1
}

command -v cargo >/dev/null || die "no cargo on this host — install rustup"
command -v git >/dev/null || die "no git on this host"

case "$OUT" in
  /data/vms/streamhost/stations/*)
    die "refusing to write into a live station dir: $OUT (assets live under /data/vms/streamhost/assets/)"
    ;;
esac

# ---- source ----------------------------------------------------------------
if [ "$FORCE" = 1 ]; then rm -rf "$WORK"; fi
if [ -d "$WORK/.git" ]; then
  say "fetching $IRIS_REPO into existing tree $WORK"
  git -C "$WORK" remote set-url origin "$IRIS_REPO"
  git -C "$WORK" fetch --quiet --tags origin
else
  say "cloning $IRIS_REPO -> $WORK"
  rm -rf "$WORK"
  git clone --quiet "$IRIS_REPO" "$WORK"
fi
git -C "$WORK" checkout --quiet --detach "origin/$IRIS_COMMIT" 2>/dev/null ||
  git -C "$WORK" checkout --quiet --detach "$IRIS_COMMIT" ||
  die "cannot check out $IRIS_COMMIT"
SHA="$(git -C "$WORK" rev-parse HEAD)"
say "building iris ${SHA:0:7} features=$IRIS_FEATURES"

# ---- build -----------------------------------------------------------------
(
  cd "$WORK"
  # Keep this build's artifacts local so two concurrent emulator builds cannot
  # fight over one target tree. NOTE: `unset CARGO_TARGET_DIR` is NOT enough on
  # this box -- /root/.cargo/config.toml sets `[build] target-dir` to the shared
  # streamhost tree, and a config value applies precisely when the env var is
  # absent. It has to be SET, because the env wins over the config file.
  # (scripts/build-guests/tiles/indyr4400.sh's build_iris_native unsets it and
  # then installs from ./target/release/iris, which on this box is a path that
  # does not exist.)
  export CARGO_TARGET_DIR="$WORK/target"
  # rustup reads the fork's pinned rust-toolchain.toml from this directory and
  # installs the dated nightly if it is missing. Record what it resolved to.
  say "toolchain: $(rustc --version) (pin: $(grep -oP 'channel\s*=\s*"\K[^"]+' rust-toolchain.toml))"
  if [ -n "${JOBS:-}" ]; then
    cargo build --release --features "$IRIS_FEATURES" -j "$JOBS"
  else
    cargo build --release --features "$IRIS_FEATURES"
  fi
)

BIN="$WORK/target/release/iris"
[ -x "$BIN" ] || die "cargo reported success but $BIN is missing"

# The frame plane is the reason this builder exists; a binary without it would
# start, log nothing unusual, and stream a black screen forever. Assert the
# symbol is in there before installing it.
# Substring, not a whole-line match: rustc packs string literals end to end with
# no NUL between them, so IRIS_SHM_PATH shares a `strings` line with its
# neighbours and `grep -x` finds nothing in a binary that has it.
# NOT `strings … | grep -q`: under `set -o pipefail` (line 103) grep -q exits on
# the first match, SIGPIPEs strings, and the PIPELINE then reports strings'
# failure — so the guard fires on a binary that HAS the knob. It is a race, so
# it passes on a small binary and fails on a big one under load: this build died
# on it 2026-09-10 having compiled cleanly for 8m22s. `grep -c` reads to EOF, so
# nothing gets a SIGPIPE and the count is the answer.
[ "$(strings -a "$BIN" | grep -c 'IRIS_SHM_PATH')" -gt 0 ] ||
  die "$BIN has no IRIS_SHM_PATH knob — that is upstream, not the fork"

install -d -m 0755 "$(dirname "$OUT")"
# Write beside the target and rename: a station may be running off $OUT, and
# overwriting a live binary in place makes /proc/<pid>/exe read "(deleted)",
# which is exactly what breaks the launcher's kill sweep.
install -m 0755 "$BIN" "$OUT.new"
mv -f "$OUT.new" "$OUT"

say "installed $OUT"
printf '  commit    %s\n' "$SHA"
printf '  features  %s\n' "$IRIS_FEATURES"
printf '  toolchain %s\n' "$(cd "$WORK" && rustc --version)"
printf '  md5       %s\n' "$(md5sum "$OUT" | cut -d' ' -f1)"
printf '  size      %s bytes\n' "$(stat -c %s "$OUT")"
