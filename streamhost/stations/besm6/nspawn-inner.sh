#!/bin/bash
# =============================================================================
# stations/besm6/nspawn-inner.sh — PID 2 INSIDE the BESM-6's container.
#
# glass draws the terminal's screen and runs SIMH's besm6 with the DISPAK system.
# The disks are read-only but for the system's and that of KRAB, which keeps the
# visitor's programs: both are copied fresh.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
A=/opt/besm6
Xvfb "$DISP" -screen 0 "${BESM6_GEOM:-1280x960}x24" -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "besm6-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

cd /work
ln -sfn "$A/disks" disks
install -m 0644 "$A/disks/sbor2053.bin" sbor2053.bin
install -m 0644 "$A/disks/krab2063.bin" krab2063.bin
install -m 0644 "$A/boot_dispak.b6" boot_dispak.b6
export DISPLAY="$DISP" SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
"$A/bin/glass" "$A/bin/besm6" "$A/besm6.ini" >/work/glass.log 2>&1 &
# bash takes a signal only between commands or in wait: without this a reset waits 10 s for the KILL.
trap 'exit 0' TERM INT
GLASS=$!
# The daemon stops glass when nobody watches. The emulator, its child, stops and goes on with it.
(
  stopped=0
  while read -r _ _ state _ <"/proc/$GLASS/stat"; do
    kid=""
    read -r kid _ <"/proc/$GLASS/task/$GLASS/children" || true
    if [ "$state" = T ]; then
      [ -z "$kid" ] || kill -STOP "$kid" || true
      stopped=1
    elif [ "$stopped" = 1 ]; then
      [ -z "$kid" ] || kill -CONT "$kid" || true
      stopped=0
    fi
    sleep 1
  done 2>/dev/null
) &
wait "$GLASS"
