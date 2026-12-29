#!/usr/bin/env bash
# enable-exec.sh: a root shell on the serial line of the live xenix station, for
# `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that has `-serial unix:<dir>/serial.sock`, with nobody using it.
# Works on Multiscreen tty12, which nobody is logged in to, and goes back to
# tty01: the exhibit's screens keep their text. Recapture afterwards.
#
# NOT RUN YET: Xenix runs only under KVM (docs/guests/xenix.md), so there was no
# rehearsal on another machine. Look at the pictures in $OUT.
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
WAIT=6 type_text '\nroot\n'
type_text 'clear\n'
shot login

# getty owns the line, so the shell gets it as its controlling terminal and init
# brings it back. Entry Z of gettydefs starts our program in place of login: the
# first line labctl sends is taken as the name, and its retry finds the shell.
# getty may guess an upper-case terminal from that name; -lcase undoes it.
type_text 'cat >/etc/kh-serial\n:\nstty sane 9600 cs8 clocal -lcase -echo intr "^c"\nPATH=/bin:/usr/bin:/etc HOME=/ PS1= PS2=\nexport PATH HOME PS1 PS2\nexec /bin/sh\n'
keys ctrl-d
type_text 'chmod 700 /etc/kh-serial\n'
type_text '(echo; echo "Z # B9600 CLOCAL # B9600 CS8 SANE CLOCAL TAB3 #khx# Z # /etc/kh-serial"; echo) >>/etc/gettydefs\n'
type_text 'sed "s/^0mtty1a/0Ztty1a/" /etc/ttys >/tmp/t; cat /tmp/t >/etc/ttys; rm /tmp/t\n'
WAIT=5 type_text 'enable tty1a; grep tty1a /etc/ttys; tail -3 /etc/gettydefs\n'
shot installed
type_text 'clear; exit\n'
keys alt-f1

python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" 'uname -a; id; tty; exit 0'
shot after
echo "enable-exec: xenix answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
