#!/bin/bash
# stage.sh <exec-host> <exec-port> <tftp-host> — pull the print payload into an
# nt4 guest over its warpnet exec channel and register the LPR port monitor.
# Live: stage.sh 10.99.0.12 7788 10.99.0.2 (tinytftp.py serving the payload on
# the gateway CT). Runs on labhost (needs /root/gexec.py). See docs/guests/nt4.md.
H=$1
P=$2
T=$3
x() {
  echo "> $*"
  GEXEC_HOST=$H timeout 120 python3 /root/gexec.py "$P" "$*"
  echo " [rc=$?]"
}
x 'mkdir C:\PRNSRC'
for f in pscript.dll pscrptui.dll pscript.hlp hpclj5v2.ppd lprmon.dll lprhelp.dll lprmon.reg; do
  x "tftp -i $T GET $f C:\\PRNSRC\\$f"
done
# NT4's copy has no /y.
x 'copy C:\PRNSRC\lprmon.dll C:\WINNT\system32\lprmon.dll'
x 'copy C:\PRNSRC\lprhelp.dll C:\WINNT\system32\lprhelp.dll'
x 'regedit /s C:\PRNSRC\lprmon.reg'
x 'net stop spooler'
x 'net start spooler'
x 'dir C:\PRNSRC C:\WINNT\system32\lpr*.dll'
