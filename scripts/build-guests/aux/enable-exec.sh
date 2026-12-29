#!/usr/bin/env bash
# enable-exec.sh: a root shell on the modem port of the live aux station, for
# `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone of the station fresh from its checkpoint.
# Opens a second CommandShell (the first is the scene's, already root), works
# there and closes it. Compare the pictures in $OUT before recapturing.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/aux}"
QMP="${QMP:-$DIR/qmp.sock}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-aux.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_text() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" "$1" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" --keys "$@" >/dev/null; }

shot before
# A window of our own: the scene's shell keeps its text and its history.
WAIT=8 keys meta_l-n
WAIT=5 type_text 'exec /bin/sh\n'
type_text 'unset HISTFILE; id; grep tty0 /etc/inittab; ls -l /dev/tty0 /dev/modem\n'
shot found
# cat and ctrl-d, not sed's q: this sed reads ahead and eats the next command.
# init opens the port and it stays open: the last close resets it to a raw line, which
# gives the shell its input four characters at a time and knows no Control-C. The
# script does not open it itself: this sh would read the rest of the script from there.
type_text 'cat >/etc/kh-serial\nstty sane 9600 cs8 -parenb -istrip clocal -echo intr "^c"\nPATH=/bin:/usr/bin:/etc:/usr/ucb HOME=/ PS1= PS2=\nexport PATH HOME PS1 PS2\nexec /bin/sh -i\n'
keys ctrl-d
type_text 'chmod 700 /etc/kh-serial; cp /etc/inittab /etc/inittab.kh; ls -l /etc/inittab*\n'
# The stock getty line for tty0 is off; the port is ours alone.
type_text 'test -s /etc/inittab.kh && echo "kh:2:respawn:/bin/sh /etc/kh-serial </dev/tty0 >/dev/tty0 2>&1" >>/etc/inittab\n'
WAIT=8 type_text 'telinit q; tail -3 /etc/inittab; ps -ef | grep kh-; sync\n'
shot installed
WAIT="${CLOSE_WAIT:-6}" keys meta_l-w
# The Mac hides the pointer while one types; a move there and back shows it again.
for x in 4 -4; do "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 1 --mouse "$x" 0 >/dev/null; done
shot closed

python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" 'uname -a; id; ps -ef | grep kh-serial'
shot after
echo "enable-exec: aux answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
