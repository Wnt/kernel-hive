#!/usr/bin/env bash
# enable-exec.sh <guest address>: puts `labctl exec` (exec_kind sh_tcp, exec_user visitor)
# into the running Mac OS X 10.1 of station g4cube. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint, inside the clone's network
# namespace (ip netns exec). Opens Terminal from the Dock, has perl take kh-exec.pl on port
# 7788, and quits Terminal again. Recapture afterwards: it lives in RAM.
# Token: EXEC_TOKEN_G4CUBE in the box-side registry/local.env. Pictures in $OUT.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
HOST="${1:?usage: enable-exec.sh <guest address>}"
QMP="${QMP:?the qmp.sock of the clone}"
PTR="${PTR:?the ptr.sock of the clone}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-g4cube.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_G4CUBE=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_G4CUBE" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" --gap 0.15 --raw "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-3}" --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }
# point <x> <y> [click], in pixels, through the pointer's own socket (ramabs/1).
point() {
  python3 - "$PTR" "$@" <<'EOF'
import socket, sys, time

s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
move = f"MOVEA {sys.argv[2]} {sys.argv[3]}"
for n, verb in enumerate([move, move] + (["DOWN1", "UP1"] if sys.argv[4:] else []), 1):
    s.sendall(f"{n} {verb}\n".encode())
    time.sleep(0.4)
EOF
}

shot before
point 749 734 click # Terminal in the Dock
sleep 15
# deliver: the running kh-exec.pl, token filled in, to the perl waiting in Terminal.
deliver() {
  sed -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/scripts/build-guests/g4cube-exec/kh-exec.pl" | python3 -c '
import socket, sys
s = socket.create_connection((sys.argv[1], 7788), 20)
s.sendall(sys.stdin.buffer.read())
s.shutdown(socket.SHUT_WR)
s.settimeout(20)
s.recv(1)
' "$HOST"
}
# The guest loses a key now and then: ctrl-c and type again when nothing listens.
for try in 1 2 3 4; do
  # shellcheck disable=SC2016 # perl's variables
  WAIT=6 type_raw 'perl -MIO::Socket -e '"'"'$l=IO::Socket::INET->new(LocalPort=>7788,Listen=>1);$c=$l->accept;undef $/;$x=<$c>;close $c;close $l;eval $x'"'"$'\n'
  shot "typed$try"
  deliver 2>/dev/null && break
  [ "$try" -lt 4 ] || {
    echo "enable-exec: nothing listens on 7788, see $OUT/typed$try.png" >&2
    exit 1
  }
  WAIT=2 keys ctrl-c
done
sleep 5
shot installed
WAIT=3 keys meta_l-q
WAIT=6 keys ret # "Do you really want to quit Terminal?"
point 512 384   # where the scene has the pointer
sleep 3

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" --timeout 60 "$HOST" 7788 'uname -a; id; netstat -an | grep LISTEN'
shot after
echo "enable-exec: g4cube answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
