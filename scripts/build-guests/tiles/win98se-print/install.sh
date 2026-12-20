#!/bin/bash
# install.sh <exec-host> <exec-port> <serve> — make a RUNNING win98se guest a
# print client of hpm477 (10.99.0.50, RAW 9100), entirely over the exec channel:
# no wizard, no reboot, no disk change. See docs/guests/win9x.md "Printing to hpm477".
#
#   live:   install.sh 10.99.0.10 7788 ct:951:10.99.0.2:8099
#   clone:  install.sh 127.0.0.1 <hostfwd> local:127.0.0.1:<port>:<guestfwd-ip>:<guestfwd-port>
#
# Steps (each one is what the GUI does underneath, so the spooler loads it live):
#  1. media: HP Standard Port Monitor for Windows 95/98 (hpspm98.exe, archive.org
#     item hpspm98_202310), md5-pinned, unpacked with 7z — the InstallShield
#     payload is plain files.
#  2. w9x-push.sh: the monitor DLLs, PORT.REG, STEPS.TXT and W9XPRN.EXE into
#     C:\PRNSRC; the monitor files are copied to C:\WINDOWS\SYSTEM.
#  3. the in-box PostScript driver files (msprint3.inf "HP Color LaserJet 5/5M PS",
#     PSCRIPT.DRV + HPCLJ5V2.SPD + deps) come out of the guest's own CAB set,
#     C:\WINDOWS\OPTIONS\CABS, with EXTRACT /A (BASE4.CAB heads the chain).
#  4. regedit /s PORT.REG: the monitor's port IP_10.99.0.50 (RAW 9100, SNMP on),
#     imported BEFORE the monitor loads so it enumerates the port.
#  5. W9XPRN script STEPS.TXT: AddMonitor x2, AddPrinterDriver, AddPrinter
#     "HP M477", WIN.INI default printer.
#  6. clean up C:\PRNSRC and KFETCH.EXE so the checkpoint carries only the printer.
#
# Runs on labhost. Needs /root/gexec.py, 7z, curl, i686-w64-mingw32-gcc, pct (ct:).
set -euo pipefail
[ $# -eq 3 ] || {
  sed -n '2,8p' "$0"
  exit 1
}
H=$1 P=$2 SERVE=$3
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../.." && pwd)"
W9X="$REPO/streamhost/guest-agents/win9x"
CACHE="${W98PRN_CACHE:-/var/cache/kh-media/win98se-print}"
URL=https://archive.org/download/hpspm98_202310/hpspm98.exe
MD5=a34dac4b51107fae8597732f461ec02c
MONFILES="HPTcpMon.dll HPTcpMUI.dll HPTcpMib.dll hptcpmon.ini hptcpmui.hlp hpmnsnmp.dll Snmpapi.dll"
DRVFILES="HPCLJ5V2.SPD PSCRIPT.DRV PSCRIPT.HLP PSCRIPT.INI TESTPS.TXT APPLE380.SPD FONTS.MFM ICONLIB.DLL PSMON.DLL"

gx() { GEXEC_HOST=$H timeout 120 python3 /root/gexec.py "$P" "$1"; }
step() { echo "== $*"; }

step "1. media"
mkdir -p "$CACHE"
[ -f "$CACHE/hpspm98.exe" ] || curl -fsSL -o "$CACHE/hpspm98.exe" "$URL"
echo "$MD5  $CACHE/hpspm98.exe" | md5sum -c --quiet
[ -f "$CACHE/x/HPTcpMon.dll" ] || 7z x -y -o"$CACHE/x" "$CACHE/hpspm98.exe" >/dev/null

step "2. push"
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
i686-w64-mingw32-gcc -Os -s -march=pentium -mtune=pentium -fno-builtin -fno-stack-protector \
  -mwindows -nostdlib -Wl,-e,_kmain -Wl,--no-insert-timestamp \
  -o "$BUILD/W9XPRN.EXE" "$W9X/w9xprn.c" -lwinspool -luser32 -lkernel32
# The repo stores text as LF (.gitattributes); REGEDIT4 wants CRLF.
for t in PORT.REG STEPS.TXT; do sed 's/\r*$/\r/' "$HERE/$t" >"$BUILD/$t"; done
files=()
for f in $MONFILES; do files+=("$CACHE/x/$f"); done
bash "$W9X/w9x-push.sh" "$H" "$P" "$SERVE" 'C:\PRNSRC' "${files[@]}" \
  "$BUILD/PORT.REG" "$BUILD/STEPS.TXT" "$BUILD/W9XPRN.EXE"
for f in $MONFILES; do
  u=$(echo "$f" | tr '[:lower:]' '[:upper:]')
  gx "copy /y C:\\PRNSRC\\$u C:\\WINDOWS\\SYSTEM\\$u" | tr -d '\r' | grep -q "1 file" ||
    {
      echo "copy $u failed" >&2
      exit 1
    }
done

step "3. driver files from the guest's CAB set"
for f in $DRVFILES; do
  if gx "dir C:\\WINDOWS\\SYSTEM\\$f" | grep -qi "1 file"; then
    echo "$f: present"
    continue
  fi
  gx "extract /a /l C:\\WINDOWS\\SYSTEM C:\\WINDOWS\\OPTIONS\\CABS\\BASE4.CAB $f" >/dev/null
  gx "dir C:\\WINDOWS\\SYSTEM\\$f" | grep -qi "1 file" || {
    echo "$f: NOT extracted" >&2
    exit 1
  }
  echo "$f: extracted"
done

step "4. port"
gx 'regedit /s C:\PRNSRC\PORT.REG'

step "5. monitor, driver, printer, default"
# W9XPRN is a GUI program that logs to C:\W9XPRN.LOG (see w9xprn.c for why);
# COMMAND.COM does not wait for it, so poll the log for its exit line.
gx 'del C:\W9XPRN.LOG' >/dev/null || true
gx 'C:\PRNSRC\W9XPRN.EXE script C:\PRNSRC\STEPS.TXT' >/dev/null
out=""
for _ in $(seq 1 60); do
  out=$(gx 'type C:\W9XPRN.LOG' | tr -d '\r')
  echo "$out" | grep -q '^w9xprn: exit' && break
  sleep 2
done
echo "$out"
echo "$out" | grep -q '^w9xprn: exit 0' || {
  echo "install.sh: W9XPRN failed" >&2
  exit 1
}
echo "$out" | grep -q '^HP M477	IP_10.99.0.50	HP Color LaserJet 5/5M PS	(default)' ||
  {
    echo "install.sh: HP M477 is not the default printer" >&2
    exit 1
  }

step "6. clean up"
gx 'deltree /y C:\PRNSRC' >/dev/null
gx 'del C:\WINDOWS\KFETCH.EXE' >/dev/null
gx 'del C:\W9XPRN.LOG' >/dev/null
echo "install.sh: done — print from any app; the job lands in hpm477's bin"
