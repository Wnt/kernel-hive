#!/bin/bash
# install.sh <exec-host> <exec-port> <serve> — make everything a visitor clicks in a
# RUNNING win98se guest do what it says. Exec channel only: no reboot, no wizard.
# What was wrong and why: docs/guests/win9x.md "What a visitor clicks on win98se".
#
#   live:   install.sh 10.99.0.10 7788 ct:951:10.99.0.2:8099   (see w9x-push.sh for <serve>)
#
#  1. Internet Explorer and Opera open on a page the museum's web has.
#  2. The AOL shortcuts (desktop, Start menu) open the AOL page the museum has.
#
# MS-DOS Prompt is set to Full-screen by hand (its Properties > Screen): see the doc.
#
# Runs on labhost from a checkout under /data, right after `labctl reset win98se`.
# Recapture afterwards (docs/guests/win9x.md has the CPG_ settings).
set -euo pipefail
[ $# -eq 3 ] || {
  sed -n '2,7p' "$0"
  exit 1
}
H=$1 P=$2 SERVE=$3
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
W9X="$REPO/streamhost/guest-agents/win9x"
OPERA='C:\WINDOWS\APPLIC~1\OPERA\OPERA'
PROFILE='C:\WINDOWS\Application Data\Opera\OPERA'

gx() { GEXEC_HOST=$H timeout 120 python3 /root/gexec.py "$P" "$1"; }
want() { # want <pattern> <cmd>: run it, fail unless the output has the pattern
  gx "$2" | tr -d '\r' | grep -qi "$1" || {
    echo "install.sh: failed: $2" >&2
    exit 1
  }
}

B="$(mktemp -d)"
trap 'rm -rf "$B"' EXIT
gx "type $OPERA\\OPERAP~1.INI" >"$B/prefs"
gx "type $OPERA\\SPEEDD~1.INI" >"$B/speed"
python3 - "$B" <<'PY'
import re
import sys

d = sys.argv[1] + "/"
HOME = "http://www.microsoft.com/misc/mstw/"


def write(name, text):
    lines = text.replace("\r", "").strip("\n")
    open(d + name, "wb").write((lines.replace("\n", "\r\n") + "\r\n").encode())


prefs = open(d + "prefs", encoding="utf-8", newline="").read()
prefs, n = re.subn(r"Home URL=[^\r\n]*", "Home URL=" + HOME, prefs)
assert n == 1, "no Home URL in operaprefs.ini"
write("PREFS.INI", prefs)

speed = open(d + "speed", encoding="utf-8", newline="").read().replace("\r", "")
dials = [
    ("Yahoo!", "http://www.yahoo.com/"),
    ("Microsoft", "http://www.microsoft.com/"),
    ("Netscape", "http://home.netscape.com/"),
    ("AOL.COM", "http://www.aol.com/"),
    ("AltaVista", "http://search.retronet/"),
]
for i, (title, url) in enumerate(dials, 1):
    speed, n = re.subn(rf"(\[Speed Dial {i}\]\n)Title=.*\nUrl=.*", rf"\1Title={title}\nUrl={url}", speed)
    assert n == 1, f"no Speed Dial {i}"
write("SPEED.INI", speed)

write(
    "AOL.URL",
    "[InternetShortcut]\nURL=http://free.aol.com/\nIconIndex=0\n"
    "IconFile=C:\\PROGRAM FILES\\ICQ\\AOD\\aol\\circle_f1.ico",
)
main = "Software\\Microsoft\\Internet Explorer\\Main]\n"
write(
    "IE.REG",
    "REGEDIT4\n\n"
    f'[HKEY_CURRENT_USER\\{main}"First Home Page"=-\n"Start Page"="{HOME}"\n'
    '"Search Page"="http://search.retronet/"\n\n'
    f'[HKEY_LOCAL_MACHINE\\{main}"Start Page"="{HOME}"\n"Default_Page_URL"="{HOME}"\n',
)
PY
bash "$W9X/w9x-push.sh" "$H" "$P" "$SERVE" 'C:\VISIT' "$B"/{PREFS.INI,SPEED.INI,AOL.URL,IE.REG}

echo "== browsers"
# A copy over an 8.3 name keeps only that name, and Opera then writes a fresh profile beside
# it. So: delete, then copy to the long name.
gx "del $OPERA\\OPERAP~1.INI" >/dev/null
gx "del $OPERA\\SPEEDD~1.INI" >/dev/null
want "1 file" "copy C:\\VISIT\\PREFS.INI \"$PROFILE\\operaprefs.ini\""
want "1 file" "copy C:\\VISIT\\SPEED.INI \"$PROFILE\\speeddial.ini\""
gx 'regedit /s C:\VISIT\IE.REG'

echo "== AOL shortcuts"
for d in 'C:\WINDOWS\DESKTOP' 'C:\WINDOWS\Start Menu'; do
  gx "del \"$d\\Free AOL & Unlimited Internet.url\"" >/dev/null
  want "1 file" "copy C:\\VISIT\\AOL.URL \"$d\\Free AOL & Unlimited Internet.url\""
done

echo "== clean up"
gx 'deltree /y C:\VISIT' >/dev/null
gx 'del C:\WINDOWS\KFETCH.EXE' >/dev/null
echo "install.sh: done; now MS-DOS Prompt, then recapture"
