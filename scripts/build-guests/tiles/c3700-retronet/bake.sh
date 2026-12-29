#!/usr/bin/sh
# Runs as root IN the c3700 guest, from the CD that mkiso.sh makes: retronet address, printer,
# Mozilla, Gaim, and a packet filter. Safe to run again. docs/lab/retronet/STATION-c3700.md
PATH=/usr/bin:/usr/sbin:/sbin:/usr/contrib/bin
export PATH
C=${1:-/cdk}
umask 022
put() { cat "$1" >"$2" && chmod "$3" "$2"; }

# --- address: static, no default route, names from the file first (the retronet's DNS answers every name)
sed -e 's/^IP_ADDRESS\[0\]=.*/IP_ADDRESS[0]=10.99.0.209/' -e 's/^ROUTE_DESTINATION\[0\]=.*/ROUTE_DESTINATION[0]=""/' \
  -e 's/^ROUTE_GATEWAY\[0\]=.*/ROUTE_GATEWAY[0]=""/' -e 's/^ROUTE_COUNT\[0\]=.*/ROUTE_COUNT[0]=""/' /etc/rc.config.d/netconf >/tmp/n
cat /tmp/n >/etc/rc.config.d/netconf
sed -e '/[ 	]c3700/d' -e '/[ 	]hpm477/d' /etc/hosts >/tmp/n
printf '10.99.0.209\tc3700\n10.99.0.50\thpm477\n' >>/tmp/n
cat /tmp/n >/etc/hosts
printf 'domain retronet\nnameserver 10.99.0.2\n' >/etc/resolv.conf
printf 'hosts: files [NOTFOUND=continue] dns\nipnodes: files [NOTFOUND=continue] dns\n' >/etc/nsswitch.conf
chmod 644 /etc/resolv.conf /etc/nsswitch.conf

# --- nobody logs in from the network: no telnet, ftp, r-commands or ssh, and a filter over the rest
sed -e '/^rpc .*\/usr\/dt\/bin\//b' -e '/^dtspc/b' -e 's/^[a-z]/#&/' /etc/inetd.conf >/tmp/n
cat /tmp/n >/etc/inetd.conf
sed 's/^SSHD_START=.*/SSHD_START=0/' /etc/rc.config.d/sshd >/tmp/n
cat /tmp/n >/etc/rc.config.d/sshd
put "$C/ipf.con" /etc/opt/ipf/ipf.conf 644

# --- printer: HP-UX's own lp, one queue, the system default
mkdir -p /usr/local/bin
put "$C/hpsend.pl" /usr/local/bin/hpsend 755
[ -f /sbin/rc2.d/xS720lp ] && mv /sbin/rc2.d/xS720lp /sbin/rc2.d/S720lp
lpshut >/dev/null 2>&1
lpadmin -xhpm477 >/dev/null 2>&1
put "$C/hpm477.lp" /tmp/hpm477 755
lpadmin -phpm477 -v/dev/null -i/tmp/hpm477 && lpadmin -dhpm477
rm /tmp/hpm477
lpsched
accept hpm477
/usr/bin/enable hpm477

# --- browser and start page
put "$C/zzlocal.js" /opt/mozilla/defaults/pref/zz-local.js 644
put "$C/index.htm" /opt/hpws/apache/htdocs/index.html 644
for f in /.mozilla/default/*.slt/bookmarks.html; do
  perl -0pi -e 's#(PERSONAL_TOOLBAR_FOLDER="true"[^\n]*\n\s*<DL><p>\n).*?(\n\s*</DL><p>)#$1        <DT><A HREF="http://search.retronet/">Search</A>\n        <DT><A HREF="http://www.hp.com/">Hewlett-Packard</A>\n        <DT><A HREF="http://c3700/">This machine</A>$2#s' "$f"
done

# --- messenger
# HP-UX neither writes over nor removes a program that runs
for p in $(ps -e | awk '$NF == "gaim" || $NF == "cmaphold" { print $1 }'); do kill -9 "$p"; done
sleep 1
put "$C/gaim.bin" /usr/local/bin/gaim 755
# Gaim saves the privacy mode of the server's list, 4 (block some). At the next sign-in it then sends an empty
# block list, and the gateway hides everybody, HiveBot too. So it always saves 1 (allow all).
perl -0777 -pi -e 's/\0m %d\n\0/\0m 1\n\0\0/' /usr/local/bin/gaim
put "$C/cmaphold" /usr/local/bin/cmaphold 755
put "$C/kbdelay" /usr/local/bin/kbdelay 755
rm -rf /.gaim
put "$C/gaimrc" /.gaimrc 600
put "$C/gtkrc" /.gtkrc 644
A=/etc/dt/appconfig
for i in l m; do put "$C/khgaim.xpm" $A/icons/C/KhGaim.$i.pm 644; done
for x in dt fp; do
  grep -q Gaim $A/types/C/local.$x || cat "$C/gaim.$x" >>$A/types/C/local.$x
done
put "$C/session.etc" /.dt/sessions/sessionetc 755
rm -f /tmp/n
lpstat -t
