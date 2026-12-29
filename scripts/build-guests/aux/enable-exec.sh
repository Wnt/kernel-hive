#!/usr/bin/env bash
# enable-exec.sh: a root shell on the modem port of the live aux station, for
# `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, with nobody
# using it. Types in the scene's CommandShell, which is already root and has the
# keyboard, then clears it. Compare the pictures in $OUT before recapturing.
#
# NOT RUN YET. To be settled on the first run, on a clone: that /dev/tty0 is the
# port QEMU gives to -serial, that init takes the new inittab line on `telinit q`,
# and that the cleared window looks like the scene (its prompt is on another line
# if the scene had text in it).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/aux}"
QMP="${QMP:-$DIR/qmp.sock}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-aux.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_text() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" "$1" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
type_text 'exec /bin/sh\n'
type_text 'unset HISTFILE; id; grep tty0 /etc/inittab; ls -l /dev/tty0 /dev/modem\n'
shot found
type_text 'sed "/^KHEND/q" >/etc/kh-serial\n#!/bin/sh\nstty sane 9600 cs8 clocal -echo intr "^c" </dev/tty0\nPATH=/bin:/usr/bin:/etc:/usr/ucb HOME=/ PS1= PS2=\nexport PATH HOME PS1 PS2\nexec /bin/sh -i </dev/tty0 >/dev/tty0 2>&1\nKHEND\n'
type_text 'chmod 700 /etc/kh-serial; cp /etc/inittab /etc/inittab.kh\n'
# The stock getty line for tty0, if there is one, must not share the port.
type_text 'sed "/tty0/s/:respawn:/:off:/" /etc/inittab.kh >/etc/inittab; echo "kh:2:respawn:/etc/kh-serial" >>/etc/inittab\n'
WAIT=8 type_text 'telinit q; tail -3 /etc/inittab; sync\n'
shot installed
type_text 'clear; exec /bin/csh\n'

python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" 'uname -a; id; ps -ef | grep kh-serial'
shot after
echo "enable-exec: aux answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
