#!/bin/sh
# retronet-bake.sh - the IN-GUEST half of putting indyr4400 on the retronet.
#
# Runs as root IN THE GUEST (IRIX 6.5's Bourne shell: no $(...)). It is the irix
# station's irix-net-retronet-bake.sh with this station's address, minus the
# Netscape profile, which here opens the machine's own web server and stays so.
# It only edits files: shut down and boot afterwards, on an emulator started with
# the station's MAC (docs/lab/retronet/STATION-indyr4400.md, "The golden").
# Idempotent. Lines stay under 200 characters: it is typed over a serial line.

# The machine's address IS its /etc/hosts entry (netif.options: if1addr=$HOSTNAME).
test -f /etc/hosts.preRN || cp /etc/hosts /etc/hosts.preRN
sed -e 's/^172\.31\.20\.2/10.99.0.46/' -e '/^172\.31\.20\.1[ 	]/d' /etc/hosts.preRN >/etc/hosts
echo '10.99.0.2	retronet-gw' >>/etc/hosts
echo 'netmask 0xffffff00' >/etc/config/ifconfig-1.options

# No default route, and nothing that could learn one from the shared bridge.
rm -f /etc/config/static-route.options
chkconfig routed off
# timed trades clock corrections with every other timed on the bridge.
chkconfig timed off

# The gateway answers every name with its own address.
echo 'nameserver 10.99.0.2' >/etc/resolv.conf
echo 'retrans 1000' >>/etc/resolv.conf
echo 'retry 1' >>/etc/resolv.conf

# Two outside pages join the local ones on Netscape's personal toolbar.
B=/usr/demos/.netscape/bookmarks.html
if grep search.retronet $B >/dev/null; then :; else
  sed '/SGI_apache/a\
        <DT><A HREF="http://www.sgi.com/" ADD_DATE="1797981566">www.sgi.com</A>\
        <DT><A HREF="http://search.retronet/" ADD_DATE="1797981566">Web Search</A>
' $B >/tmp/b.html
  cat /tmp/b.html >$B
  rm -f /tmp/b.html
fi

# shellcheck disable=SC2196 # IRIX grep has no -E
egrep -v '^#|^$|mcast' /etc/hosts
cat /etc/config/ifconfig-1.options /etc/resolv.conf
ls -l /etc/config/static-route.options
# shellcheck disable=SC2196
chkconfig | egrep 'network|routed|timed'
grep HREF $B
