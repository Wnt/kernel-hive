#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# Last: closes telnet, tidies, and shuts down. After this the only way in is the desktop.
nawk '/^telnet/{print "#" $0;next}{print}' /etc/inet/inetd.conf > /tmp/i && cat /tmp/i > /etc/inet/inetd.conf; egrep -v '^#|^$' /etc/inet/inetd.conf
pkill gaim-silmukka; pkill -x gaim; pkill netscape; sleep 1; rm -rf /.netscape/cache/* /.netscape/lock /tmp/[a-z]* /var/tmp/icq /core
echo 1 > /var/spool/lp/temp/.SEQF 2>/dev/null; ls /var/spool/lp/requests/* /var/spool/lp/tmp/* 2>/dev/null; > /var/adm/messages
sync; nohup sh -c "sleep 2; /usr/sbin/shutdown -y -g0 -i5" >/dev/null 2>&1 & sleep 1
