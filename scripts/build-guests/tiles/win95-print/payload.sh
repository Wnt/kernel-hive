#!/bin/bash
# payload.sh <outdir> [cachedir] — build the win95 print-client payload (docs/guests/win9x.md,
# "Printing to hpm477"). Runs in CT950 (7z, cabextract); w9xprn.exe is built with mingw
# from streamhost/guest-agents/win9x/w9xprn.c (shared with win98se-print) with mingw
# locally if present, else on labhost over `ssh lab` (both see /data).
# Inputs are fetched from archive.org and checked against fixed SHA-256s:
#   hpspm98.exe      HP Standard Port Monitor for Windows 95/98 (item hpspm98_202310)
#   Win95_OSR25.iso  Windows 95 OSR 2.5 CD (item win95osr25_202001), for the in-box
#                    PostScript driver files in \WIN95\WIN95_15.CAB and _08
# Output tree (push it with scripts/dev/guest-cd.py insert; it is the guest's D:\):
#   INSTALL.BAT  HPM477.REG  STEPS.TXT  W9XPRN.EXE  HPSPM\  PS\  COLOR\
set -euo pipefail
OUT=${1:?outdir}
CACHE=${2:-/data/vms/sandbox/print-win95-cache}
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
mkdir -p "$CACHE" "$OUT"
fetch() { # fetch <url> <file> <sha256>
  local f="$CACHE/$2"
  if ! echo "$3  $f" | sha256sum -c --status 2>/dev/null; then
    curl -fsSL --retry 3 -o "$f.part" "$1"
    mv "$f.part" "$f"
    echo "$3  $f" | sha256sum -c --status || {
      echo "payload: $2 sha256 mismatch" >&2
      exit 1
    }
  fi
}
fetch https://archive.org/download/hpspm98_202310/hpspm98.exe hpspm98.exe \
  4d243d8c9a9a249dd548da137893c9ab07fbcb5ebf0c995dbee12b640b871e2d
fetch https://archive.org/download/win95osr25_202001/Win95_OSR25.iso Win95_OSR25.iso \
  493212b2a3cd391269e55a8fde5ee0a35e29ddece4b5910ec49df69ab62f5e26

T="$(mktemp -d "$CACHE/x.XXXX")"
trap 'rm -rf "$T"' EXIT
# HP monitor: the InstallShield self-extractor is a plain archive to 7z.
7z x -y -o"$T/hp" "$CACHE/hpspm98.exe" >/dev/null
mkdir -p "$OUT/HPSPM"
for f in HPTcpMon.dll HPTcpMUI.dll HPTcpMib.dll hpmnsnmp.dll Snmpapi.dll hptcpmon.ini hptcpmui.hlp; do
  cp "$T/hp/$f" "$OUT/HPSPM/$(echo "$f" | tr '[:lower:]' '[:upper:]')"
done
# PostScript driver files: MSPRINT.INF [PSCRIPT] + [HP1200C1.SPD]. They sit whole in
# WIN95_15.CAB, the colour profile in WIN95_08.CAB (`cabextract -l` on the whole set
# misattributes them to WIN95_02: it lists the merged chain). Shipped loose.
mkdir -p "$OUT/PS" "$OUT/COLOR"
7z x -y -o"$T/cd" "$CACHE/Win95_OSR25.iso" 'win95/win95_15.cab' 'win95/win95_08.cab' >/dev/null
for f in pscript.drv pscript.hlp pscript.ini testps.txt apple380.spd fonts.mfm iconlib.dll psmon.dll hp1200c1.spd hp1200ps.icm; do
  case "$f" in *.icm) cab=win95_08.cab ;; *) cab=win95_15.cab ;; esac
  cabextract -q -d "$T/ps" -F "$f" "$T/cd/win95/$cab" 2>/dev/null || true
  [ -f "$T/ps/$f" ] || {
    echo "payload: $f not in $cab" >&2
    exit 1
  }
  b="$(echo "$f" | tr '[:lower:]' '[:upper:]')"
  case "$b" in *.ICM) cp "$T/ps/$f" "$OUT/COLOR/$b" ;; *) cp "$T/ps/$f" "$OUT/PS/$b" ;; esac
done
# The same no-C-runtime GUI build as win98se-print/install.sh (see w9xprn.c for why).
CC="i686-w64-mingw32-gcc -Os -s -march=pentium -mtune=pentium -fno-builtin -fno-stack-protector \
  -mwindows -nostdlib -Wl,-e,_kmain -Wl,--no-insert-timestamp \
  -o $OUT/W9XPRN.EXE $REPO/streamhost/guest-agents/win9x/w9xprn.c -lwinspool -luser32 -lkernel32"
if command -v i686-w64-mingw32-gcc >/dev/null; then
  $CC
else
  ssh -n lab "$CC"
fi
# DOS text: CRLF line ends for COMMAND.COM and REGEDIT.
sed 's/$/\r/' "$HERE/install.bat" >"$OUT/INSTALL.BAT"
sed 's/$/\r/' "$HERE/hpm477.reg" >"$OUT/HPM477.REG"
sed 's/$/\r/' "$HERE/STEPS.TXT" >"$OUT/STEPS.TXT"
echo "payload: $(find "$OUT" -type f | wc -l) files in $OUT"
