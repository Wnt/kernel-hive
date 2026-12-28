#!/bin/sh
# In the guest, as root, 1 of 4: static retronet address, name service, printer hpm477.
N=sunfire; IP=10.99.0.204
rm -f /etc/dhcp.hme0 /etc/defaultrouter; echo $N > /etc/hostname.hme0; echo $N > /etc/nodename; touch /etc/notrouter
printf '127.0.0.1\tlocalhost\n%s\t%s\tloghost\n10.99.0.50\thpm477\n' $IP $N > /etc/inet/hosts
grep '^10.99' /etc/inet/netmasks || { chmod u+w /etc/inet/netmasks; echo '10.99.0.0 255.255.255.0' >> /etc/inet/netmasks; }
echo 'nameserver 10.99.0.2' > /etc/resolv.conf
sed 's/^hosts:.*/hosts:      files dns/;s/^ipnodes:.*/ipnodes:    files dns/' /etc/nsswitch.conf > /tmp/n && cat /tmp/n > /etc/nsswitch.conf
# printer: raw 9100 through netstandard; the LP filters turn text into PostScript
[ -f /etc/rc2.d/xS80lp ] && mv /etc/rc2.d/xS80lp /etc/rc2.d/S80lp
/etc/init.d/lp start; sleep 4; lpstat -r
lpadmin -p hpm477 -v /dev/null -m netstandard -o dest=10.99.0.50:9100 -o protocol=tcp -o banner=never -o timeout=600 -T PS -I postscript -D "HP Color LaserJet Pro MFP M477fdw"
/usr/sbin/accept hpm477; /usr/bin/enable hpm477; lpadmin -d hpm477; lpstat -t; ls /etc/lp/filter.table; lpfilter -f all -l | grep -c 'Input types'
cd /etc/lp/fd && for f in a2ps catv download dpost postdaisy postdmd postio postior postmd postpages postplot postprint postreverse posttek pr; do [ -f $f.fd ] && lpfilter -f $f -F /etc/lp/fd/$f.fd; done
