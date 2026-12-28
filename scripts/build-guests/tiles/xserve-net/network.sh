#!/bin/sh
# Root's, at every start and every minute (fi.kernelhive.retronet.plist): keeps the packet filter on and complete, and gives
# the card its second address. The rules and the switch live in the kernel, so a checkpoint brings them back with it.
K="/Library/Application Support/Kernel Hive"
if [ "$(/sbin/ipfw list 2>/dev/null | /usr/bin/grep -c -e '^0011[0-3] deny' -e '^65000 deny')" != 5 ]; then
  /sbin/ipfw -q -f flush
  /sbin/ipfw -q "$K/ipfw.rules"
fi
if ! /sbin/ip6fw list 2>/dev/null | /usr/bin/grep -q '^65000 deny'; then
  /sbin/ip6fw -q -f flush
  /sbin/ip6fw -q "$K/ip6fw.rules"
fi
# the server switches the filter off when its own Firewall service is off
for s in net.inet.ip.fw.enable net.inet6.ip6.fw.enable; do
  [ "$(/usr/sbin/sysctl -n $s)" = 1 ] || /usr/sbin/sysctl -w $s=1 >/dev/null
done
for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do
  /sbin/ifconfig en0 | /usr/bin/grep -q 'inet 192.168.10.2 ' && break
  sleep 5
done
# no second address without the filter
[ "$(/usr/sbin/sysctl -n net.inet.ip.fw.enable)" = 1 ] || exit 1
/sbin/ifconfig en0 | /usr/bin/grep -q 'inet 10.99.0.215 ' || /sbin/ifconfig en0 alias 10.99.0.215 netmask 255.255.255.0
/usr/sbin/netstat -rn -f inet | /usr/bin/grep -q '^default' && /sbin/route -n delete default >/dev/null 2>&1
exit 0
