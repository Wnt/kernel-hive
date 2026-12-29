#!/usr/bin/env bash
# enable-exec.sh: a root shell on TCP 7788 of the live ravynos station, for
# `labctl exec` (exec_kind sh_tcp). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint, whose QEMU forwards
# 127.0.0.1:$PORT to port 7788 of the guest. Works in Terminal from the Dock (no key
# leaves the desktop for a text console) and closes its window again; an inetd with
# our line only starts one kh-exec per call. The guest is a live ISO: all of this is
# in its RAM, so a cold bake needs this script again. Look at the pictures in $OUT.
# Token: EXEC_TOKEN_RAVYNOS in the box-side registry/local.env.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/ravynos}"
QMP="${QMP:-$DIR/qmp.sock}"
PORT="${PORT:-17702}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-ravynos.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_RAVYNOS=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_RAVYNOS" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" --raw "$1" >/dev/null; }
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
point 469 947 click # Terminal in the Dock
sleep 10
point 500 400 click # the window takes keys only after a click
sleep 2
shot login
# /bin/sh, not zsh: no line editor of its own, so `stty -echo` holds.
WAIT=3 type_raw $'exec sudo -n /bin/sh\n'
WAIT=2 type_raw $'unset HISTFILE; set +o emacs +o vi; id; ifconfig; ls -l /usr/sbin/inetd; df /etc /tmp\n'
shot network

# The rest comes through the forwarded port, not the keyboard: Terminal dies while a
# long text is typed into it, and the token does not show on the screen.
WAIT=3 type_raw $'clear; nc -l 7788 >/tmp/kh; sh /tmp/kh; rm /tmp/kh\n'
{
  echo "cat >/etc/kh-exec <<'KHEND'"
  sed -e '1b' -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh"
  cat <<'EOF'
KHEND
chmod 700 /etc/kh-exec
grep -q "^khexec" /etc/services || echo "khexec 7788/tcp" >>/etc/services
echo "khexec stream tcp nowait/0/0 root /etc/kh-exec kh-exec" >/etc/kh-inetd.conf
# -R 0: no limit on calls a minute. No -l and no other service.
/usr/sbin/inetd -R 0 -p /var/run/kh-inetd.pid /etc/kh-inetd.conf
EOF
} | python3 -c '
import socket, sys
s = socket.create_connection(("127.0.0.1", int(sys.argv[1])), 10)
s.sendall(sys.stdin.buffer.read())
s.shutdown(socket.SHUT_WR)
s.settimeout(10)
s.recv(1)
' "$PORT"
sleep 4
shot installed
WAIT=3 type_raw $'clear; exit\n'
point 261 138 click # the red button; Terminal quits with its last window
sleep 6
point 500 500 # where the scene has the pointer

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" 127.0.0.1 "$PORT" 'uname -a; id; netstat -an | grep LISTEN'
shot after
echo "enable-exec: ravynos answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
