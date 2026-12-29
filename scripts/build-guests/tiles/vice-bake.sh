#!/usr/bin/env bash
# =============================================================================
# vice-bake.sh — capture sta/golden.vsf for a host-native VICE station whose
# scene is the machine's own power-on screen, and prove that it restores.
#
#   scripts/dev/labrun -c 'KH_SESSION=<you> bash <repo>/scripts/build-guests/tiles/vice-bake.sh <station> [--force]'
#
# A checkpoint, the binary that reads it and the machine args it was captured
# under are ONE combination (AGENTS.md rule 6). The bake runs the station's
# binary with the fixture's VICE_NATIVE_ARGS and fresh copies of its disks in a
# namespaced rig (/data/vms/sandbox/<KH_SESSION>/bake, killed through
# clone-guard), waits on the framebuffer (fb-wait.py, never a sleep), takes
# `SAVEST` over vicectl, then restores it in a FRESH process exactly the way
# the launcher does (-moncommands undump + -initbreak ready) and compares the
# two frames. Only a restore that reproduces the captured frame is installed,
# under a temp name and then renamed. An existing golden is only replaced with
# --force, and the replaced one is kept as golden.vsf.prev. checkpoint-guard
# refuses relaunch stations, so this is the guard for them.
#
# KH_CPU_WEIGHT=10 runs the rig in its own scope with that weight, so that a
# bake never takes the processors from visitors. KH_BAKE_ONLY=1 leaves the
# proven checkpoint in the rig: when the station's args change with it, install
# both in one step before a restart, or a reset in between breaks.
# =============================================================================
set -euo pipefail
# labrun runs under umask 077; the station trees are 755 like every other.
umask 022

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
ID="${1:?usage: vice-bake.sh <station> [--force]}"
ST=/data/vms/streamhost/stations/$ID
FIXTURE="$REPO/streamhost/stations/$ID/station.env.fixture"
BAKE="/data/vms/sandbox/${KH_SESSION:?KH_SESSION not set — run under labrun from a wt.sh sandbox}/bake"
FBWAIT="$REPO/scripts/dev/fb-wait.py"

die() {
  echo "vice-bake[$ID]: $*" >&2
  exit 1
}

[ -f "$FIXTURE" ] || die "no $FIXTURE"
if [ -f "$ST/sta/golden.vsf" ] && [ "${2:-}" != --force ]; then
  echo "  $ST/sta/golden.vsf exists and is kept; --force rebakes it (the old one becomes golden.vsf.prev)"
  exit 0
fi

knob() { sed -n "s/^$1=//p" "$FIXTURE" | tail -1; }
BIN="$(knob VICE_NATIVE_BIN)"
DATA="$(knob VICE_NATIVE_DATA)"
CHIP="$(knob VICE_NATIVE_SHM_CHIP)"
DISKS="$(knob VICE_NATIVE_DISK_TEMPLATE)"
LINE="$(knob VICE_NATIVE_ARGS)"
[ -x "$BIN" ] || die "nothing staged at $BIN"
[ -n "$LINE" ] || die "no VICE_NATIVE_ARGS in $FIXTURE"

rig_up() { # rig_up <dir> [restore.vsf]
  local d="$1" rest=() scope=() still=6 tpl args
  clone-guard assert-path "$d" >/dev/null
  mkdir -p "$d/home/.local/state/vice"
  cp -f "$BIN" "$d/emulator" # a private copy: never under a station's asset dir
  # The station's paths name the rig here, and so do its disks: fresh copies.
  eval "args=(${LINE//"$ST"/"$d"})"
  for tpl in $DISKS; do
    mkdir -p "$(dirname "$d/${tpl#*:}")"
    cp -f "${tpl%%:*}" "$d/${tpl#*:}"
  done
  if [ -n "${2:-}" ]; then
    printf 'undump "%s"\nx\n' "$2" >"$d/restore.mon"
    rest=(-moncommands "$d/restore.mon" -initbreak ready)
    still=3 # VICE_SHM_HOLD_RESTORE makes the restored scene the first frame
  fi
  [ -n "${KH_CPU_WEIGHT:-}" ] && scope=(systemd-run --scope --quiet --collect -p "CPUWeight=$KH_CPU_WEIGHT")
  # env -C, not a (cd …) subshell: $! must be the emulator itself (they all
  # exec), or the guarded kill takes a wrapper and orphans VICE.
  env -C "$d" HOME="$d/home" VICE_SHM_PATH="$d/fb.shm" VICE_CTL_SOCK="$d/ctl.sock" \
    ${CHIP:+VICE_SHM_CHIP="$CHIP"} ${2:+VICE_SHM_HOLD_RESTORE=1} \
    ${scope[@]+"${scope[@]}"} setsid "$d/emulator" -directory "$DATA" -sounddev dummy \
    ${rest[@]+"${rest[@]}"} "${args[@]}" >"$d/vice.log" 2>&1 </dev/null &
  echo $! >"$d/vice.pid"
  python3 "$FBWAIT" --shm "$d/fb.shm" --settle "$still" --tolerance 1200 --timeout 60 --out "$d/frame.png" >&2
}

savest() { # savest <sock> <file>
  python3 - "$1" "$2" <<'PY'
import re, socket, sys
s = socket.socket(socket.AF_UNIX)
s.settimeout(30)
s.connect(sys.argv[1])
buf = b""
while b"\n" not in buf:
    buf += s.recv(256)
s.sendall(b"9 SAVEST " + sys.argv[2].encode() + b"\n")
buf = b""
while not re.search(rb"^9 (OK|ERR).*$", buf, re.M):
    buf += s.recv(4096)
print(buf.decode().strip())
sys.exit(0 if b"9 OK" in buf else 1)
PY
}

down() { clone-guard kill-pidfile "$BAKE/$1/vice.pid" >/dev/null 2>&1 || true; }
trap 'down cold; down restored' EXIT
down cold
down restored
rm -rf "$BAKE"
mkdir -p "$BAKE/cold" "$BAKE/restored"

echo "== bake: cold boot $LINE"
rig_up "$BAKE/cold"
# No --change: a VIC-20 is ready before the first look at its screen. A CBM 720
# tests its 256 KB for longer than the settle, with nothing but the cursor on
# the screen: look again. 700 px is the cursor allowance of the proof below.
drawn() {
  python3 -c 'import sys
from PIL import Image
im = Image.open(sys.argv[1])
sys.exit(im.width * im.height - max(im.getcolors(1 << 24))[0] <= 700)' "$1"
}
for _ in 1 2 3 4 5; do
  drawn "$BAKE/cold/frame.png" && break
  python3 "$FBWAIT" --shm "$BAKE/cold/fb.shm" --settle 6 --tolerance 1200 --timeout 60 --out "$BAKE/cold/frame.png" >&2
done
drawn "$BAKE/cold/frame.png" || die "the screen is still empty"
savest "$BAKE/cold/ctl.sock" "$BAKE/golden.vsf"
python3 "$REPO/scripts/shmshot.py" "$BAKE/cold/fb.shm" "$BAKE/captured.ppm"
down cold

echo "== prove: restore in a FRESH process, the launcher's way"
rig_up "$BAKE/restored" "$BAKE/golden.vsf"
python3 "$REPO/scripts/shmshot.py" "$BAKE/restored/fb.shm" "$BAKE/restored.ppm"
down restored
# Same geometry, and no more than the blinking cursor's cell differs (on the
# 8032 16x32 plus the edge of the double-size drawing, measured 577 px):
# anything larger is a restore that did not reproduce the scene.
python3 - "$BAKE/captured.ppm" "$BAKE/restored.ppm" <<'PY'
import sys
from PIL import Image, ImageChops
a, b = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
if a.size != b.size:
    sys.exit(f"restore changed the geometry: {a.size} -> {b.size}")
diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 24 else 0)
n = sum(1 for v in diff.getdata() if v)
print(f"  restore proof: {a.size[0]}x{a.size[1]}, {n} px differ")
if n > 700:
    sys.exit("restored frame does not match the captured screen")
PY

if [ -n "${KH_BAKE_ONLY:-}" ]; then
  echo "== not installed: $BAKE/golden.vsf"
  exit 0
fi
echo "== install $ST/sta/golden.vsf"
mkdir -p "$ST/sta"
install -m 644 "$BAKE/golden.vsf" "$ST/sta/golden.vsf.new"
[ -f "$ST/sta/golden.vsf" ] && mv -f "$ST/sta/golden.vsf" "$ST/sta/golden.vsf.prev"
mv -f "$ST/sta/golden.vsf.new" "$ST/sta/golden.vsf"
sha256sum "$ST/sta/golden.vsf" "$BIN"
echo "  evidence: $BAKE/cold/frame.png $BAKE/restored/frame.png"
