#!/usr/bin/env bash
# enable-exec.sh: a root shell on TCP 7788 of the live postmarketos station, for
# `labctl exec` (exec_kind sh_tcp). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that forwards 127.0.0.1:17703 to the guest, with nobody using it.
# Works on text console 3, so the phone's screen on console 7 stays as it is.
# systemd listens and starts one kh-exec per call; one firewall rule opens the
# port. Recapture afterwards.
# Token: EXEC_TOKEN_POSTMARKETOS in the box-side registry/local.env.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/postmarketos}"
QMP="${QMP:-$DIR/qmp.sock}"
PORT="${PORT:-17703}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-postmarketos.XXXXXX)}"
# A rehearsal on a QEMU without HMP puts its own typist here.
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
PIN="${PMOS_PIN:-147147}" # tiles/postmarketos-fixture.sh
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_POSTMARKETOS=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_POSTMARKETOS" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" --raw "$1" >/dev/null; }
key() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 5 --keys "$1" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }
file() { # <path> <mode>, contents on stdin; no line of it may be KHEND
  type_raw "cat >$1 <<'KHEND'; chmod $2 $1"$'\n'"$(cat)"$'\nKHEND\n'
}

shot before
key ctrl-alt-f3
WAIT=4 type_raw $'user\n'
WAIT=5 type_raw "$PIN"$'\n'
WAIT=3 type_raw $'unset HISTFILE; exec sudo -k sh\n'
WAIT=4 type_raw "$PIN"$'\n'
WAIT=2 type_raw $'unset HISTFILE; set +o emacs +o vi; mkdir -p /usr/local/sbin; clear; stty -echo\n'

sed -e '1b' -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh" | file /usr/local/sbin/kh-exec 700
file /etc/systemd/system/kh-exec.socket 644 <<'E2'
[Socket]
ListenStream=0.0.0.0:7788
Accept=yes
TriggerLimitIntervalSec=0
[Install]
WantedBy=sockets.target
E2
file /etc/systemd/system/kh-exec@.service 644 <<'E2'
[Unit]
CollectMode=inactive-or-failed
[Service]
ExecStart=/usr/local/sbin/kh-exec
StandardInput=socket
KillMode=process
E2
file /etc/nftables.d/50_kh-exec.nft 644 <<'E2'
table inet filter {
	chain input {
		ip saddr 10.0.2.2 tcp dport 7788 accept comment "labctl exec"
	}
}
E2
# The rules go in without a flush: a restart of nftables would do the same.
WAIT=8 type_raw $'stty echo; nft -f /etc/nftables.d/50_kh-exec.nft; systemctl daemon-reload; systemctl enable --now kh-exec.socket; sync\n'
shot installed
WAIT=3 type_raw $'clear; exit\n'
key ctrl-alt-f7
sleep 5

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" 127.0.0.1 "$PORT" 'uname -a; id; netstat -ltn'
shot after
echo "enable-exec: postmarketos answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
