#!/usr/bin/env bash
# enable-exec.sh: puts `labctl exec` (exec_kind serial_sh) into the running Android-x86 9 of
# station android. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint whose COM1 is $SERIAL. The guest
# has no network on purpose. Its console (Alt-F1) is a root shell: that starts a loop which keeps
# a root sh on ttyS0. It is on no disk, so a cold boot loses it: recapture afterwards.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
QMP="${QMP:?the qmp.sock of the clone}"
SERIAL="${SERIAL:?the serial.sock of the clone}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-android.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 3 --raw "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 3 --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
keys alt-f1
type_raw "setsid sh -c 'while :; do sh </dev/ttyS0 >/dev/ttyS0 2>&1; sleep 1; done' &"$'\n'
shot typed
type_raw $'clear\n'
keys alt-f7 # the screen of Android
python3 "$ROOT/scripts/labctl.d/serialsh.py" --timeout 60 "$(dirname "$SERIAL")" 'id; uname -a; getprop ro.build.version.release'
shot after
echo "enable-exec: android answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
