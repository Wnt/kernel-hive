#!/bin/sh
# shellcheck disable=SC2006,SC2046,SC2086,SC3044 # Solaris 7: the Bourne shell of 1998, no $(...), no pgrep -a, no grep -E
# 2-printing.sh: hpm477 as the default printer. The guest's own LP filters make PostScript of text; netpr sends it by LPD (RFC 1179).
[ -f /etc/rc2.d/S80lp ] || mv /etc/rc2.d/xS80lp /etc/rc2.d/S80lp
/usr/lib/lpshut 2>/dev/null
sleep 2
/etc/init.d/lp start
sleep 4
lpadmin -x hpm477 2>/dev/null
lpadmin -p hpm477 -v /dev/null -m netstandard -o dest=10.99.0.50,protocol=bsd,timeout=600 -T PS -I postscript -D "HP Color LaserJet M477"
cd /etc/lp/fd || exit 1
for f in *.fd; do lpfilter -f $(basename $f .fd) -F /etc/lp/fd/$f; done
# Solaris 7's netstandard sends a banner page of its own before every job, and lpadmin has no switch for it: the queue's own copy of the script gets one word changed
F=/etc/lp/interfaces/hpm477
sed 's/^nobanner=no$/nobanner=yes/' $F >/tmp/i && cat /tmp/i >$F
rm /tmp/i
grep '^nobanner' $F
accept hpm477
enable hpm477
lpadmin -d hpm477
lp /etc/motd
echo 'hello from lpr' | lpr
sleep 15
lpstat -t
tail -20 /var/lp/logs/requests
tail -3 /var/mail/root
