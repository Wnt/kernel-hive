#!/usr/bin/env bash
# enable-exec.sh: a root shell on the serial line of the live minix2 station,
# for `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that has `-serial unix:<dir>/serial.sock`, with nobody using it.
# The shipped kernel has no RS-232 driver, so Minix builds itself a new one with
# its own sources, like a student would; the other options stay as they were.
# Then a cold boot, the exhibit's scene, and the proof. Recapture afterwards.
# shellcheck disable=SC2016 # the guest's shell expands these
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/minix2}"
QMP="${QMP:-$DIR/qmp.sock}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-minix2.XXXXXX)}"
# A rehearsal on a QEMU without HMP puts its own typist here.
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_text() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 1 --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }
guest() { python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" "$1"; }

shot before

# init keeps the shell on the line, as it does the gettys.
type_text 'cat >/usr/local/bin/kh-serial\n#!/bin/sh\nstty -echo intr ^C\nPS1= PS2= HOME=/\nexport PS1 PS2 HOME\nexec /bin/sh\n'
keys ctrl-d
type_text 'chmod 700 /usr/local/bin/kh-serial; sed "/^tty00/s:unknown.*:unknown /usr/local/bin/kh-serial:" /etc/ttytab >/tmp/t; cat /tmp/t >/etc/ttytab; rm /tmp/t\n'

# The boot monitor always takes /minix/2.0.4; the shipped kernel stays beside it.
type_text 'cd /usr/src/tools; C=/usr/include/minix/config.h; cp -p $C /tmp/c\n'
type_text 'sed -e "/define.*NR_CONS/s/4/2/" -e "/define.*NR_RS_LINES/s/0/1/" -e "/define.*NR_PTYS/s/4/0/" /tmp/c >$C\n'
type_text 'make programs image >/tmp/m 2>&1 && cp -p /minix/2.0.4 /minix/2.0.4.orig && cp image /minix/2.0.4; make clean >/tmp/m 2>&1; cp -p /tmp/c $C; rm /tmp/c /tmp/m; clear\n'

# The build ends with an empty screen: next to no lit pixels in the picture.
for _ in $(seq 120); do
  sleep 5
  shot build
  python3 -c 'import sys; from PIL import Image; h = Image.open(sys.argv[1]).convert("L").histogram(); sys.exit(sum(h[64:]) > 400)' "$OUT/build.png" && break
done
WAIT=10 type_text 'shutdown -h now\n'

# A cold start, not a warm one: in the rehearsal the boot monitor stopped after `shutdown -r` with
# the new kernel. It waits for `=`.
python3 - "$QMP" <<'E2'
import json, socket, sys
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
f = s.makefile("rw")
f.readline()
for c in ("qmp_capabilities", "system_reset"):
    f.write(json.dumps({"execute": c}) + "\n")
    f.flush()
    while "return" not in f.readline():
        pass
E2
sleep 10
keys equal
sleep 15
guest 'uname -a; id'

# The exhibit's scene.
WAIT=4 type_text 'root\n'
WAIT=4 type_text 'clear; uname -a; ls /usr/src\n'
shot after
echo "enable-exec: minix2 answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
