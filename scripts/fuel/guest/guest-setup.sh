#!/bin/sh
# guest-setup.sh : turn the public IRIX 6.5.30 IP35 disk into the Fuel station's
# desktop. Runs once as root in the guest (console port). No network, no licence
# prompts: it only changes files that are already on the disk.

# The disk was installed on a Tezro, whose PS/2 ports, serial ports and so on
# keep the first numbers in ioconfig.conf: X opens /dev/input/mouse, which is
# controller 0, and the Fuel's came out as 1. Forget them all and let the next
# boot number what this machine has.
[ -f /etc/ioconfig.conf.orig ] || cp /etc/ioconfig.conf /etc/ioconfig.conf.orig
# shellcheck disable=SC2196 # IRIX has egrep
egrep -v 'IXbrick|keyboard|mouse$|/tty/' /etc/ioconfig.conf.orig >/etc/ioconfig.conf

echo fuel >/etc/sys_id
cat >/etc/hosts <<'X'
127.0.0.1	localhost
192.0.2.10	fuel
X
echo demos >/etc/autologin
chown -R demos.demos /usr/demos 2>/dev/null

# Services nobody at the museum's screen can use.
for i in sendmail timed routed nfsd nfs tfxd esp webface_apache sgi_apache origami_tablet pmcd \
  autofs lockd rtmond sdpd ts snetd sesdaemon savecore lp mkpd xf86config_autoconfig; do chkconfig -f $i off; done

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
X
chmod 755 .sgisession
cat >.Sgiresources <<'X'
4DWm*curNewBackground:	1
4DWm*Desk 1.backgroundDescription:	-solid #4C5F7A
*multiClickTime:	900
X
mkdir -p .desktop-fuel/0.0 Desktop
cat >.desktop-fuel/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
# SGI's own OpenGL Quake with the shareware episode.
rm -f /usr/games/sgiquake/id1 /usr/games/tyrquake/id1/id1
ln -s ../tyrquake/id1 /usr/games/sgiquake/id1
chown -R demos /usr/games/tyrquake/id1
cat >Desktop/Quake.demo <<'X'
#!/bin/sh
# kernel-hive: SGI's OpenGL Quake, shareware episode. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
cd /usr/games/sgiquake && exec ./quake.gl.r10k -nofullscreen -winsize 512 384 +_windowed_mouse 1
X
cat >Desktop/Tux_and_Iris.demo <<'X'
#!/bin/sh
# kernel-hive: the penguin and the iris in OpenGL Performer. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
cd /usr/share/Performer/data && exec perfly -W 640,512 -g 0 tux.perfly
X
cat >Desktop/Maze.demo <<'X'
#!/bin/sh
# kernel-hive: the Open Inventor maze: tilt the board, roll the ball. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
cd Inventor && exec ./maze
X
cat >Desktop/OpenOffice.demo <<'X'
#!/bin/sh
# kernel-hive: the OpenOffice.org 1.0 office suite. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
exec soffice
X
cat >Desktop/Mozilla.demo <<'X'
#!/bin/sh
# kernel-hive: the web browser, on a page of this disk. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
exec mozilla file:/usr/demos/start.html
X
cat >Desktop/NEdit.demo <<'X'
#!/bin/sh
# kernel-hive: the NEdit text editor. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos || exit 1
exec nedit
X
cat >start.html <<'X'
<html><head><title>Silicon Graphics Fuel</title></head>
<body bgcolor="#ffffff"><h1>Silicon Graphics Fuel</h1>
<p>This is Mozilla on IRIX 6.5. The machine has no network connection here,
so only pages on its own disk open.</p>
<ul>
<li><a href="file:/usr/demos/">The demos account</a></li>
<li><a href="file:/usr/share/Performer/data/">OpenGL Performer's sample files</a></li>
</ul>
</body></html>
X
chown demos.demos start.html
rm -f Desktop/StarOffice.demo Desktop/Jot.demo Desktop/Welcome_to_SGI Desktop/demos
chmod 755 Desktop/*.demo
chown -R demos.demos /usr/demos/Desktop /usr/demos/.desktop-fuel /usr/demos/.sgisession /usr/demos/.Sgiresources

# The launchers' icon and double click.
cat >/usr/lib/filetype/install/khdemo.ftr <<'X'
#
# kernel-hive: the visitors' demo launchers on the Fuel's desktop.
#
TYPE KHDemo
	MATCH		glob("*.demo") && ascii;
	LEGEND		Fuel demo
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
