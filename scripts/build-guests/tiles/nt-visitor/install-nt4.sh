#!/bin/bash
# install-nt4.sh [station] — what install.sh does, for NT 4.0, which has no Windows Script
# Host: the ICQ installer's AOL shortcuts and Internet Explorer's home and search page open
# pages the retronet has. Exec channel only (`labctl exec`).
#
# Runs on labhost, holding a wake lease, right after `labctl reset nt4`. Recapture
# afterwards (docs/guests/nt4.md has the CPG_ settings).
set -euo pipefail
STATION=${1:-nt4}
gx() { labctl exec "$STATION" "$1"; }
# warpnet appends its own redirect: one's own counts only inside parentheses.
put() { gx "(echo.$2 >> \"$1\")" >/dev/null; }

P='C:\WINNT\Profiles'
for f in "$P\\Administrator\\Desktop" "$P\\Administrator\\Favorites" "$P\\All Users\\Start Menu"; do
  f="$f\\Free AOL & Unlimited Internet.url"
  gx "del \"$f\"" >/dev/null
  put "$f" '[InternetShortcut]'
  put "$f" 'URL=http://free.aol.com/'
  put "$f" 'IconIndex=0'
  put "$f" 'IconFile=C:\PROGRA~1\ICQ\AOD\aol\circle_f1.ico'
  gx "type \"$f\""
done

R='C:\Temp\visitor.reg'
put "$R" 'REGEDIT4'
put "$R" ''
put "$R" '[HKEY_CURRENT_USER\Software\Microsoft\Internet Explorer\Main]'
put "$R" '"Start Page"="http://www.microsoft.com/misc/mstw/"'
put "$R" '"First Home Page"=-'
put "$R" '"Search Page"="http://search.retronet/"'
# 110,110 to 810,647: the browser opens clear of the ICQ window, which stays on top.
put "$R" '"Window_Placement"=hex:2c,00,00,00,00,00,00,00,01,00,00,00,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,ff,6e,00,00,00,6e,00,00,00,2a,03,00,00,87,02,00,00'
gx "if exist $R regedit /s $R"
gx "del $R"
