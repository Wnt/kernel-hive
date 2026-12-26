#!/bin/bash
# =============================================================================
# stations/craystation/x11-runtime.sh — one terminal of the museum's Cray X-MP,
# CONTAINED. The same file serves both consoles, craystation (the operator
# station of COS) and crayconsole (the I/O Subsystem's kernel console).
# Started by ensure-station-x11.sh inside the streamhost@<station> BindsTo scope.
#
# The machine itself is not here: kh-cray.service runs it (docs/lab/CRAY-MACHINE.md)
# and both stations show consoles of that one machine. This launcher asks the
# service for a fresh one (it says no while somebody works at the other console)
# and starts the glass: Xvfb, one xterm and a bridge to the machine's unix socket.
#
# CONTAINMENT (docs/lab/record-wave/HOST-APP-CONTAINER-CONTRACT.md): own PID,
# mount, IPC, UTS, network and user namespaces, throwaway root over a minimal
# Debian tree, /work the only writable bind, the machine's one terminal socket
# the only door out.
#
# Pidfile contract (ensure-station-x11.sh / stop-station-x11.sh, idle.rs):
#   mame.pid   the bridge's HOST-visible pid. The daemon SIGSTOPs it when nobody
#              watches; its heartbeat stops and, with the other's, the machine.
#   xvfb.pid   the container's Xvfb
#   nspawn.pid the systemd-nspawn supervisor
# =============================================================================
set -euo pipefail

TILE="${SH_STATION:?SH_STATION not set — run under streamhost@<tile>}"
CONSOLE="${CRAY_CONSOLE:?CRAY_CONSOLE not set — kernel or station}"
BASE="${CRAY_BASE:-/data/vms/streamhost/stations/$TILE}"
ROOTFS="${CRAY_ROOTFS:-/data/vms/streamhost/assets/crayxmp/rootfs}"
RUN="${CRAY_RUN:-/run/kh-cray}"
DISP="${SH_X11_DISPLAY:?SH_X11_DISPLAY not set}"
UIDBASE="${CRAY_UIDBASE:-2686976}"
SOCKDIR="${CRAY_X11_SOCKDIR:-/run/streamhost/x11/$TILE}"
HERE="$(dirname "$(readlink -f "$0")")"
PIDFILE="$BASE/mame.pid" # the x11-runtime pidfile name, not a MAME claim
XPIDFILE="$BASE/xvfb.pid"
NPIDFILE="$BASE/nspawn.pid"
XSOCK="/tmp/.X11-unix/X${DISP#:}"

die() {
  echo "$TILE: $*" >&2
  exit 1
}
[ -x "$ROOTFS/usr/bin/xterm" ] || die "no container rootfs at $ROOTFS"
for f in nspawn-inner.sh cray-term.pl; do [ -f "$HERE/$f" ] || die "missing $HERE/$f"; done

# --- the machine: running, and fresh when nobody works at the other console.
[ "$RUN" != /run/kh-cray ] || systemctl start kh-cray.service || die "kh-cray.service does not start"
ask() {
  python3 -I - "$RUN/ctl.sock" "$1" <<'PY'
import socket, sys
s = socket.socket(socket.AF_UNIX)
s.settimeout(10)
s.connect(sys.argv[1])
s.sendall(sys.argv[2].encode() + b"\n")
print(s.makefile().readline().strip())
PY
}
for _ in $(seq 1 40); do
  [ -S "$RUN/ctl.sock" ] && break
  sleep 0.25
done
echo "$TILE: the machine: $(ask "reset $CONSOLE")"

# --- the previous glass. scripts/lib/nspawn-unix-export.sh.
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
install -m 0755 -o "$UIDBASE" -g "$UIDBASE" "$HERE/nspawn-inner.sh" "$HERE/cray-term.pl" "$BASE/work/"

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
  --bind="$RUN/$CONSOLE:/run/cray" \
  --setenv=SH_X11_DISPLAY="$DISP" \
  --setenv=CRAY_GEOM="${CRAY_GEOM:-1024x768}" \
  --setenv=CRAY_FONTSIZE="${CRAY_FONTSIZE:-14}" \
  --setenv=CRAY_XOFF="${CRAY_XOFF:-+32+34}" \
  --setenv=HOME=/work --setenv=TERM=xterm \
  --kill-signal=SIGTERM --console=pipe \
  /work/nspawn-inner.sh \
  >"$BASE/cray.log" 2>&1 </dev/null &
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
TERM_PID=""
for _ in $(seq 1 "${CRAY_LAUNCH_TIMEOUT_S:-60}"); do
  kill -0 "$(cat "$NPIDFILE")" 2>/dev/null || {
    tail -n 40 "$BASE/cray.log" >&2
    die "container died at launch"
  }
  TERM_PID="$(inside cray-term.pl)"
  WIN="$(DISPLAY="$DISP" xdotool search --onlyvisible --name 'Cray terminal' 2>/dev/null | head -n 1 || true)"
  [ -n "$TERM_PID" ] && [ -n "$WIN" ] && break
  sleep 0.5
done
[ -n "$TERM_PID" ] && [ -n "$WIN" ] || die "no terminal window — see $BASE/cray.log"

# No window manager: without the focus pinned here, keys typed over XTEST go to the root window.
for _ in $(seq 1 40); do
  DISPLAY="$DISP" xdotool windowfocus "$WIN" 2>/dev/null || true
  [ "$(DISPLAY="$DISP" xdotool getwindowfocus 2>/dev/null || true)" = "$WIN" ] && break
  sleep 0.25
done

echo "$TERM_PID" >"$PIDFILE"
for _ in $(seq 1 20); do
  XV_PID="$(inside Xvfb)"
  [ -n "$XV_PID" ] && break
  sleep 0.25
done
[ -n "$XV_PID" ] || die "no Xvfb in the container"
echo "$XV_PID" >"$XPIDFILE"
echo "$TILE: $CONSOLE console, bridge=$TERM_PID xvfb=$XV_PID nspawn=$(cat "$NPIDFILE") display=$DISP uidbase=$UIDBASE"
