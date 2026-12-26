#!/bin/sh
# guest-setup.sh : turn the public IRIX 6.5.30 disk into the O2 station's desktop.
# Runs once as root in the guest (serial console). No network, no licence prompts:
# it only changes files that are already on the disk.

echo o2 >/etc/sys_id
cat >/etc/hosts <<'X'
127.0.0.1	localhost
192.0.2.10	o2
X
echo demos >/etc/autologin
chown -R demos.demos /usr/demos 2>/dev/null

# Services nobody at the museum's screen can use.
for i in sendmail timed routed nfsd nfs tfxd esp webface_apache sgi_apache origami_tablet pmcd \
  autofs lockd rtmond sdpd ts snetd sesdaemon savecore; do chkconfig -f $i off; done

# The 1600SW's own timing.
nvram Crm0_TimingTable 1600x1024_60p 2>/dev/null
/usr/gfx/setmon -x 1600x1024_60p >/dev/null 2>&1

# The screen never blanks.
sed 's/xset s 600 1200/xset s off/' /var/X11/xdm/Xlogin >/tmp/Xl && cp /tmp/Xl /var/X11/xdm/Xlogin
rm -f /tmp/Xl
cd /usr/demos || exit 1
cat >.sgisession <<'X'
#!/bin/sh
/usr/bin/X11/xset s off
/usr/bin/X11/xset -dpms 2>/dev/null
X
chmod 755 .sgisession
cat >.Sgiresources <<'X'
4DWm*curNewBackground:	1
4DWm*Desk 1.backgroundDescription:	-xpm /usr/include/X11/bitmaps/sgidesktop/hdtvbg.xpm -colors #467A7A #4B7E7E #518483 #669A9A
*multiClickTime:	900
X
mkdir -p .desktop-o2/0.0 Desktop
cat >.desktop-o2/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
cat >Desktop/Drive_Town.demo <<'X'
#!/bin/sh
# kernel-hive: OpenGL Performer's town, textured, with a car to drive. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec perfly town.perfly
X
cat >Desktop/ElectroPaint.demo <<'X'
#!/bin/sh
# kernel-hive: ElectroPaint. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec ep
X
cat >Desktop/Jello.demo <<'X'
#!/bin/sh
# kernel-hive: the OpenGL jello cube. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec /usr/demos/WorkShop/jello/ogl_jello
X
cat >Desktop/Lotus_Esprit.demo <<'X'
#!/bin/sh
# kernel-hive: the Lotus Esprit in OpenGL Performer. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec perfly esprit.flt
X
cat >Desktop/QuickTime_Movie.demo <<'X'
#!/bin/sh
# kernel-hive: the media player with its sample movie. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec mediaplayer /usr/share/data/movies/sampleQT.mov
X
cat >Desktop/Windmill.demo <<'X'
#!/bin/sh
# kernel-hive: a small Open Inventor scene. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
D=/usr/share/Performer/data
cd /usr/demos || exit 1
exec ivview $D/windmill.iv
X
rm -f Desktop/Welcome_to_SGI Desktop/demos
chmod 755 Desktop/*.demo
chown -R demos.demos /usr/demos/Desktop /usr/demos/.desktop-o2 /usr/demos/.sgisession /usr/demos/.Sgiresources

# The launchers' icon and double click.
cat >/usr/lib/filetype/install/khdemo.ftr <<'X'
#
# kernel-hive: the visitors' demo launchers on the O2's desktop.
#
TYPE KHDemo
	MATCH		glob("*.demo") && ascii;
	LEGEND		O2 demo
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
cd /usr/lib/filetype && make >/tmp/make.log 2>&1
tail -1 /tmp/make.log
rm -f /tmp/make.log
sync
sync
echo SETUP-DONE
