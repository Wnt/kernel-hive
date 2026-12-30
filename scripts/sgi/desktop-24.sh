#!/bin/sh
# desktop-24.sh, in the guest (octane, fuel) as root: safe to run again. It needs a new X server: killall Xsgi, then log in.
# The X server's default visual had 256 colours for everybody. Gaim, the desktop and the background used them all, and
# xpdf's toolbar came out white on white ("Cannot allocate colormap entry"). Now 24 bits, as on the Onyx2.
F=/var/X11/xdm/Xservers
grep "depth 24" $F >/dev/null || perl -pi -e 's/ -c -pseudomap/ -c -class TrueColor -depth 24 -pseudomap/' $F
grep "^:0" $F
