#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# blade1000 on the retronet: fixed address, DNS from the gateway, no default route (after ultra80's script)
rm -f /etc/dhcp.hme0 /etc/defaultrouter; echo blade1000 > /etc/hostname.hme0; touch /etc/notrouter
rm -f /etc/inet/hosts.new; cat > /etc/inet/hosts <<'H'
127.0.0.1	localhost
10.99.0.207	blade1000	loghost
10.99.0.50	hpm477
H
chmod u+w /etc/inet/netmasks; grep '^10.99.0.0' /etc/inet/netmasks >/dev/null || echo '10.99.0.0	255.255.255.0' >> /etc/inet/netmasks
echo 'nameserver 10.99.0.2' > /etc/resolv.conf
sed 's/^hosts:.*/hosts:      files dns/' /etc/nsswitch.conf > /tmp/ns && cat /tmp/ns > /etc/nsswitch.conf; rm /tmp/ns
ifconfig hme0 inet 10.99.0.207 netmask 255.255.255.0 broadcast + up; ifconfig -a; netstat -rn; grep '^hosts' /etc/nsswitch.conf
ping 10.99.0.2 5; ping 10.99.0.50 5; nslookup search.retronet | tail -3; ls /etc/hostname*; date
cd /etc/rc2.d || exit 1; [ -f xS76nscd ] && mv xS76nscd S76nscd; /etc/init.d/nscd start # Netscape hangs in name lookups without nscd (seen on ultra80)
# without a default route Solaris starts in.routed, which would learn routes from any other machine
for f in in.routed in.rdisc; do [ -f /usr/sbin/$f ] && mv /usr/sbin/$f /usr/sbin/$f.off; done; pkill in.routed
