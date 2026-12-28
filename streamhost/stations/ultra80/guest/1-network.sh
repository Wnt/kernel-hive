#!/bin/sh
# shellcheck disable=SC2006,SC2009 # Solaris 7: the Bourne shell of 1998, no $(...), no pgrep -a, no grep -E
# 1-network.sh: ultra80 on the retronet, fixed address, no default route
rm -f /etc/dhcp.hme0 /etc/defaultrouter
echo ultra80 >/etc/hostname.hme0
touch /etc/notrouter
cat >/etc/inet/hosts <<'X'
127.0.0.1	localhost
10.99.0.205	ultra80	loghost
10.99.0.2	search.retronet
10.99.0.50	hpm477
X
grep '^10.99.0.0' /etc/inet/netmasks >/dev/null || {
  chmod u+w /etc/inet/netmasks
  echo '10.99.0.0	255.255.255.0' >>/etc/inet/netmasks
}
echo 'nameserver 10.99.0.2' >/etc/resolv.conf
sed 's/^hosts:.*/hosts:      files dns/' /etc/nsswitch.conf >/tmp/ns && cat /tmp/ns >/etc/nsswitch.conf
rm /tmp/ns
grep '^hosts' /etc/nsswitch.conf
ifconfig hme0 plumb 2>/dev/null
ifconfig hme0 10.99.0.205 netmask 255.255.255.0 broadcast + up
ifconfig -a
netstat -rn
ping 10.99.0.2 5
ping 10.99.0.50 5
nslookup www.sun.com | tail -3
# Netscape needs nscd: without it the name lookup runs inside Netscape, whose own select() never sees the answer, and the browser hangs
[ -f /etc/rc2.d/S76nscd ] || mv /etc/rc2.d/xS76nscd /etc/rc2.d/S76nscd
/etc/init.d/nscd start
ps -ef | grep nscd | grep -v grep
# Without a default route Solaris starts in.routed, which would learn one from any neighbour; /etc/notrouter does not stop it
for f in in.routed in.rdisc; do [ -f /usr/sbin/$f ] && {
  mv /usr/sbin/$f /usr/sbin/$f.off
  pkill $f
}; done
