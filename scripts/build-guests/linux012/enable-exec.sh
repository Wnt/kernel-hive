#!/usr/bin/env bash
# enable-exec.sh: a root shell on the serial line of the live linux012 station,
# for `labctl exec` (exec_kind serial_sh). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that has `-serial unix:<dir>/serial.sock`, with nobody using it.
# Types a 1.4 KB program into the guest (kh-serial.py) and a line into /etc/rc,
# starts the machine cold, and types the exhibit's scene. Recapture afterwards.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/linux012}"
QMP="${QMP:-$DIR/qmp.sock}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-linux012.XXXXXX)}"
# A rehearsal on a QEMU without HMP puts its own typist here.
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" --raw "$1"$'\n' >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
type_raw "$(python3 "$HERE/kh-serial.py" /etc/kh-serial)"
# update(8) writes the disk every 30 s; the root filesystem has no sync command.
WAIT=40 type_raw "echo '/etc/kh-serial &' >>/etc/rc"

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
# The boot chain asks about SVGA modes and takes any key but Return.
sleep 10
"$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 10 --keys spc >/dev/null
python3 "$ROOT/scripts/labctl.d/serialsh.py" "$DIR" 'ls -l /dev/ttys1 /etc/kh-serial'

# The exhibit's scene.
WAIT=3 type_raw $'\ncat /etc/passwd'
shot after
echo "enable-exec: linux012 answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
