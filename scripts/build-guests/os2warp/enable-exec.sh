#!/usr/bin/env bash
# enable-exec.sh — put the exec agent (guest-agents/os2/khexec.c) into the running os2warp.
#
# usage (labhost, root, nobody on the station): labctl reset os2warp && enable-exec.sh
#
# Starts from the checkpoint's scene: WebExplorer in front, FaxWorks minimised. It opens
# an OS/2 Window from the desktop, runs khinst.cmd from a CD, closes the window and
# gives WebExplorer the focus again. The pointer is not used, so the pointer agent keeps
# its serial line. Only the clock may differ from the checkpoint; then recapture:
#   CPG_DIRTY_CMD='labctl key os2warp ctrl esc; sleep 2' checkpoint-guard recapture os2warp
set -euo pipefail
S=os2warp
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
LABCTL="${LABCTL:-labctl}"
GUEST_CD="${GUEST_CD:-python3 $REPO/scripts/dev/guest-cd.py}"
LOCAL_ENV="${LABCTL_LOCAL_ENV:-/data/kernel-hive/registry/local.env}"
ISO="/data/vms/sandbox/guest-cd/$S.iso"

umask 077
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP:?}" "$ISO"' EXIT

token="$(sed -n 's/^EXEC_TOKEN_OS2WARP=//p' "$LOCAL_ENV" | head -1)"
[ -n "$token" ] || {
  echo "enable-exec: no EXEC_TOKEN_OS2WARP in $LOCAL_ENV" >&2
  exit 1
}
AGENTS="$REPO/streamhost/guest-agents"
if [ ! -s "$AGENTS/os2/KHEXEC.EXE" ]; then
  export WATCOM="${WATCOM:-/opt/watcom}"
  PATH="$WATCOM/binl:$PATH" INCLUDE="$WATCOM/h:$WATCOM/h/os2" EDPATH="$WATCOM/eddat" make -C "$AGENTS" os2-exec
fi
cp "$AGENTS/os2/KHEXEC.EXE" "$TMP/"
sed 's/$/\r/' "$HERE/khinst.cmd" >"$TMP/KHINST.CMD"
printf '%s\r\n' "$token" >"$TMP/KHEXEC.KEY"

key() { "$LABCTL" key "$S" "$@" >/dev/null && sleep "${GAP:-1.5}"; }
# The Window List is sorted: 1 the desktop, 2 WarpCenter, 3 WebExplorer.
desktop() { key ctrl esc && key home && key ret; }

$GUEST_CD insert --station "$S" --label KH "$TMP"
desktop
key o # the first object whose name starts with O: "OS/2 Window"
key ret
sleep 4
"$LABCTL" type "$S" 'd:khinst' >/dev/null
key ret
sleep 6
"$LABCTL" type "$S" 'exit' >/dev/null
key ret
desktop
key ctrl backslash # selects nothing on the desktop
key ctrl esc
key home
key down
key down
key ret
$GUEST_CD eject --station "$S"

KH_EXEC_TOKEN="$token" python3 "$REPO/scripts/labctl.d/shexec.py" --line \
  "${KH_HOST:-10.99.0.19}" "${KH_PORT:-7788}" ver
echo "enable-exec: $S answers; compare the picture, then recapture"
