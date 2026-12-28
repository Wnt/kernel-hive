#!/bin/ksh
# 3-printer.sh: hpm477 as the default printer. LP's own filters make PostScript of text; netpr sends it by LPD (RFC 1179).
[ -f /etc/rc2.d/S80lp ] || mv /etc/rc2.d/xS80lp /etc/rc2.d/S80lp
ls /usr/lib/lp/model /usr/lib/lp/bin
lpadmin -x hpm477 2>/dev/null
lpadmin -p hpm477 -v /dev/null -m netstandard -o dest=10.99.0.50,protocol=bsd,timeout=600 -T PS -I postscript -D "HP Color LaserJet M477"
cd /etc/lp/fd || exit 1
for f in *.fd; do lpfilter -f "$(basename "$f" .fd)" -F "/etc/lp/fd/$f"; done
F=/etc/lp/interfaces/hpm477
sed 's/^nobanner=no$/nobanner=yes/' $F >/tmp/i && cat /tmp/i >$F
rm /tmp/i
grep '^nobanner' $F
accept hpm477
enable hpm477
lpadmin -d hpm477
lp /etc/motd
sleep 12
lpstat -t
tail -3 /var/mail/root
