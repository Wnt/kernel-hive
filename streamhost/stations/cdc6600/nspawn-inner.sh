#!/bin/bash
# =============================================================================
# stations/cdc6600/nspawn-inner.sh — PID 2 INSIDE the CDC 6600's container.
#
# DtCyber with the Chippewa Operating System, deadstarted from tape on empty disks.
# Its one window is the two round tubes of the 6612 console, side by side.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
Xvfb "$DISP" -screen 0 "${CDC_GEOM:-1920x960}x24" -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "cdc-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

cd /work
export DISPLAY="$DISP" KH_TUBE="${CDC_TUBE:-960}"
# DtCyber's operator reads commands from stdin and ends the machine at its end of file.
sleep infinity | /opt/cdc6600/bin/dtcyber >/work/dtcyber.log 2>&1 &
# bash takes a signal only between commands or in wait: without this a reset waits 10 s for the KILL.
trap 'exit 0' TERM INT
wait $!
