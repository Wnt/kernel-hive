#!/bin/bash
# =============================================================================
# stations/pdp1/x11-runtime.sh — the museum's PDP-1, CONTAINED.
# Started by ensure-station-x11.sh inside the streamhost@pdp1 BindsTo scope.
#
# pdp1view is the whole machine: the processor of the PiDP-1 project and one
# window with the Type 30 tube, the typewriter and the console. It reads its
# paper tapes and writes nothing, so a reset is a relaunch and nothing of a
# visitor stays.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md): own PID,
# mount, IPC, UTS, network and user namespaces, throwaway root over a minimal
# Debian tree, /work the only writable bind, the assets read-only.
#
# The Debian tree is the CDC 6600's, read-only. Its files belong to that station's
# block of uids, so to this container they are nobody's: it reads what all may read.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   pdp1view's HOST-visible pid. The daemon SIGSTOPs it when nobody
#              watches; the machine's time stands still meanwhile.
#   xvfb.pid   the container's Xvfb
#   nspawn.pid the systemd-nspawn supervisor
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${PDP1_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${PDP1_ASSETS:-/data/vms/streamhost/assets/pdp1}"
ROOTFS="${PDP1_ROOTFS:?PDP1_ROOTFS not set}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
UIDBASE="${PDP1_UIDBASE:?PDP1_UIDBASE not set}"
SOCKDIR="${PDP1_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
HERE="$(dirname "$(readlink -f "$0")")"
PIDFILE="$BASE/mame.pid" # the x11-runtime pidfile name, not a MAME claim
XPIDFILE="$BASE/xvfb.pid"
NPIDFILE="$BASE/nspawn.pid"
XSOCK="/tmp/.X11-unix/X${DISP#:}"

die() {
  echo "$TILE: $*" >&2
  exit 1
}
[ -x "$ROOTFS/usr/bin/Xvfb" ] || die "no container rootfs at $ROOTFS"
[ -x "$ASSETS/bin/pdp1view" ] || die "no emulator at $ASSETS/bin"
[ -f "$HERE/nspawn-inner.sh" ] || die "missing $HERE/nspawn-inner.sh"

# --- the previous machine. scripts/lib/nspawn-unix-export.sh.
# shellcheck source=/dev/null
. /usr/local/lib/nspawn-unix-export.sh || die "/usr/local/lib/nspawn-unix-export.sh missing — box-deploy --apply installs it"
PREV="$(cat "$NPIDFILE" 2>/dev/null || true)"
PREV_INIT="$(nspawn_init_pids "$PREV")"
nspawn_stop_container "$PREV" || true
rm -f "$PIDFILE" "$XPIDFILE" "$NPIDFILE"

mkdir -p "$SOCKDIR" /tmp/.X11-unix
chown "$UIDBASE:$UIDBASE" "$SOCKDIR"
chmod 1777 "$SOCKDIR"
rm -f "$SOCKDIR/X${DISP#:}"
[ ! -e "$XSOCK" ] || [ -L "$XSOCK" ] || die "$XSOCK is not our symlink — display $DISP is someone else's"
ln -sfn "$SOCKDIR/X${DISP#:}" "$XSOCK"

rm -rf "$BASE/work"
install -d -o "$UIDBASE" -g "$UIDBASE" "$BASE/work"
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$HERE/nspawn-inner.sh" "$BASE/work/"

# shellcheck disable=SC2086 # PREV_INIT is a pid list
nspawn_sweep_init $PREV_INIT || exit 1
nspawn_export_clear "kh-$TILE" || exit 1

nohup systemd-nspawn \
  --quiet --register=no --keep-unit --as-pid2 \
  --machine="kh-$TILE" \
  --directory="$ROOTFS" --volatile=overlay \
  --private-users="$UIDBASE:65536" --private-users-ownership=off \
  --private-network \
  "${NSPAWN_HARDEN_ARGS[@]}" \
  --bind="$BASE/work:/work" \
  --bind="$SOCKDIR:/tmp/.X11-unix" \
  --bind-ro="$ASSETS:/opt/pdp1" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=PDP1_FPS="${PDP1_FPS:-30}" \
  --setenv=HOME=/work --setenv=TERM=xterm \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$BASE/pdp1.log" 2>&1 </dev/null &
echo $! >"$NPIDFILE"
nspawn_limit_userns "$(cat "$NPIDFILE")" || exit 1

# The pid of a process of this container, by the name it runs under.
inside() {
  local init ns p
  init="$(nspawn_init_pids "$(cat "$NPIDFILE")" | head -n 1)"
  [ -n "$init" ] || return 0
  ns="$(readlink "/proc/$init/ns/pid" || true)"
  for p in $(pgrep -x "$1" || true); do
    [ "$(readlink "/proc/$p/ns/pid" 2>/dev/null)" = "$ns" ] && echo "$p" && break
  done
  return 0
}
CPU_PID=""
for _ in $(seq 1 "${PDP1_LAUNCH_TIMEOUT_S:-60}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    tail -n 40 "$BASE/pdp1.log" >&2
    die "container died at launch"
  }
  CPU_PID="$(inside pdp1view)"
  WIN="$(DISPLAY="$DISP" xdotool search --onlyvisible --name 'DEC PDP-1' 2>/dev/null | head -n 1 || true)"
  [ -n "$CPU_PID" ] && [ -n "$WIN" ] && break
  sleep 0.5
done
[ -n "$CPU_PID" ] && [ -n "$WIN" ] || die "no console window — see $BASE/pdp1.log"

# No window manager: without the focus pinned here, keys typed over XTEST go to the root window.
for _ in $(seq 1 40); do
  DISPLAY="$DISP" xdotool windowfocus "$WIN" 2>/dev/null || true
  [ "$(DISPLAY="$DISP" xdotool getwindowfocus 2>/dev/null || true)" = "$WIN" ] && break
  sleep 0.25
done

echo "$CPU_PID" >"$PIDFILE"
for _ in $(seq 1 20); do
  XV_PID="$(inside Xvfb)"
  [ -n "$XV_PID" ] && break
  sleep 0.25
done
[ -n "$XV_PID" ] || die "no Xvfb in the container"
echo "$XV_PID" >"$XPIDFILE"
echo "$TILE: pdp1view=$CPU_PID xvfb=$XV_PID nspawn=$(cat "$NPIDFILE") display=$DISP uidbase=$UIDBASE"
