#!/bin/ksh
# 6-seal.sh: LAST. No logins from other machines: inetd keeps only what the calendar (cmsd), ToolTalk and the front panel meter (rstatd) need; telnet goes too.
C=/etc/inet/inetd.conf
[ -f $C.orig ] || cp $C $C.orig
chmod u+w $C
nawk '/^#/ || NF==0 {print; next} /^rstatd|^100068|^100083/ {print; next} {print "#" $0}' $C.orig >/tmp/c
cat /tmp/c >$C
rm /tmp/c
grep -v '^#' $C
# no XDMCP: otherwise any machine of the retronet gets this one's login screen, and root has no password
[ -f /etc/dt/config/Xconfig ] || cp /usr/dt/config/Xconfig /etc/dt/config/Xconfig
chmod u+w /etc/dt/config/Xconfig
grep '^Dtlogin.requestPort' /etc/dt/config/Xconfig || echo 'Dtlogin.requestPort:	0' >>/etc/dt/config/Xconfig
rm -f /.sh_history /tmp/* /var/tmp/* /var/adm/messages.? /.hotjava/cookies /.hotjava/urlpool 2>/dev/null
rm -rf /.dt/sessions/current* /.dt/tmp/* /var/dt/tmp/*
dd if=/dev/zero of=/ZERO bs=65536 2>/dev/null
sync
rm -f /ZERO
sync
