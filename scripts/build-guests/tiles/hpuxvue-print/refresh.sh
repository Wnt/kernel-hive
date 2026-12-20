#!/usr/bin/sh
# Runs IN the hpuxvue guest on a RUNNING desktop (a clone, or the live station
# before checkpoint-guard recapture): a cold boot needs none of this. vuewm
# re-reads sys.vuewmrc, the panels and the action types on f.restart
# (SharedPrint's wmrestart sends it), which also folds any open subpanel; and
# Mosaic reads its app-defaults only at start, so the running one is replaced
# by a fresh one at the same place and size (640x700+22+0; a
# position-only -geometry collapses the Mosaic window to its title) on the same page.
DISPLAY=:0
export DISPLAY
/opt/sharedprint/bin/wmrestart
for p in `ps -e | awk '$4 == "Mosaic-27b5" {print $1}'`; do
  kill $p
  while kill -0 $p 2>/dev/null; do sleep 1; done
done
cd /
WWW_HOME=http://spacejam.com/
export WWW_HOME
nohup /opt/mosaic/Mosaic-27b5 -geometry 640x700+22+0 http://spacejam.com/ >/dev/null 2>&1 &
echo KH_REFRESH_OK
