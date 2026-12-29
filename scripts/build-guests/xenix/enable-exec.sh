#!/usr/bin/env bash
# enable-exec.sh: a root shell on the serial line of the live xenix station, for
# `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint, started by
# the launcher that has `-serial unix:<dir>/serial.sock`, with nobody using it.
# Works on Multiscreen tty12, which nobody is logged in to, and goes back to
# tty01: the exhibit's screens keep their text. Recapture afterwards.
#
# Xenix runs only under KVM (docs/guests/xenix.md). Look at the pictures in $OUT.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/xenix}"
QMP="${QMP:-$DIR/qmp.sock}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-xenix.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_text() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-2}" "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 2 --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
keys alt-f12
WAIT=5 type_text '\n'
WAIT=6 type_text 'root\n'
type_text 'clear\n'
shot login

# getty cannot start it: it execs a binary without arguments only, and asks for a name
# first. So cron does, now and (from /etc/rc) at a cold start. The shell then has no
# controlling terminal: Control-C does not reach a command that runs too long, and the
# line is busy until it ends or the station is reset.
type_text 'cat >/etc/kh-serial\nexec </dev/tty1a >/dev/tty1a 2>&1\nstty sane 9600 cs8 clocal -echo intr "^c"\nPATH=/bin:/usr/bin:/etc HOME=/ PS1= PS2=\nexport PATH HOME PS1 PS2\ncd /\ntrap : 2\nwhile :; do /bin/sh; done\n'
keys ctrl-d
type_text 'cat >>/etc/rc\necho ". /etc/kh-serial" | at now + 1 minute >/dev/null 2>&1\n'
keys ctrl-d
type_text 'chmod 700 /etc/kh-serial; clear; tail -12 /etc/rc; echo ". /etc/kh-serial" | at now + 1 minute; date\n'
shot installed
sleep 70
type_text 'clear; exit\n'
keys alt-f1

python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" 'uname -a; id; tty; exit 0'
shot after
echo "enable-exec: xenix answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
