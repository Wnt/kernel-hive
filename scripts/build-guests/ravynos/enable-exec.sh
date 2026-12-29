#!/usr/bin/env bash
# enable-exec.sh: a root shell on TCP 7788 of the live ravynos station, for
# `labctl exec` (exec_kind sh_tcp). Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on the station fresh from its checkpoint, started by
# the launcher that forwards 127.0.0.1:17702 to the guest, with nobody using it.
# Works on text console 2 (Alt-F2), so the desktop stays as it is; an inetd with
# our line only starts one kh-exec per call. Recapture afterwards. The guest is a
# live ISO: all of this is in its RAM, so a cold bake needs this script again.
# Token: EXEC_TOKEN_RAVYNOS in the box-side registry/local.env.
#
# NOT RUN YET. To be settled on the first run, on a clone, from the pictures in
# $OUT: that $BACK returns to the desktop, that the network card has its DHCP
# address (network.png), and that /usr/sbin/inetd is on the live image.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
DIR="${DIR:-/data/vms/streamhost/stations/ravynos}"
QMP="${QMP:-$DIR/qmp.sock}"
PORT="${PORT:-17702}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-ravynos.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
BACK="${BACK:-alt-f1}" # the console the WindowServer is on
TOKEN="${KH_EXEC_TOKEN:-$(sed -n 's/^EXEC_TOKEN_RAVYNOS=//p' /data/kernel-hive/registry/local.env | tr -d "\"'")}"
[ -n "$TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_RAVYNOS" >&2
  exit 1
}

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait "${WAIT:-1}" --raw "$1" >/dev/null; }
key() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 4 --keys "$1" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }

shot before
key alt-f2
WAIT=6 type_raw $'liveuser\n' # no password
shot login
# /bin/sh, not zsh: no line editor of its own, so `stty -echo` holds.
WAIT=3 type_raw $'exec sudo -n /bin/sh\n'
WAIT=2 type_raw $'unset HISTFILE; set +o emacs +o vi; id; ifconfig; ls -l /usr/sbin/inetd; df /etc /tmp\n'
shot network

WAIT=2 type_raw $'clear; stty -echo; sed -n "/^KHEND/q;p" >/etc/kh-exec\n'
type_raw "$(sed -e '1b' -e '/^#/d' -e "s/@TOKEN@/$TOKEN/" "$ROOT/streamhost/guest-agents/unix-inetd/kh-exec.sh")"$'\nKHEND\n'
type_raw $'stty echo; chmod 700 /etc/kh-exec\n'
type_raw $'grep -q "^khexec" /etc/services || echo "khexec 7788/tcp" >>/etc/services\n'
type_raw $'echo "khexec stream tcp nowait/0/0 root /etc/kh-exec kh-exec" >/etc/kh-inetd.conf\n'
# -R 0: no limit on calls a minute. No -l and no other service.
WAIT=3 type_raw $'/usr/sbin/inetd -R 0 -p /var/run/kh-inetd.pid /etc/kh-inetd.conf\n'
shot installed
WAIT=3 type_raw $'clear; exit\n'
key "$BACK"
sleep 3

KH_EXEC_TOKEN="$TOKEN" python3 "$ROOT/scripts/labctl.d/shexec.py" 127.0.0.1 "$PORT" 'uname -a; id; netstat -an | grep LISTEN'
shot after
echo "enable-exec: ravynos answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
