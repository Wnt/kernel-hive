#!/bin/bash
# apply.sh <payload-dir> (--station win95 | --qmp SOCK --exec-port PORT) [--no-print]
# Make win95 (or a clone of it) a print client of hpm477 with no GUI driving: push the
# payload (payload.sh) as a CD, copy files + port key (INSTALL.BAT), then the spooler
# work (W9XPRN script STEPS.TXT: monitors, driver, queue "HP M477", default), print one
# page from Notepad, eject. Runs on labhost (hops there from CT950). Each exec is one
# `labctl exec` (or gexec.py on a clone's hostfwd). See docs/guests/win9x.md.
set -euo pipefail
if [ ! -d /data/vms/streamhost/stations ] || [ ! -x /usr/sbin/qm ]; then
  q=""
  for a in "$(readlink -f "$0")" "$@"; do q+=" $(printf '%q' "$a")"; done
  exec ssh -n lab "bash$q"
fi
P=${1:?payload dir}
shift
ST="" QMP="" PORT="" PRINT=1
while [ $# -gt 0 ]; do
  case "$1" in
    --station)
      ST=$2
      shift 2
      ;;
    --qmp)
      QMP=$2
      shift 2
      ;;
    --exec-port)
      PORT=$2
      shift 2
      ;;
    --no-print)
      PRINT=0
      shift
      ;;
    *)
      echo "apply: unknown $1" >&2
      exit 2
      ;;
  esac
done
HERE="$(cd "$(dirname "$0")" && pwd)"
CD="$HERE/../../../dev/guest-cd.py"
if [ -n "$ST" ]; then
  ex() { labctl exec "$ST" "$1"; }
  cd_() { python3 "$CD" "$1" --station "$ST" "${@:2}"; }
  python3 -c "import sys; sys.path.insert(0, '$HERE/../../../lib'); import guest_wake, time; guest_wake.hold_lease('$ST'); time.sleep(900)" &
  LEASE=$!
  trap 'kill $LEASE 2>/dev/null' EXIT
else
  ex() { python3 /root/gexec.py "$PORT" "$1"; }
  cd_() { python3 "$CD" "$1" --qmp "$QMP" "${@:2}"; }
fi
sed 's/$/\r/' "$HERE/hello.txt" >"$P/HELLO.TXT" # Notepad wants CRLF
cd_ insert --label HPM477 "$P" | head -1
ex 'dir D:\W9XPRN.EXE' | grep -q W9XPRN || {
  echo "apply: the guest does not see the CD as D:" >&2
  exit 1
}
ex 'D:\INSTALL.BAT' >/dev/null
# W9XPRN is a GUI program that appends to C:\W9XPRN.LOG and ends it with
# "w9xprn: exit <rc>"; poll for that line (START /W waits when it is the exec command
# itself, but the log is the contract).
ex 'start /w D:\W9XPRN script D:\STEPS.TXT' >/dev/null
LOG=""
for _ in $(seq 1 30); do
  LOG="$(ex 'type C:\W9XPRN.LOG' | tr -d '\r')"
  echo "$LOG" | grep -q '^w9xprn: exit' && break
  sleep 2
done
ex 'del C:\W9XPRN.LOG' >/dev/null
echo "$LOG"
echo "$LOG" | grep -q '^OK files' && echo "$LOG" | grep -q '^w9xprn: exit 0' &&
  echo "$LOG" | grep -q $'^HP M477\tIP_10.99.0.50\tHP DeskJet 1200C/PS\t(default)' ||
  {
    echo "apply: the queue is not in place (log above)" >&2
    exit 1
  }
if [ "$PRINT" = 1 ]; then
  ex 'copy /y D:\HELLO.TXT C:\WINDOWS\TEMP\HELLO.TXT' >/dev/null
  ex 'notepad /p C:\WINDOWS\TEMP\HELLO.TXT' >/dev/null # GUI: returns at once, prints, exits
  echo "apply: Notepad is printing C:\\WINDOWS\\TEMP\\HELLO.TXT to HP M477"
fi
cd_ eject | head -1
