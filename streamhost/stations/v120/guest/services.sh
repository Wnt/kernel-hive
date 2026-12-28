#!/bin/sh
# shellcheck disable=SC2006,SC2196 # Solaris 9: its Bourne shell has no $() and its /usr/bin/grep no -E
# 4 of 4: close what lets others in. The desktop keeps ttdbserverd, cmsd, rstatd and the font server.
f=/etc/inet/inetd.conf
cp $f /tmp/i
egrep '^#|^100083/|^100068/|^rstatd/|^fs[ 	]' /tmp/i >/tmp/j
cat /tmp/j >$f
egrep -v '^#' $f
for n in rc2.d/S47pppd rc2.d/S70uucp rc2.d/S73nfs.client rc3.d/S89sshd rc3.d/S76snmpdx rc3.d/S77dmi rc2.d/S90wbem; do
  d=$(dirname $n)
  b=$(basename $n)
  case $b in S90wbem | S73nfs.client) ;; *) [ -f /etc/$n ] && mv "/etc/$n" "/etc/$d/x$b" ;; esac
done
for x in in.routed in.rdisc; do [ -f /usr/sbin/$x ] && mv /usr/sbin/$x /usr/sbin/$x.off; done
# S98lemugfx copies Xservers.m64 over Xservers at every boot: change both
for g in /etc/dt/config/Xservers*; do grep nolisten "$g" || { sed 's/-nobanner/-nobanner -nolisten tcp/' "$g" >/tmp/x && cat /tmp/x >"$g"; }; done
echo 'Dtlogin.requestPort: 0' >>/etc/dt/config/Xconfig
egrep -v '^#|^$' /etc/default/login | head
