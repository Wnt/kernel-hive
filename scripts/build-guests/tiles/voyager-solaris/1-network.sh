#!/bin/ksh
# 1-network.sh: voyager on the retronet, fixed address, no default route. Run as root.
rm -f /etc/defaultrouter /etc/dhcp.le0
echo voyager >/etc/hostname.le0
echo voyager >/etc/nodename
touch /etc/notrouter
cat >/etc/inet/hosts <<'X'
127.0.0.1	localhost
10.99.0.218	voyager	loghost
10.99.0.2	search.retronet
10.99.0.50	hpm477
X
chmod u+w /etc/inet/netmasks
grep '^10.99.0.0' /etc/inet/netmasks >/dev/null || echo '10.99.0.0	255.255.255.0' >>/etc/inet/netmasks
echo 'nameserver 10.99.0.2' >/etc/resolv.conf
sed 's/^hosts:.*/hosts:      files dns/' /etc/nsswitch.conf >/tmp/ns && cat /tmp/ns >/etc/nsswitch.conf
rm /tmp/ns
grep '^hosts' /etc/nsswitch.conf
# without a default route Solaris starts in.routed, which would learn one from any neighbour; /etc/notrouter does not stop it
for f in in.routed in.rdisc; do [ -f /usr/sbin/$f ] && {
  mv /usr/sbin/$f /usr/sbin/$f.off
  /usr/bin/pkill $f
}; done
grep '^CONSOLE' /etc/default/login
sed 's/^CONSOLE=/#CONSOLE=/' /etc/default/login >/tmp/l
cat /tmp/l >/etc/default/login
rm /tmp/l
