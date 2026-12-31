#!/bin/bash
# =============================================================================
# stations/vaxstation/x11-runtime.sh — VMS on a VAXstation II/GPX, CONTAINED.
# Started by ensure-station-x11.sh inside the streamhost@vaxstation BindsTo scope.
#
# SIMH's microvax2 takes up a saved desktop (RESTORE) on a fresh copy of the disk at
# every start, so a reset is a relaunch and nothing of a visitor stays.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md): own PID,
# mount, IPC, UTS, network and user namespaces, throwaway root over a minimal
# Debian tree, /work the only writable bind, the assets read-only.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   the simulator's HOST-visible pid; the daemon SIGSTOPs it when nobody
#              watches
#   xvfb.pid   the container's Xvfb
#   nspawn.pid the systemd-nspawn supervisor
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${VAXSTATION_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${VAXSTATION_ASSETS:-/data/vms/streamhost/assets/vaxstation}"
# The Debian tree is the PERQ's, read-only: to this container its files are nobody's,
# and it reads what all may read.
ROOTFS="${VAXSTATION_ROOTFS:?VAXSTATION_ROOTFS not set}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
UIDBASE="${VAXSTATION_UIDBASE:?VAXSTATION_UIDBASE not set}"
SOCKDIR="${VAXSTATION_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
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
for f in bin/microvax2 station.ini desk.sav desk.dsk nvram.bin; do
  [ -s "$ASSETS/$f" ] || die "missing $ASSETS/$f — run scripts/build-guests/tiles/vaxstation.sh"
done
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
install -d -o "$UIDBASE" -g "$UIDBASE" "$BASE/work/disk"
# The names under disk/ are in desk.sav: RESTORE attaches them again.
cp --reflink=auto "$ASSETS/desk.dsk" "$BASE/work/disk/vms.dsk"
cp "$ASSETS/nvram.bin" "$BASE/work/disk/nvram.bin"
chown "$UIDBASE:$UIDBASE" "$BASE"/work/disk/*
chmod 0600 "$BASE"/work/disk/*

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
  --bind-ro="$ASSETS:/opt/vaxstation" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=HOME=/work --setenv=TERM=xterm \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$BASE/simh.log" 2>&1 </dev/null &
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
SIM_PID=""
for _ in $(seq 1 "${VAXSTATION_LAUNCH_TIMEOUT_S:-60}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    tail -n 40 "$BASE/simh.log" >&2
    die "container died at launch"
  }
  SIM_PID="$(inside microvax2)"
  WIN="$(DISPLAY="$DISP" xdotool search --onlyvisible --name 'VAXstation|QDSS|SIMH|MicroVAX' 2>/dev/null | head -n 1 || true)"
  [ -n "$SIM_PID" ] && [ -n "$WIN" ] && break
  sleep 0.5
done
[ -n "$SIM_PID" ] && [ -n "$WIN" ] || die "no window — see $BASE/simh.log"

# No window manager: without the focus pinned here, keys typed over XTEST go to the root window.
for _ in $(seq 1 40); do
  DISPLAY="$DISP" xdotool windowfocus "$WIN" 2>/dev/null || true
  [ "$(DISPLAY="$DISP" xdotool getwindowfocus 2>/dev/null || true)" = "$WIN" ] && break
  sleep 0.25
done

echo "$SIM_PID" >"$PIDFILE"
for _ in $(seq 1 20); do
  XV_PID="$(inside Xvfb)"
  [ -n "$XV_PID" ] && break
  sleep 0.25
done
[ -n "$XV_PID" ] || die "no Xvfb in the container"
echo "$XV_PID" >"$XPIDFILE"
echo "$TILE: simh=$SIM_PID xvfb=$XV_PID nspawn=$(cat "$NPIDFILE") display=$DISP uidbase=$UIDBASE"
