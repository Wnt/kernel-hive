#!/usr/bin/sh
# refresh.sh wm|files|mosaic
# Runs IN the hpuxvue guest on a RUNNING desktop (a clone, or the live station
# before checkpoint-guard recapture): a cold boot needs none of this.
#   wm      vuewm re-reads sys.vuewmrc, the panels and the action types on
#           f.restart (SharedPrint's wmrestart sends it). vuewm first asks
#           "Restart Workspace Manager?" -- somebody must click OK (on the live
#           station: station-drive.py hpuxvue -- click 552 540) and the restart
#           must finish before step two.
#   files   f.restart also starts a second message server (softmsgsrv), and the
#           running vuefile stays with the first: the panel's File Manager,
#           Toolbox and Trash buttons then only raise an "Action [Error]" box
#           (the 2026-12-20 golden shipped like that). A fresh vuefile joins the
#           new server. It opens its window at the top left: drag it back
#           beside Mosaic.
#   mosaic  Mosaic reads its app-defaults only at start, so the running one is
#           replaced by a fresh one at the same place and size on the same page.
#           A position-only -geometry collapses the window to its title bar, and
#           a window mapped while vuewm is restarting or asking is misplaced --
#           hence wm first, then files, then mosaic. Later windows land further down
#           and right: drag Mosaic back by its title bar, clear of the File Manager.
DISPLAY=:0
export DISPLAY
what=${1:?usage: refresh.sh wm|files|mosaic}
if [ "$what" = files ]; then
  for p in $(ps -e | awk '$4 == "vuefile" {print $1}'); do
    kill "$p"
    while kill -0 "$p" 2>/dev/null; do sleep 1; done
  done
  cd /
  HOME=/ PATH=/usr/vue/bin:$PATH nohup /usr/vue/bin/vuefile >/dev/null 2>&1 </dev/null &
fi
if [ "$what" = mosaic ]; then
  for p in $(ps -e | awk '$4 == "Mosaic-27b5" {print $1}'); do
    kill "$p"
    while kill -0 "$p" 2>/dev/null; do sleep 1; done
  done
  cd /
  WWW_HOME=http://www.hp.com/ghp/features/iridium/
  export WWW_HOME
  nohup /opt/mosaic/Mosaic-27b5 -geometry 640x700+22+0 http://www.hp.com/ghp/features/iridium/ >/dev/null 2>&1 &
fi
if [ "$what" = wm ]; then
  /opt/sharedprint/bin/wmrestart
fi
echo KH_REFRESH_OK
