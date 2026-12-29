#!/usr/bin/env bash
# enable-exec.sh — put the exec agent (guest-agents/win9x/warpnet.c) into the running winxp.
#
# usage (labhost, root, nobody on the station): labctl reset winxp && enable-exec.sh
#
# Runs khinst.cmd from a CD with Win+R, then puts the station's own disc back. The pointer
# is not used. The picture must equal the checkpoint's afterwards; then recapture:
#   checkpoint-guard recapture winxp
set -euo pipefail
S=winxp
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
LABCTL="${LABCTL:-labctl}"
GUEST_CD="${GUEST_CD:-python3 $REPO/scripts/dev/guest-cd.py}"
LOCAL_ENV="${LABCTL_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
# The disc that the station's launcher inserts.
DISC="${KH_DISC:-$(sed -n 's/^ *-cdrom \([^ ]*\) .*/\1/p' "$REPO/streamhost/stations/$S/qemu-streamhost.sh")}"
ISO="/data/vms/sandbox/guest-cd/$S.iso"
AGENTS="$REPO/streamhost/guest-agents"

umask 077
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP:?}" "$ISO"' EXIT

GEXEC_TOKEN="$(sed -n 's/^EXEC_TOKEN_WINXP=//p' "$LOCAL_ENV" | head -1)"
[ -n "$GEXEC_TOKEN" ] || {
  echo "enable-exec: no EXEC_TOKEN_WINXP in $LOCAL_ENV" >&2
  exit 1
}
export GEXEC_TOKEN GEXEC_HOST="${KH_HOST:-10.99.0.18}"
guest() { python3 "$AGENTS/solaris/gexec.py" "${KH_PORT:-7788}" "$1"; }

[ -s "$AGENTS/win9x/warpnet7788.exe" ] || make -C "$AGENTS" win9x-exec
cp "$AGENTS/win9x/warpnet7788.exe" "$TMP/WARPNET.EXE"
sed 's/$/\r/' "$HERE/khinst.cmd" >"$TMP/KHINST.CMD"
printf '%s\r\n' "$GEXEC_TOKEN" >"$TMP/WARPNET.KEY"

$GUEST_CD insert --station "$S" --label KH "$TMP"
sleep 8 # XP opens a window for the disc; ejecting the disc closes it
"$LABCTL" key "$S" meta_l r >/dev/null
sleep 4
"$LABCTL" type "$S" 'd:\khinst' >/dev/null
"$LABCTL" key "$S" ret >/dev/null
for _ in $(seq 8); do
  sleep 2
  guest ver 2>/dev/null && break
done
guest ver >/dev/null

# Forget the line typed into Start > Run: it is the newest one of its list.
key='HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU'
list="$(guest "reg query $key /v MRUList" | tr -d '\r' | sed -n 's/.*REG_SZ[[:space:]]*//p')"
if guest "reg query $key /v ${list:0:1}" | grep -q 'khinst'; then
  guest "reg delete $key /v ${list:0:1} /f & reg add $key /v MRUList /d \"${list:1}\" /f" >/dev/null
fi

# Without this service XP opens no window for the station's own disc.
$GUEST_CD eject --station "$S"
sleep 3
guest 'net stop ShellHWDetection' >/dev/null
$GUEST_CD insert --station "$S" --image "$DISC"
sleep 5
guest 'net start ShellHWDetection' >/dev/null
echo "enable-exec: $S answers; compare the picture, then recapture"
