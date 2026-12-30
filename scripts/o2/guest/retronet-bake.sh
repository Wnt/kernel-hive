#!/bin/sh
# retronet-bake.sh - runs IN THE GUEST as root, once, after guest-setup-2.sh:
# the O2 station on the retronet. Static address, no default route, the
# museum's web in Mozilla, hpm477 as the default printer, and none of the
# network services a visitor does not need. It only edits files; boot afterwards.
# IRIX 6.5's Bourne shell: no $(...). Idempotent.
IP=10.99.0.201

# The address of the machine IS its /etc/hosts entry (netif.options: $HOSTNAME).
cat >/etc/hosts <<EOF
127.0.0.1	localhost
$IP	o2
10.99.0.2	retronet-gw search.retronet
10.99.0.50	hpm477
EOF
echo 'netmask 0xffffff00' >/etc/config/ifconfig-1.options
rm -f /etc/config/static-route.options
for i in routed timed autoconfig_ipaddress proclaim_relayagent; do chkconfig -f $i off; done
chkconfig network on

# The gateway answers every name with its own address.
cat >/etc/resolv.conf <<'EOF'
nameserver 10.99.0.2
retrans 1000
retry 1
EOF
test -f /etc/nsswitch.conf.preRN || cp /etc/nsswitch.conf /etc/nsswitch.conf.preRN
sed 's/^hosts(*.*:.*/hosts:			files dns/' /etc/nsswitch.conf.preRN >/etc/nsswitch.conf

# Of inetd's services only the file monitor stays: the desktop needs it.
test -f /etc/inetd.conf.preRN || cp /etc/inetd.conf /etc/inetd.conf.preRN
grep '^sgi_fam/' /etc/inetd.conf.preRN >/etc/inetd.conf
# No XDMCP.
X=/var/X11/xdm/xdm-config
grep requestPort $X >/dev/null || echo 'DisplayManager.requestPort:		0' >>$X

# Mozilla for every account: the museum's search page, no first-run pages, no
# updates, no old connection kept. Mozilla reads these files backwards by name,
# so aa- is the last word.
cat >/var/netscape/mozilla/defaults/pref/aa-museum.js <<'EOF'
pref("browser.startup.page", 1);
// The address of a file with the setting in it: a plain address here gives an empty page.
pref("browser.startup.homepage", "data:text/plain,browser.startup.homepage=http://www.sgi.com/");
pref("browser.startup.homepage_override.1", false);
pref("browser.startup.homepage_override.mstone", "ignore");
pref("startup.homepage_override_url", "");
pref("startup.homepage_welcome_url", "");
pref("browser.shell.checkDefaultBrowser", false);
pref("update_notifications.enabled", false);
pref("network.proxy.type", 0);
pref("network.http.keep-alive", false);
pref("network.dns.disableIPv6", true);
pref("security.warn_entering_secure", false);
pref("security.warn_leaving_secure", false);
pref("security.warn_submit_insecure", false);
pref("security.warn_viewing_mixed", false);
pref("browser.cache.disk.capacity", 8192);
pref("print.printer_list", "hpm477");
pref("print.print_command", "lpr ${MOZ_PRINTER_NAME:+'-P'}${MOZ_PRINTER_NAME}");
EOF

# A new profile starts with a window that fits the screen, and with bookmarks
# that exist in the museum's web.
D=/var/netscape/mozilla/defaults/profile
for d in "$D" "$D"/US; do
  test -d "$d" || continue
  test ! -f "$d"/localstore.rdf || grep main-window "$d"/localstore.rdf >/dev/null ||
    { sed -e '/<NC:persist .*navigator.xul#sidebar-splitter/a\
    <NC:persist resource="chrome://navigator/content/navigator.xul#main-window"/>
' -e 's,^</RDF:RDF>,  <RDF:Description about="chrome://navigator/content/navigator.xul#main-window" screenX="150" screenY="40" width="900" height="800" sizemode="normal" />\
</RDF:RDF>,' "$d"/localstore.rdf >/tmp/ls.rdf && cat /tmp/ls.rdf >"$d"/localstore.rdf; }
  cat >"$d"/bookmarks.html <<'EOF'
<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><H3 PERSONAL_TOOLBAR_FOLDER="true">Personal Toolbar Folder</H3>
    <DL><p>
        <DT><A HREF="http://search.retronet/">Web Search</A>
        <DT><A HREF="http://www.sgi.com/">Silicon Graphics</A>
    </DL><p>
</DL><p>
EOF
done
rm -rf /tmp/ls.rdf /usr/demos/.mozilla

# One Mozilla at a time: a second start would ask for another profile.
mkdir -p /usr/local/bin
# The xremote client needs Mozilla's libraries; without them a second window asked
# for a profile. The lock is one left by a Mozilla that was killed.
cat >/usr/local/bin/web <<'EOF'
#!/bin/sh
# web [url] : a new window in the running Mozilla, or a new Mozilla.
u=${1:-http://www.sgi.com/}
M=/usr/bin/X11/mozilla
PATH=/var/netscape/mozilla:/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
LD_LIBRARYN32_PATH=/var/netscape/mozilla mozilla-xremote-client "openURL($u,new-window)" >/dev/null 2>&1 && exit 0
#

ps -u demos | grep mozilla- >/dev/null || rm -f $HOME/.mozilla/default/*.slt/lock
exec $M "$u" >/dev/null 2>&1
EOF
chmod 755 /usr/local/bin/web
# The Toolchest's "Open Web Browser", and web links on the desktop.
W=/usr/sbin/launchWebJumper
# shellcheck disable=SC2016 # launchWebJumper itself expands WEBBROWSER
grep 'local/bin/web' $W >/dev/null || {
  test -f $W.preRN || cp $W $W.preRN
  sed '1a\
WEBBROWSER=${WEBBROWSER:-/usr/local/bin/web}; export WEBBROWSER' $W.preRN >$W
}

# Printing: this disk's lp, lpr and lpstat belong to ESP Print Pro, which is
# CUPS. Its own converters want a licence, so the queue has an interface script
# with IRIX's converters instead. One queue, to the printer's raw port 9100.
C=/etc/cups
rm -f $C/ppd/hpm477.ppd
cat >$C/interfaces/hpm477 <<'EOF'
#!/bin/sh
# job user title copies options [file] : PostScript as it is, a picture or text
# through IRIX's own programs. CUPS sends what comes out to the printer.
n=${4:-1}
f=$6
T=/var/tmp/hp$$
trap 'rm -f $T $T.ps $T.ppm' 0
test -n "$f" || { cat >$T; f=$T; }
case "`dd if=$f bs=2 count=1 2>/dev/null`" in
%!) p=$f ;;
*)
  p=$T.ps
  case "`file $f`" in
  *text* | *script* | *program* | *mpty*) /usr/lib/print/lptops $f >$p ;;
  *) /usr/sbin/imgcopy -fppm $f $T.ppm >/dev/null 2>&1 </dev/null && test -s $T.ppm &&
    /usr/sbin/perl /usr/local/bin/ppm2ps $T.ppm >$p ||
    echo "This file is neither text, PostScript nor a picture: $3" | /usr/lib/print/lptops >$p ;;
  esac
  ;;
esac
while [ $n -gt 0 ]; do
  cat $p
  n=`expr $n - 1`
done
exit 0
EOF
chmod 755 $C/interfaces/hpm477
cat >/usr/local/bin/ppm2ps <<'EOF'
# ppm2ps FILE : a P6 picture as one PostScript page, as large as A4 takes it.
open(F,$ARGV[0]) || exit 1;
while (@h<4) { $_=<F>; defined($_) || exit 1; s/#.*//; push(@h,split); }
($m,$w,$h)=@h;
exit 1 if $m ne "P6" || $w<1 || $h<1;
$s=523/$w; $s=770/$h if 770/$h<$s; $s=1 if $s>1;
($a,$b)=(int($w*$s),int($h*$s)); $x=int((595-$a)/2); $y=806-$b;
print "%!PS-Adobe-3.0\n%%BoundingBox: $x $y ",$x+$a," ",$y+$b,"\n%%Pages: 1\n%%EndComments\n%%Page: 1 1\n";
print "gsave $x $y translate $a $b scale /r ",$w*3," string def\n";
print "$w $h 8 [$w 0 0 -$h 0 $h] {currentfile r readhexstring pop} false 3 colorimage\n";
while (read(F,$d,$w*3)) { print unpack("H*",$d),"\n"; }
print "grestore showpage\n%%EOF\n";
EOF
cat >$C/printers.conf <<'EOF'
<DefaultPrinter hpm477>
Info HP Color LaserJet Pro MFP M477fdw
Location The museum's office
DeviceURI socket://10.99.0.50:9100
State Idle
Accepting Yes
JobSheets none none
</Printer>
EOF
cat >$C/cupsd.conf <<'EOF'
# Only this machine's own programs may print here.
LogLevel warn
Listen 127.0.0.1:631
Browsing Off
HostNameLookups Off
MaxLogSize 100000
PreserveJobHistory No
<Location />
Order Deny,Allow
Deny From All
Allow From 127.0.0.1
</Location>
EOF
chown root.sys $C/interfaces/hpm477 $C/printers.conf $C/cupsd.conf
chmod 644 $C/cupsd.conf $C/printers.conf
chkconfig -f cups on
# IRIX's own spooler would only listen on the network (515).
chkconfig -f lp off

# The browser's icon beside the demos.
cat >/usr/lib/filetype/install/khnet.ftr <<'EOF'
#
# kernel-hive: the visitors' network programs on the desktop.
#
TYPE KHWeb
	MATCH		glob("Web_Browser") && ascii;
	LEGEND		Web browser
	SUPERTYPE	Script
	CMD OPEN	$LEADER > /dev/null 2>&1
	ICON		{
		if (opened) {
			include("/usr/lib/filetype/iconlib/generic.exec.open.fti");
		} else {
			include("/usr/lib/filetype/iconlib/generic.exec.closed.fti");
		}
		include("/usr/lib/filetype/install/iconlib/mozilla.fti");
	}
EOF
cat >/usr/demos/Desktop/Web_Browser <<'EOF'
#!/bin/sh
exec /usr/local/bin/web
EOF
chmod 755 /usr/demos/Desktop/Web_Browser
chown demos.demos /usr/demos/Desktop/Web_Browser
(cd /usr/lib/filetype && make >/dev/null 2>&1)

cat /etc/hosts /etc/inetd.conf /etc/resolv.conf
grep '^hosts' /etc/nsswitch.conf
sync
echo RETRONET-DONE
