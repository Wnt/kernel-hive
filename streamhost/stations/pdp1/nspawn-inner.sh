#!/bin/bash
# =============================================================================
# stations/pdp1/nspawn-inner.sh — PID 2 INSIDE the PDP-1's container.
#
# Xvfb and pdp1view, whose window has at the left 1088x1088 pixels for the glass
# of the Type 30 that one sees in its hood: 251 mm, of which the raster of
# 1024x1024 points takes 235. The other 832 are the paper of the typewriter.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
Xvfb "$DISP" -screen 0 1920x1088x24 -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "pdp1-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

cd /work
export DISPLAY="$DISP" PDP1_ASSETS=/opt/pdp1
# The registers for the lamps of the 3D hall's model: SH_REGISTER_LAMPS in station.env names them.
export PDP1_LAMPS=/work/lamps.bin
/opt/pdp1/bin/pdp1view >/work/pdp1view.log 2>&1 &
# bash takes a signal only between commands or in wait: without this a reset waits 10 s for the KILL.
trap 'exit 0' TERM INT
wait $!
