#!/bin/bash
# =============================================================================
# stations/vaxstation/nspawn-inner.sh — PID 2 INSIDE the VAXstation's container.
#
# The simulator takes up a saved machine: desk.sav is its memory, processor and
# display card, vms.dsk the disk as it was at that moment. The two belong together.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
Xvfb "$DISP" -screen 0 1024x864x24 -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "vaxstation-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

cd /work
# SIMH_MCP=0: this fork's control server stays off.
export DISPLAY="$DISP" SDL_VIDEODRIVER=x11 SDL_RENDER_DRIVER=software SDL_AUDIODRIVER=dummy SIMH_MCP=0
/opt/vaxstation/bin/microvax2 /opt/vaxstation/station.ini </dev/null >/work/simh.log 2>&1 &
# bash takes a signal only between commands or in wait: without this a reset waits 10 s for the KILL.
trap 'exit 0' TERM INT
wait $!
