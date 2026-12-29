#!/usr/bin/env bash
# enable-exec.sh: puts `labctl exec` (exec_kind warpd_com) into the running Windows 2000 Server
# of station proliant380. Contract: docs/lab/EXEC-CHANNEL-SPEC.md.
#
# Runs on labhost as root, on a clone fresh from its checkpoint. The guest's network is closed
# to labhost and stays so: the agent (guest-agents/win9x/warpnet.c, built for COM1) is on the
# serial line, whose host end is com1.sock. It goes in from a CD with Win+R and starts with
# every sign-in. A clone has no ICQ server, and ICQ leaves a notice in the tray when it gives
# up, so recapture at once. The picture must equal the checkpoint's afterwards.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
QMP="${QMP:?the qmp.sock of the clone}"
COM1="${COM1:?the com1.sock of the clone}"
OUT="${OUT:-$(mktemp -d /tmp/enable-exec-proliant380.XXXXXX)}"
QMP_TYPE="${QMP_TYPE:-$ROOT/scripts/dev/qmp-type.py}"
GUEST_CD="${GUEST_CD:-python3 $ROOT/scripts/dev/guest-cd.py}"
AGENTS="$ROOT/streamhost/guest-agents"
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP:?}"' EXIT

type_raw() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 0.5 --raw "$1" >/dev/null; }
keys() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --wait 1 --keys "$@" >/dev/null; }
shot() { "$QMP_TYPE" --qmp "$QMP" --out "$OUT" --shot >/dev/null && mv "$OUT/cur.png" "$OUT/$1.png"; }
guest() { GEXEC_HOST="$COM1" timeout 4 python3 "$AGENTS/solaris/gexec.py" 0 "$1"; }

make -C "$AGENTS" win9x-exec-com >/dev/null
cp "$AGENTS/win9x/warpcom1.exe" "$TMP/WARPCOM1.EXE"
for f in khinst.cmd khexec.reg mru.vbs; do
  sed 's/$/\r/' "$HERE/$f" >"$TMP/$(tr '[:lower:]' '[:upper:]' <<<"$f")"
done

shot before
$GUEST_CD insert --qmp "$QMP" --label KH "$TMP"
sleep 2
keys meta_l-r
type_raw 'd:\khinst'$'\n'
for _ in 1 2 3 4 5; do guest 'ver' && break; done
guest 'cscript //nologo d:\mru.vbs'
$GUEST_CD eject --qmp "$QMP"
sleep 1
shot after
echo "enable-exec: proliant380 answers. Compare $OUT/before.png and $OUT/after.png, then recapture."
