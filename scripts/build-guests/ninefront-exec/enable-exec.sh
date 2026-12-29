#!/usr/bin/env bash
# enable-exec.sh <host> <port>: puts `labctl exec` (exec_kind sh_tcp, exec_user glenda) into the
# running 9front of station ninefront. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint; <host> <port> is the clone's
# forward to the guest's 7788. The terminal window has the keyboard in the checkpoint: it takes
# kh-exec.rc on that port, starts it and clears itself. Recapture afterwards: it lives in RAM.
# Token: EXEC_TOKEN_NINEFRONT in the box-side registry/local.env. Pictures in $OUT.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
HOST="${1:?usage: enable-exec.sh <host> <port>}"
PORT="${2:?usage: enable-exec.sh <host> <port>}"
QMP="${QMP:?the qmp.sock of the clone}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-ninefront.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_NINEFRONT=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_NINEFRONT" >&2
  exit 1
}
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
"$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 4 --raw \
  "aux/listen1 -1t 'tcp!*!7788' /bin/rc -c 'cat >/tmp/k'; rc /tmp/k; rm /tmp/k; echo -n >/dev/text"$'\n' >/dev/null
shot typed
sed -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/scripts/build-guests/ninefront-exec/kh-exec.rc" | python3 -c '
import socket, sys
s = socket.create_connection((sys.argv[1], int(sys.argv[2])), 20)
s.sendall(sys.stdin.buffer.read())
s.shutdown(socket.SHUT_WR)
s.settimeout(20)
s.recv(1)
' "$HOST" "$PORT"
sleep 3
KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" --timeout 60 "$HOST" "$PORT" \
  'cat /dev/osversion; cat /dev/user; echo; ls /tmp; netstat -n | grep Listen'
shot after
echo "enable-exec: ninefront answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
