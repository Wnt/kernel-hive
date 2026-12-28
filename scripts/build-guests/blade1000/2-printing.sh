#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# The LP service had been taken out of the start (xS80lp)
cd /etc/rc2.d || exit 1; ls | egrep 'lp|^x'; [ -f xS80lp ] && mv xS80lp S80lp; [ -f S80lp ] || ln /etc/init.d/lp S80lp; /etc/init.d/lp start; sleep 3
# hpm477 as the default printer (ultra80's recipe): the guest's own LP filters make PostScript, netpr sends it by LPD
/usr/sbin/lpadmin -p hpm477 -v /dev/null -m netstandard -o dest=10.99.0.50 -o protocol=bsd -o banner=never -o timeout=600 -T PS -I postscript -D "HP Color LaserJet M477"
cd /etc/lp/fd || exit 1; for f in *.fd; do n=`basename $f .fd`; /usr/sbin/lpfilter -f $n -F /etc/lp/fd/$f; done
/usr/sbin/accept hpm477; /usr/bin/enable hpm477; /usr/sbin/lpadmin -d hpm477; lpstat -t
lp /export/home/docs/welcome.txt; sleep 25; lpstat -o; lpstat -p
