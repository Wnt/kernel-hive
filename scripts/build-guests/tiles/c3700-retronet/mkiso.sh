#!/bin/bash
# mkiso.sh GAIM_DIR PASSWORD_FILE OUT.iso: the CD for bake.sh, on a Mac (hdiutil) or Linux (genisoimage).
# GAIM_DIR has gaim.bin and cmaphold, built as docs/lab/retronet/STATION-c3700.md says.
# The password of the ICQ account goes on the CD: never commit or publish it.
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"
R="$H/../../../.."
W="$(mktemp -d)"
trap 'rm -rf "$W"' EXIT
umask 077
cp "$1/gaim.bin" "$1/cmaphold" "$H"/{bake.sh,gaim.dt,gaim.fp,hpm477.lp,kbdelay} "$W"
cp "$H/ipf.conf" "$W/ipf.con"
cp "$H/zz-local.js" "$W/zzlocal.js"
cp "$H/index.html" "$W/index.htm"
cp "$H/sessionetc" "$W/session.etc"
cp "$H/KhGaim.xpm" "$W/khgaim.xpm"
cp "$R/scripts/build-guests/common/hpsend.pl" "$W/hpsend.pl"
cp "$R/streamhost/stations/tru64/gaim-chrome.gtkrc" "$W/gtkrc"
python3 -c 'import sys;t=open(sys.argv[1]).read();p=open(sys.argv[2]).read().strip();open(sys.argv[3],"w").write(t.replace("@PASS@",p))' "$H/gaimrc.in" "$2" "$W/gaimrc"
rm -f "$3"
if command -v hdiutil >/dev/null; then
  hdiutil makehybrid -quiet -iso -o "$3" "$W"
else
  genisoimage -quiet -o "$3" "$W"
fi
