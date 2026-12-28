#!/bin/ksh
# 2-quiet.sh: no power manager (it blanks the screen and shuts the machine down at night), no servers nobody can reach
cd /etc/rc2.d || exit 1
for f in S85power S88sendmail S73nfs.client S72autoinstall S74xntpd S70uucp S73cachefs.daemon S80spc S89bdconfig S91leoconfig S92rtvc-config; do [ -f $f ] && mv $f x$f; done
cd /etc/rc3.d || exit 1
for f in S15nfs.server S76snmpdx S77dmi; do [ -f $f ] && mv $f x$f; done
# no volume manager: the CD drive is empty, and /vol holds up every shutdown
[ -f /etc/rc2.d/S92volmgt ] && mv /etc/rc2.d/S92volmgt /etc/rc2.d/xS92volmgt
