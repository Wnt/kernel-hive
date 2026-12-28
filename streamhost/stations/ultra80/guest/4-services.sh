#!/bin/sh
# 4-services.sh: LAST. No logins from other machines: inetd keeps only what the CDE calendar (cmsd) and the front panel performance meter (rstatd) need; no NFS client daemons; telnet goes too.
C=/etc/inet/inetd.conf
[ -f $C.orig ] || cp $C $C.orig
nawk '/^#/ || NF==0 {print; next} /^rstatd|^100068/ {print; next} {print "#" $0}' $C.orig >/tmp/c
cat /tmp/c >$C
rm /tmp/c
grep -v '^#' $C
[ -f /etc/rc2.d/S73nfs.client ] && mv /etc/rc2.d/S73nfs.client /etc/rc2.d/xS73nfs.client
sync
# no XDMCP: otherwise any machine of the retronet gets this one's login screen, and root has no password
mkdir -p /etc/dt/config
[ -f /etc/dt/config/Xconfig ] || cp /usr/dt/config/Xconfig /etc/dt/config/Xconfig
chmod u+w /etc/dt/config/Xconfig
grep '^Dtlogin.requestPort' /etc/dt/config/Xconfig || echo 'Dtlogin.requestPort:	0' >>/etc/dt/config/Xconfig
sync
