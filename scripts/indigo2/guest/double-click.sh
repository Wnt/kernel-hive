#!/bin/sh
# double-click.sh, in the guest (IRIX 4) as root: 900 ms between the clicks of a double click; Xt's own limit is 200
F=/usr/demos/.Xdefaults_1280
DISPLAY=localhost:0
export DISPLAY
grep multiClickTime $F >/dev/null || echo '*multiClickTime: 900' >>$F
echo '*multiClickTime: 900' | /usr/bin/X11/xrdb -merge
/usr/bin/X11/xrdb -query </dev/null | grep multiClick
