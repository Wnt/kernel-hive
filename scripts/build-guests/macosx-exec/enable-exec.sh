#!/usr/bin/env bash
# enable-exec.sh <guest address>: puts `labctl exec` (exec_kind sh_tcp) into Mac OS X
# 10.3, station macosx. Contract: docs/lab/EXEC-CHANNEL-SPEC.md; guide: EXEC-MACOSX.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint, inside the clone's
# network namespace (ip netns exec). Opens Terminal from the Dock, has nc take
# khinst.sh and kh-exec on port 7788, and closes Terminal again. Recapture afterwards.
# Token: EXEC_TOKEN_MACOSX in the box-side registry/local.env. Pictures in $OUT.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
HOST="${1:?usage: enable-exec.sh <guest address>}"
QMP="${QMP:?the qmp.sock of the clone}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-macosx.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_MACOSX=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_MACOSX" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" --raw "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" --keys "$@" >/dev/null; }
# point <x> <y> [click]: the tablet, in thousandths of the screen.
point() {
  python3 - "$QMP" "$@" <<'EOF'
import json, socket, sys, time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
io = s.makefile("rw")


def send(cmd, **args):
    io.write(json.dumps({"execute": cmd, "arguments": args}) + "\n")
    io.flush()
    while not {"return", "error"} & json.loads(io.readline()).keys():
        pass


io.readline()
send("qmp_capabilities")
at = [{"type": "abs", "data": {"axis": a, "value": int(v) * 32767 // 1000}} for a, v in zip("xy", sys.argv[2:4])]
send("input-send-event", events=at)
time.sleep(0.5)
for down in (True, False) if sys.argv[4:] else ():
    send("input-send-event", events=[{"type": "btn", "data": {"button": "left", "down": down}}])
    time.sleep(0.12)
EOF
}
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
point 585 964 click # Terminal in the Dock
sleep 15
# The visitor account has no password. The files come through the port, not the
# keyboard, so the token does not show on the screen.
WAIT=5 type_raw $'unset HISTFILE; clear; sudo sh -c "nc -l -p 7788 >/tmp/kh; sh /tmp/kh; rm /tmp/kh"; sudo -k\n'
WAIT=5 type_raw $'\n'
{
  echo "umask 077; mkdir -p /usr/local/sbin; cat >/usr/local/sbin/kh-exec <<'KHEND'"
  sed -e '1b' -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh"
  echo KHEND
  cat "$ROOT/scripts/build-guests/macosx-exec/khinst.sh"
} | python3 -c '
import socket, sys
s = socket.create_connection((sys.argv[1], 7788), 20)
s.sendall(sys.stdin.buffer.read())
s.shutdown(socket.SHUT_WR)
s.settimeout(20)
s.recv(1)
' "$HOST"
sleep 15
shot installed
type_raw $'clear; exit\n'
WAIT=6 keys meta_l-q
point 500 670 # where the scene has the pointer
sleep 2

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" --timeout 60 "$HOST" 7788 'uname -a; id; netstat -an | grep LISTEN'
shot after
echo "enable-exec: macosx answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
