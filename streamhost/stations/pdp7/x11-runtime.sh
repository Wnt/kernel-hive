#!/bin/bash
# =============================================================================
# stations/pdp7/x11-runtime.sh — the museum's PDP-7, CONTAINED.
# Started by ensure-station-x11.sh inside the streamhost@pdp7 BindsTo scope.
#
# SIMH runs Unix of 1969 from a fresh copy of the disk at every start, so a reset
# is a relaunch and nothing of a visitor stays. The window (pdp7-glass) starts SIMH,
# prints the teletype's paper, draws the GRAPHIC-2 scope and logs in as ken.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md): own PID,
# mount, IPC, UTS, network and user namespaces, throwaway root over a minimal
# Debian tree, /work the only writable bind, the assets read-only.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   the window's HOST-visible pid. The daemon SIGSTOPs it when nobody
#              watches; SIMH misses its heartbeat and stops itself within 2 s.
#   xvfb.pid   the container's Xvfb
#   nspawn.pid the systemd-nspawn supervisor
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${PDP7_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${PDP7_ASSETS:-/data/vms/streamhost/assets/pdp7}"
# The Debian tree is the CDC 6600's, read-only. Its files belong to that station's
# block of uids, so to this container they are nobody's: it reads what all may read.
ROOTFS="${PDP7_ROOTFS:?PDP7_ROOTFS not set}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
UIDBASE="${PDP7_UIDBASE:?PDP7_UIDBASE not set}"
SOCKDIR="${PDP7_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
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
[ -x "$ASSETS/bin/pdp7" ] && [ -x "$ASSETS/bin/pdp7-glass" ] || die "no emulator at $ASSETS/bin"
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
  --bind-ro="$ASSETS:/opt/pdp7" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=PDP7_CPS="${PDP7_CPS:-30}" \
  --setenv=PDP7_KIPS="${PDP7_KIPS:-1200}" \
  --setenv=PDP7_ZOOM="${PDP7_ZOOM:-7}" \
  --setenv=HOME=/work --setenv=TERM=xterm \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$BASE/pdp7.log" 2>&1 </dev/null &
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
GLASS_PID=""
for _ in $(seq 1 "${PDP7_LAUNCH_TIMEOUT_S:-60}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    tail -n 40 "$BASE/pdp7.log" >&2
    die "container died at launch"
  }
  GLASS_PID="$(inside pdp7-glass)"
  WIN="$(DISPLAY="$DISP" xdotool search --onlyvisible --name '^PDP-7$' 2>/dev/null | head -n 1 || true)"
  [ -n "$GLASS_PID" ] && [ -n "$WIN" ] && break
  sleep 0.5
done
[ -n "$GLASS_PID" ] && [ -n "$WIN" ] || die "no window — see $BASE/pdp7.log"

# No window manager: without the focus pinned here, keys typed over XTEST go to the root window.
for _ in $(seq 1 40); do
  DISPLAY="$DISP" xdotool windowfocus "$WIN" 2>/dev/null || true
  [ "$(DISPLAY="$DISP" xdotool getwindowfocus 2>/dev/null || true)" = "$WIN" ] && break
  sleep 0.25
done

echo "$GLASS_PID" >"$PIDFILE"
for _ in $(seq 1 20); do
  XV_PID="$(inside Xvfb)"
  [ -n "$XV_PID" ] && break
  sleep 0.25
done
[ -n "$XV_PID" ] || die "no Xvfb in the container"
echo "$XV_PID" >"$XPIDFILE"
echo "$TILE: glass=$GLASS_PID xvfb=$XV_PID nspawn=$(cat "$NPIDFILE") display=$DISP uidbase=$UIDBASE"
