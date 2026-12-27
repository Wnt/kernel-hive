#!/bin/sh
# p5550q, in the guest as root: the museum network's address, no way in for other machines.
# docs/lab/retronet/STATION-p5550q.md
PATH=/usr/bin:/usr/sbin:/usr/dt/bin:/usr/bin/X11
export PATH
chdev -l inet0 -a delroute=net,-hopcount,0,,0,10.0.2.2
chdev -l en0 -a netaddr=10.99.0.208 -a netmask=255.255.255.0 -a state=up
printf 'nameserver\t10.99.0.2\ndomain\tretronet\n' >/etc/resolv.conf
echo 'hosts = local, bind' >>/etc/netsvc.conf
sed -e '/qemuhost/d' -e 's/^10\.0\.2\.15.*/10.99.0.208	p550q/' /etc/hosts >/tmp/h && cat /tmp/h >/etc/hosts
echo '10.99.0.50	hpm477' >>/etc/hosts
rm -f /tmp/h
# desktop RPC services stay (Calendar, ToolTalk); logins and the rest stay off
cp /etc/inetd.conf /etc/inetd.conf.orig
sed 's/^\([a-z]\)/#\1/; s/^#\(cmsd\)/\1/; s/^#\(ttdbserver\)/\1/' /etc/inetd.conf.orig >/etc/inetd.conf
refresh -s inetd
# XDMCP off, syslog not from the net
mkdir -p /etc/dt/config
cp /usr/dt/config/Xconfig /etc/dt/config/Xconfig
echo 'Dtlogin.requestPort:	0' >>/etc/dt/config/Xconfig
# shellcheck disable=SC2016 # the text of rc.tcpip
sed 's@^start /usr/sbin/syslogd "$src_running"$@start /usr/sbin/syslogd "$src_running" "-r"@' /etc/rc.tcpip >/tmp/r && cat /tmp/r >/etc/rc.tcpip
rm /tmp/r
grep syslogd /etc/rc.tcpip
# packet filter: from the net only answers, DNS answers and ping
mkdev -c ipsec -t 4
lsdev -Cc ipsec
N="-s 0.0.0.0 -m 0.0.0.0 -d 0.0.0.0 -M 0.0.0.0 -g N -r B -l N -f Y -i en0 -w I"
# shellcheck disable=SC2086 # $N is a list of options
{
  genfilt -v 4 -a P $N -c tcp/ack -o any -p 0 -O any -P 0
  # a reset that answers a dead connection has no ACK flag: web, ICQ and printer get a rule each
  for r in 10.99.0.2:80 10.99.0.2:5190 10.99.0.50:515; do
    genfilt -v 4 -a P -s ${r%:*} -m 255.255.255.255 -d 0.0.0.0 -M 0.0.0.0 -g N -r B -l N -f Y -i en0 -w I -c tcp -o eq -p ${r#*:} -O gt -P 1023
  done
  genfilt -v 4 -a P -s 10.99.0.2 -m 255.255.255.255 -d 0.0.0.0 -M 0.0.0.0 -g N -r B -l N -f Y -i en0 -w I -c udp -o eq -p 53 -O any -P 0
  genfilt -v 4 -a P $N -c icmp -o any -p 0 -O any -P 0
  genfilt -v 4 -a D $N -c all -o any -p 0 -O any -P 0
}
mkfilt -v 4 -u
lsfilt -v 4 -O
