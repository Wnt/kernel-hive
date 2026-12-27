#!/bin/bash
# =============================================================================
# stations/besm6/x11-runtime.sh — the museum's BESM-6, CONTAINED.
# Started by ensure-station-x11.sh inside the streamhost@besm6 BindsTo scope.
#
# glass starts SIMH's besm6 with DISPAK; the system disk is copied fresh at every
# start, so a reset is a relaunch and nothing of a visitor stays.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md): own PID,
# mount, IPC, UTS, network and user namespaces, throwaway root over a minimal
# Debian tree, /work the only writable bind, the assets read-only.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   glass's HOST-visible pid. The daemon SIGSTOPs it when nobody
#              watches, and nspawn-inner.sh then stops the emulator too. Not the
#              emulator's pid: glass starts a new one if DISPAK does not come up.
#   xvfb.pid   the container's Xvfb
#   nspawn.pid the systemd-nspawn supervisor
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
BASE="${BESM6_BASE:-/data/vms/streamhost/stations/$TILE}"
ASSETS="${BESM6_ASSETS:-/data/vms/streamhost/assets/besm6}"
# The Debian tree is the PERQ's, read-only. Its files belong to that station's
# block of uids, so to this container they are nobody's: it reads what all may read.
ROOTFS="${BESM6_ROOTFS:?BESM6_ROOTFS not set}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
UIDBASE="${BESM6_UIDBASE:?BESM6_UIDBASE not set}"
SOCKDIR="${BESM6_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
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
[ -x "$ASSETS/bin/besm6" ] || die "no emulator at $ASSETS/bin"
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
  --bind-ro="$ASSETS:/opt/besm6" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=BESM6_GEOM="${BESM6_GEOM:-1280x960}" \
  --setenv=TZ="${BESM6_TZ:-Europe/Helsinki}" \
  --setenv=HOME=/work --setenv=TERM=xterm \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$BASE/besm6.log" 2>&1 </dev/null &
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
for _ in $(seq 1 "${BESM6_LAUNCH_TIMEOUT_S:-60}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    tail -n 40 "$BASE/besm6.log" >&2
    die "container died at launch"
  }
  GLASS_PID="$(inside glass)"
  WIN="$(DISPLAY="$DISP" xdotool search --onlyvisible --name 'BESM-6' 2>/dev/null | head -n 1 || true)"
  [ -n "$GLASS_PID" ] && [ -n "$WIN" ] && break
  sleep 0.5
done
[ -n "$GLASS_PID" ] && [ -n "$WIN" ] || die "no window — see $BASE/besm6.log"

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
