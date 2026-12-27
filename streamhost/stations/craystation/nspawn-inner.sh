#!/bin/bash
# =============================================================================
# stations/craystation/nspawn-inner.sh — PID 2 INSIDE a Cray terminal's container
# (the same file serves crayconsole).
#
# An Ampex Dialogue 80: a white tube of 24 lines by 80 and a status line. There
# is no emulator in here, only the glass; the machine is kh-cray.service.
# No window manager runs, so xterm maps itself at exactly this size and offset.
# =============================================================================
set -euo pipefail

DISP="${SH_X11_DISPLAY:?}"
Xvfb "$DISP" -screen 0 "${CRAY_GEOM:-1024x768}x24" -nolisten tcp -noreset -ac >/work/xvfb.log 2>&1 &
XV=$!
for _ in $(seq 1 100); do
  [ -S "/tmp/.X11-unix/X${DISP#:}" ] && break
  kill -0 "$XV" 2>/dev/null || {
    echo "cray-inner: Xvfb died" >&2
    exit 1
  }
  sleep 0.1
done

# The cells are stretched downwards, as those of a 12-inch tube with 25 lines were.
while kill -0 "$XV" 2>/dev/null; do
  xterm -display "$DISP" -geometry "80x25${CRAY_XOFF:-+32+34}" \
    -fa 'DejaVu Sans Mono' -fs "${CRAY_FONTSIZE:-14}" -xrm 'xterm*scaleHeight: 1.17' \
    -bg black -fg '#e8eef2' -cr '#e8eef2' -b 0 -bw 0 +sb \
    -xrm 'xterm*backarrowKey: true' -xrm 'xterm*omitTranslation: fullscreen, popup-menu' \
    -title 'Cray terminal' -e /work/cray-term.pl || true
  sleep 0.5
done
