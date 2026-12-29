#!/usr/bin/env bash
# enable-exec.sh: puts `labctl exec` (exec_kind ssh_vms) into OpenVMS, station openvms.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on copies of both OpenVMS disks: only the client QEMU, just restored
# from leanx-preconnect and running, without the bridge. The guest's own sshd is up already; it
# gets labhost's key and KH_EXEC.COM, typed on the VGA console, which no visitor sees. Then the
# desktop procedure starts again and this stops the machine inside its first WAIT. After it:
#   delvm leanx-preconnect, savevm leanx-preconnect; prove the pair in a new QEMU.
# shellcheck disable=SC2016 # the dollar signs are DCL
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
QMP="${QMP:?the qmp.sock of the OpenVMS copy}"
PORT="${PORT:?the forward to port 22 of the copy}"
KEY="${KEY:-/root/.ssh/gallery_guest_key}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-openvms.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --gap 0.04 --wait 1 --raw "$1"$'\n' >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 1 --keys "$@" >/dev/null; }

keys ctrl-y
type_raw 'CREATE/DIRECTORY SYS$SYSROOT:[SYSMGR.SSH]'
type_raw 'CREATE SYS$SYSROOT:[SYSMGR.SSH]AUTHORIZED_KEYS.'
type_raw "$(cut -d' ' -f1,2 "$KEY.pub")"
keys ctrl-z
type_raw 'SET SECURITY/PROTECTION=(S:RWED,O:RWED,G,W) SYS$SYSROOT:[SYSMGR.SSH]AUTHORIZED_KEYS.'
type_raw 'CREATE SYS$MANAGER:KH_EXEC.COM'
type_raw "$(cat "$HERE/kh-exec.com")"
keys ctrl-z

python3 - "$ROOT" "$PORT" "$KEY" <<'PY'
import sys

sys.path.insert(0, sys.argv[1] + "/scripts/labctl.d")
import vmsexec

ssh = ["ssh", "-q", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null"]
ssh += ["-p", sys.argv[2], "-i", sys.argv[3], "system@127.0.0.1"]
code, out, why = vmsexec.run(ssh, 'WRITE SYS$OUTPUT "khok"', 60)
if code or out.strip() != b"khok":
    sys.exit(f"enable-exec: no answer: {code} {out!r} {why}")
PY

"$QMP_TYPE" --qmp "$QMP" --out "$OUT" --gap 0.04 --wait 0.5 --raw '@SYS$MANAGER:LEANX_FIXTURE.COM'$'\n' >/dev/null
python3 - "$ROOT" "$QMP" <<'PY'
import sys

sys.path.insert(0, sys.argv[1] + "/scripts/lib")
from labqmp import QMPClient

with QMPClient(sys.argv[2]) as qmp:
    qmp.execute("stop")
PY
"$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null
echo "enable-exec: openvms answers and waits in its procedure (see $OUT/cur.png); save the pair now."
