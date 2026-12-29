#!/bin/sh
# In-guest: sh /mnt/apply-x.sh   (xconf CD mounted on /mnt)
set -e
cp /mnt/XF86Config /usr/X11R6/lib/X11/XF86Config
ln -sf /usr/X11R6/bin/XF86_SVGA /usr/X11R6/bin/X
cp /mnt/kh-xsession /etc/kh-xsession && chmod 755 /etc/kh-xsession
# twm places a new window by a click with the X server grabbed, and the museum's
# pointer (an X client) cannot answer a grab: the desktop froze on `xcalc &`.
(
  echo RandomPlacement
  echo NoGrabServer
  cat /usr/X11R6/lib/X11/twm/system.twmrc
) >/root/.twmrc
echo 'inet 10.0.2.15 netmask 255.255.255.0' >/etc/ifconfig.ne2
# NOTE: superseded by apply-rn.sh on the retronet station — the SLIRP netdev now
# runs with restrict=on, so 10.0.2.2 is not a gateway; /etc/mygate is 10.99.0.2.
echo 10.0.2.2 >/etc/mygate
echo netbsd14 >/etc/myname
# resolver: X's host-access check does gethostbyaddr on every TCP client; with no
# resolv.conf the lookup times out (~75 s) and the x11warp handshake is reset.
echo 'hosts: files' >/etc/nsswitch.conf
# NOTE: superseded by apply-rn.sh — the resolver is the retronet's 10.99.0.2.
echo 'nameserver 10.0.2.3' >/etc/resolv.conf
grep slirphost /etc/hosts >/dev/null || echo '10.0.2.2 slirphost' >>/etc/hosts
grep kh-xsession /etc/rc.local >/dev/null || echo '(cd / && /usr/X11R6/bin/xinit /etc/kh-xsession -- /usr/X11R6/bin/X > /var/log/xinit.log 2>&1) &' >>/etc/rc.local
ls -l /usr/X11R6/bin/X /usr/X11R6/bin/ctwm /usr/X11R6/bin/twm 2>&1
sync
echo APPLY-X-DONE
# no getty on ttyE0: X reads its keyboard there, and a getty takes some of the scancodes
sed '/^ttyE0/s/on secure/off secure/' /etc/ttys >/etc/ttys.new && cat /etc/ttys.new >/etc/ttys
rm -f /etc/ttys.new
