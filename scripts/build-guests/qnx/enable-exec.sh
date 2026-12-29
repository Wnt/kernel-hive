#!/usr/bin/env bash
# enable-exec.sh: a root shell on TCP 7788 of the live qnx station, for
# `labctl exec` (exec_kind sh_tcp). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that forwards 127.0.0.1:17701 to the guest, with nobody using it.
# Opens a Terminal from the Launch menu, starts an inetd that has our line only,
# and closes the Terminal. Recapture afterwards. The guest is a LiveCD: all of
# this is in its RAM, so a cold bake (golden-bake.sh) needs this script again.
# Token: EXEC_TOKEN_QNX in the box-side registry/local.env.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/qnx}"
QMP="${QMP:-$DIR/qmp.sock}"
PORT="${PORT:-17701}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-qnx.XXXXXX)}"
# A rehearsal on a QEMU without HMP puts its own typist here.
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_QNX=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_QNX" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" --raw "$1" >/dev/null; }
keys() {
  local k
  for k in "$@"; do "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 0.5 --keys "$k" >/dev/null; done
}
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
# Launch > Utilities > Terminal
keys meta_l down down down down right down down down down down down down ret
sleep 6
shot terminal

# No echo while the token goes in. /etc is in RAM, /usr on the CD.
WAIT=2 type_raw $'stty -echo; sed -n "/^KHEND/q;p" >/etc/kh-exec\n'
type_raw "$(sed -e '1b' -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh")"$'\nKHEND\n'
type_raw $'stty echo; chmod 700 /etc/kh-exec\n'
type_raw $'echo "7788 stream tcp nowait.1000 root /etc/kh-exec kh-exec" >/etc/kh-inetd.conf\n'
WAIT=3 type_raw $'inetd /etc/kh-inetd.conf\n'
shot installed
WAIT=3 type_raw $'exit\n'

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" 127.0.0.1 "$PORT" 'uname -a; id; netstat -an | grep LISTEN'
shot after
echo "enable-exec: qnx answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
