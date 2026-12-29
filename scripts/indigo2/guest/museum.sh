#!/bin/sh
# museum.sh: the Indigo2's place on the retronet. Run as root in the guest, from this directory,
# after ../jpeg, ../mosaic and ../micq are built. account.sh (not in the repo) holds UIN and PASS.
# shellcheck source=/dev/null
. ./account.sh
ADDR=10.99.0.216

# names and addresses: a fixed address, the museum's gateway for DNS, and no way out
cat >/etc/hosts <<F
127.0.0.1	localhost
$ADDR	indigo2.retronet indigo2
10.99.0.2	gateway.retronet gateway
10.99.0.50	hpm477.retronet hpm477
224.0.0.1	all-systems.mcast.net
F
echo indigo2 >/etc/sys_id
cat >/usr/etc/resolv.conf <<F
domain retronet
nameserver 10.99.0.2
hostresorder local bind
F
echo 'netmask 255.255.255.0' >/etc/config/ifconfig-1.options

# services: nothing that lets another machine log in or mount
I=/usr/etc/inetd.conf
[ -f $I.dist ] || cp $I $I.dist
# shellcheck disable=SC2196 # IRIX 4 has no grep -E
egrep '^(time|daytime|echo|discard|sgi_fam|sgi_toolkitbus|sgi_snoopd)' $I.dist >$I
for s in routed gated named rwhod timed timeslave snmpd nfs lockd automount yp ypserv netls llb glb mrouted rtnetd; do
  [ -f /etc/config/$s ] && /etc/chkconfig $s off
done
rm -f /etc/rc2.d/S50mail

# the year: IRIX 4 reads the clock chip's year thirty years late, and the station is in 1993
cat >/etc/rc2.d/S01year <<'F'
#!/bin/sh
/bin/date `/bin/date +%m%d%H%M`93
F
chmod 755 /etc/rc2.d/S01year

# the print room: lpr's default printer
mkdir /usr/spool/lpd/hpm477 2>/dev/null
chown root /usr/spool/lpd/hpm477
chgrp lp /usr/spool/lpd/hpm477
chmod 775 /usr/spool/lpd/hpm477
[ -f /etc/printcap.dist ] || cp /etc/printcap /etc/printcap.dist
cat >/etc/printcap <<'F'
# the HP in the museum's print room
lp|hpm477|HP LaserJet in the print room:\
	:lp=:rm=hpm477:rp=hpm477:sd=/usr/spool/lpd/hpm477:mx#0:lf=/usr/adm/lpd-errs:
F

# NCSA Mosaic and mICQ (a running program's file cannot be written over)
rm -f /usr/bin/X11/Mosaic /usr/local/bin/micq
cp ../mosaic/src/Mosaic /usr/bin/X11/Mosaic
strip /usr/bin/X11/Mosaic
chmod 755 /usr/bin/X11/Mosaic
{
  cat Mosaic.ad
  cat <<'F'

Mosaic*homeDocument:	http://www.sgi.com/Products/hardware/Indigo2/products/
Mosaic*printCommand:	/usr/bsd/lpr
Mosaic*autoPlaceWindows:	False
F
} >/usr/lib/X11/app-defaults/Mosaic
[ -d /usr/local ] || mkdir /usr/local
[ -d /usr/local/bin ] || mkdir /usr/local/bin
cp ../micq/micq /usr/local/bin/micq
strip /usr/local/bin/micq
cp icq-session icq-window /usr/local/bin
chmod 755 /usr/local/bin/*

# the demos account: mICQ's settings, the ICQ window, Mosaic, ICQ and the sounds in the Toolchest
D=/usr/demos
cat >$D/.micqrc <<F
UIN $UIN
Password $PASS
Server 10.99.0.2
Port 4000
Status 0
Auto_away 0
No_Color
No_Log
Contacts
10000 HiveBot
F
chmod 600 $D/.micqrc
[ -f $D/.xsession.dist ] || cp $D/.xsession $D/.xsession.dist
[ -f $D/.chestrc.dist ] || cp $D/.chestrc $D/.chestrc.dist
awk '/^\/usr\/bin\/X11\/xhost \+/ { print "/usr/bin/X11/xhost +localhost"; print "/usr/bin/X11/xhost +indigo2"; next }
/^exec .*reaper/ { print "/usr/local/bin/icq-window &"; print "" }
{ print }' $D/.xsession.dist >$D/.xsession
# (the menu of sounds names five files that are on no disc: aiff.menu names the ones that are here)
nawk '/^Menu AiffMenu/ { while ((getline l < "aiff.menu") > 0) print l; skip = 1 }
$0 == "" { skip = 0 }
skip == 1 { next }
/^Menu System/ { while ((getline l < "internet.menu") > 0) print l; print "" }
{ print }
/"Tools".*f.menu Tools/ { print "     no-label           f.separator"; print "    \"Internet\"          f.menu Internet" }' $D/.chestrc.dist >$D/.chestrc
chmod 755 $D/.xsession
echo '4DWm*interactivePlacement: false' >/tmp/i
grep interactivePlacement $D/.Xdefaults_1280 || cat /tmp/i >>$D/.Xdefaults_1280
chown demos $D/.micqrc $D/.xsession $D/.chestrc
# the sources stay for visitors, without passwords and object files
rm -f account.sh /tmp/i
rm -f ../jpeg/*.o ../mosaic/*/*.o ../mosaic/src/Mosaic ../micq/*.o ../micq/micq ../mosaic/m.log ../micq/m.log ../jpeg/?.log
chown -R guest ..
sync
echo MUSEUM READY
