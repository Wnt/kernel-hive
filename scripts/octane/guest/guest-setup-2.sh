#!/bin/sh
# guest-setup-2.sh : once, as root, after guest-setup.sh and the installation
# of "OCTANE Demos 1.3": the visitors' launchers, and off with the demos that
# lack a library here (libcifl, Performer 2.1) or want a web browser.
cd /usr/demos/OCTANE || exit 1
rm -rf A10 CATIAWorld* CyberDetroit* DI_Guy EarthTile ELT F18 LivingOCTANE* MakingOf* Matterhorn OpenWorlds Rosslyn Schuhfly
rm -f HugeEngineModel/data/part* HugeEngineModel/data/z*
cd /usr/demos || exit 1
mkdir -p Desktop
rm -f Desktop/*
# demo NAME DIRECTORY COMMAND
demo() {
  cat >"Desktop/$1.demo" <<X
#!/bin/sh
# kernel-hive: a demo from SGI's OCTANE Demos 1.3. One copy at a time.
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
cd /usr/demos/OCTANE/$2
exec $3
X
}
demo Octane_Intro OCTANE_Intro/bin ./octane_intro
demo Egghead Egghead/bin "./ski -b -s sound.adf vega.adf"
demo Engine_Model HugeEngineModel/data "ivview -p T-*.iv"
demo Head_Scan Rendo "./bin/rendo3 ./data/cthead.test1.sub2.IV ./data/cthead.test1.IV"
demo Aerial_Photo Roam/bin ./roam
demo Terrain Ter ./bin/ter
demo Octane_Case Shuttle/bin ./shuttle
chmod 755 Desktop/*.demo
cat >.desktop-octane/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
chown -R demos.demos Desktop .desktop-octane

cat >/usr/lib/filetype/install/khdemo.ftr <<'X'
#
# kernel-hive: the visitors' demo launchers on the Octane's desktop.
#
TYPE KHDemo
	MATCH		glob("*.demo") && ascii;
	LEGEND		Octane demo
	SUPERTYPE	Script
	CMD OPEN	$LEADER > /dev/null 2>&1
	ICON		{
		if (opened) {
			include("/usr/lib/filetype/iconlib/generic.exec.open.fti");
		} else {
			include("/usr/lib/filetype/iconlib/generic.exec.closed.fti");
		}
		# A cube of three faces, in the Octane's green.
		color(2);
		bgnpolygon(); vertex(45.0,48.0); vertex(65.0,38.0); vertex(65.0,62.0); vertex(45.0,72.0); endpolygon();
		color(10);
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
rm -rf /usr/lib32/internal/*.a /tmp/need /tmp/f1 /tmp/f2 /tmp/run.log
cp /dev/null /var/adm/SYSLOG
sync
sync
df -k /
echo SETUP2-DONE
