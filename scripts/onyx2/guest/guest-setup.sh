#!/bin/sh
# guest-setup.sh : turn the public IRIX 6.5.30 IP27 disk into the Onyx2 station's
# desktop. Runs once as root in the guest (console port). No network, no licence
# prompts: it only changes files that are already on the disk.

chkconfig -f windowsystem on

echo onyx2 >/etc/sys_id
cat >/etc/hosts <<'X'
127.0.0.1	localhost
192.0.2.10	onyx2
X
echo demos >/etc/autologin
chown -R demos.demos /usr/demos 2>/dev/null

# Services nobody at the museum's screen can use.
for i in sendmail timed routed nfsd nfs tfxd esp webface_apache sgi_apache origami_tablet pmcd \
  autofs lockd rtmond sdpd ts snetd sesdaemon savecore lp mkpd mediad mmscd cpumeter xf86config_autoconfig; do chkconfig -f $i off; done

# Only the freely distributed episodes stay: SGI's own Doom has its shareware
# WAD, and Quake runs without pak1.pak.
cd /usr/games && rm -rf chocolate-doom tyrquake/id1/pak1.pak tyrquake/id1/autoexec.cfg

# The screen never blanks.
sed 's/xset s 600 1200/xset s off/' /var/X11/xdm/Xlogin >/tmp/Xl && cp /tmp/Xl /var/X11/xdm/Xlogin
rm -f /tmp/Xl
cd /usr/demos || exit 1
cat >.sgisession <<'X'
#!/bin/sh
/usr/bin/X11/xset s off
/usr/bin/X11/xset -dpms 2>/dev/null
# One pixel a count: the host steers the pointer by the counts it sends.
/usr/bin/X11/xset m 1/1 0
X
chmod 755 .sgisession
cat >.Sgiresources <<'X'
4DWm*curNewBackground:	1
4DWm*Desk 1.backgroundDescription:	-solid #3B4A6B
*multiClickTime:	900
X
mkdir -p .desktop-onyx2/0.0 Desktop
cat >.desktop-onyx2/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
# SGI's own OpenGL Quake with the shareware episode.
rm -f /usr/games/sgiquake/id1 /usr/games/tyrquake/id1/id1
ln -s ../tyrquake/id1 /usr/games/sgiquake/id1
chown -R demos /usr/games/tyrquake/id1
rm -f Desktop/*.demo Desktop/Welcome_to_SGI Desktop/demos
chown -R demos.demos /usr/demos/Desktop /usr/demos/.desktop-onyx2 /usr/demos/.sgisession /usr/demos/.Sgiresources

# The launchers' icon and double click.
cat >/usr/lib/filetype/install/khdemo.ftr <<'X'
#
# kernel-hive: the visitors' demo launchers on the Onyx2's desktop.
#
TYPE KHDemo
	MATCH		glob("*.demo") && ascii;
	LEGEND		Onyx2 demo
	SUPERTYPE	Script
	CMD OPEN	$LEADER > /dev/null 2>&1
	ICON		{
		if (opened) {
			include("/usr/lib/filetype/iconlib/generic.exec.open.fti");
		} else {
			include("/usr/lib/filetype/iconlib/generic.exec.closed.fti");
		}
		# A cube of three faces.
		color(4);
		bgnpolygon(); vertex(45.0,48.0); vertex(65.0,38.0); vertex(65.0,62.0); vertex(45.0,72.0); endpolygon();
		color(12);
		bgnpolygon(); vertex(65.0,38.0); vertex(85.0,48.0); vertex(85.0,72.0); vertex(65.0,62.0); endpolygon();
		color(6);
		bgnpolygon(); vertex(45.0,72.0); vertex(65.0,62.0); vertex(85.0,72.0); vertex(65.0,82.0); endpolygon();
		color(outlinecolor);
		bgnclosedline(); vertex(45.0,48.0); vertex(65.0,38.0); vertex(85.0,48.0); vertex(85.0,72.0); vertex(65.0,82.0); vertex(45.0,72.0); endclosedline();
		bgnline(); vertex(45.0,72.0); vertex(65.0,62.0); vertex(85.0,72.0); endline();
		bgnline(); vertex(65.0,62.0); vertex(65.0,38.0); endline();
	}
X
# A 24-bit root window. With the 8-bit default, a 24-bit window without a
# background of its own (OpenOffice) shows the old index pixels as green until
# it draws.
F=/var/X11/xdm/Xservers
grep -- '-class TrueColor' $F >/dev/null || {
  sed 's/ -c -pseudomap/ -c -class TrueColor -depth 24 -pseudomap/' $F >/tmp/xs
  test -s /tmp/xs && chmod u+w $F && cat /tmp/xs >$F && chmod u-w $F
  rm -f /tmp/xs
}

cd /usr/lib/filetype && make >/tmp/make.log 2>&1
tail -1 /tmp/make.log
rm -f /tmp/make.log
sync
sync
echo SETUP-DONE
