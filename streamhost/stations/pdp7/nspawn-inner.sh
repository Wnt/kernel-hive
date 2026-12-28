#!/bin/bash
# =============================================================================
# stations/pdp7/nspawn-inner.sh — PID 2 INSIDE the PDP-7's container.
#
# The window starts SIMH itself, copies the disk to /work and logs in.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
Xvfb "$DISP" -screen 0 1920x1080x24 -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "pdp7-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

cd /work
export DISPLAY="$DISP"
# SIMH writes the registers here for the lamps of the 3D model: work/lamps.bin of the station.
export PDP7_LAMPS=/work/lamps.bin
/opt/pdp7/bin/pdp7-glass /opt/pdp7/bin/pdp7 /opt/pdp7/unixv0.simh /opt/pdp7/image.fs /work >/work/glass.log 2>&1 &
# bash takes a signal only between commands or in wait: without this a reset waits 10 s for the KILL.
trap 'exit 0' TERM INT
wait $!
