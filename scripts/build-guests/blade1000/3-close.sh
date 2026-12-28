#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# Closes what other machines on the retronet could reach. Telnet is closed last (9-telnet.sh).
cd /etc/inet || exit 1; [ -f inetd.conf.orig ] || cp -p inetd.conf inetd.conf.orig
nawk '/^#/||/^$/{print;next} /in.telnetd|rpc.cmsd|cachefsd/{print;next} {print "#" $0}' inetd.conf.orig > /tmp/i && cat /tmp/i > inetd.conf; rm /tmp/i; egrep -v '^#|^$' inetd.conf
pkill -HUP -x inetd
cd /etc/rc2.d || exit 1; [ -f S73nfs.client ] && mv S73nfs.client xS73nfs.client; pkill lockd; pkill statd
grep requestPort /etc/dt/config/Xconfig /usr/dt/config/Xconfig; grep '^Dtlogin.requestPort' /etc/dt/config/Xconfig || echo 'Dtlogin.requestPort: 0' >> /etc/dt/config/Xconfig; tail -5 /etc/dt/config/Xconfig
sed 's/xhost + >/xhost +localhost >/' /.dt/sessions/sessionetc > /tmp/s && cat /tmp/s > /.dt/sessions/sessionetc; rm /tmp/s; grep xhost /.dt/sessions/sessionetc
grep syslogd /etc/init.d/syslog; sync
sed 's#/usr/sbin/syslogd >/dev/msglog#/usr/sbin/syslogd -t >/dev/msglog#' /etc/init.d/syslog > /tmp/s && cat /tmp/s > /etc/init.d/syslog; rm /tmp/s; grep syslogd /etc/init.d/syslog; sync
