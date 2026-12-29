#!/bin/sh
# Run as root in the guest with network.sh, the rules and the launchd item of ../xserve-net beside it: the packet filter and the
# second address of the card. "sh filter.sh build" leaves ssh open to the bench's 192.168.10.1; lock.sh runs it again without.
S=$(cd "$(dirname "$0")" && pwd)
# the script and its rules
K=/usr/libexec/kernel-hive
O="/Library/Application Support/Kernel Hive"
mkdir -p "$K"
sed "s/10\.99\.0\.215/10.99.0.8/g; s|$O|$K|" "$S/network.sh" >"$K/network.sh"
cp "$S/ip6fw.rules" "$K/"
{
  cat "$S/ipfw.rules"
  [ "$1" = build ] && printf 'add 50 allow tcp from 192.168.10.1 to any dst-port 22\nadd 51 allow tcp from any 22 to 192.168.10.1\n'
} >"$K/ipfw.rules"
cp "$K/ipfw.rules" /etc/ipfilter/ipfw.conf.apple
cp "$K/ip6fw.rules" /etc/ipfilter/ip6fw.conf.apple
# the switch that /etc/rc.server looks for: without it the rules are listed and do nothing
touch /etc/ipfilter/ipfwstate-on /etc/ipfilter/ip6fwstate-on
sed "s|$O|$K|" "$S/fi.kernelhive.retronet.plist" >/Library/LaunchDaemons/fi.kernelhive.retronet.plist
rm -f "$O/network.sh" "$O"/*.rules
chown -R root:wheel "$K" /Library/LaunchDaemons/fi.kernelhive.retronet.plist
chmod 755 "$K"
chmod 700 "$K/network.sh"
chmod 644 "$K"/*.rules /etc/ipfilter/*.conf.apple /Library/LaunchDaemons/fi.kernelhive.retronet.plist
/sbin/ipfw -q -f flush
sh "$K/network.sh"
/sbin/ipfw list
/sbin/ifconfig en0 | grep inet
