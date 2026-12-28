#!/bin/sh
# icq-bake.sh UIN NAME PASSWORDFILE PACKAGE.tar - runs IN THE GUEST as root, once:
# Gaim 0.64 (SGI Freeware, taken from the irix station's disk) for the account
# demos, signed in to the museum's OSCAR server. IRIX's Bourne shell: no $(...).
# The password stays on the disk image; it is in no file of this repo.
# shellcheck disable=SC2006,SC2016,SC2086 # IRIX's Bourne shell; every path here is a plain word
:
UIN=$1 NAME=$2
# shellcheck disable=SC2162 # no read -r here either
read PW <$3
test -n "$PW" || {
  echo "no password"
  exit 1
}
test -f /usr/freeware/bin/gaim || (cd / && tar xf $4)
# IRIX's iconv says ISO8859-1. Under the other spelling every message that comes in reads
# "There was an error receiving this message".
perl -0777 -pi -e 's/\0ISO-8859-1\0/\0ISO8859-1\0\0/g' /usr/freeware/lib32/gaim/liboscar.so
H=/usr/demos
umask 077
cat >$H/.gaimrc <<EOF
# .gaimrc v4
users {
	user {
		ident { $UIN } { $PW }
		user_info {
		}
		user_opts { 5 } { 1 }
		proto_opts { 10.99.0.2 } { 5190 } {  } {  } {  } {  } {  }
		iconfile {  }
		alias { $NAME }
		proxy_opts { -1 }
	}
}
options {
	misc_options { 32 }
	logging_options { 0 }
	blist_options { 9343 }
	convo_options { 1311 }
	im_options { 26 }
	conv_placement { 0 }
	chat_options { 141 }
	font_options { 0 }
	sound_options { 1024 }
	away_options { 2 } { 120 }
	font_face {  }
	font_size { 3 }
	foreground { 0 } { 0 } { 0 }
	background { 0 } { 0 } { 0 }
	report_idle { 0 }
	web_browser { 0 }
	web_command { /usr/local/bin/web %s }
	sort_method { None }
	smiley_theme { /usr/freeware/share/pixmaps/gaim/smileys/default/theme }
	blist_pos { 12 } { 320 } { 220 } { 300 }
	conv_size { 320 } { 175 } { 50 }
	buddy_chat_size { 320 } { 160 } { 50 }
}
sound_files {
	soundA {  }
	soundB {  }
	soundC {  }
	soundD {  }
	soundE {  }
	soundF {  }
	soundG {  }
	soundH {  }
	soundI {  }
	soundJ {  }
	soundK {  }
	sound_cmd {  }
}
away {
	message { boring default } { sorry, i ran out for a while. bbl }
	auto { 10 } { 0 }
}
pounce {
}
plugins {
	plugin { /usr/freeware/lib32/gaim/autorecon.so }
}
proxy {
	host {  }
	port { 0 }
	type { 0 }
	user {  }
	pass {  }
}
EOF
# Its new-format list, or the first start opens "Converting Buddy List". The
# server's own list fills it.
mkdir -p $H/.gaim
cat >$H/.gaim/blist.xml <<EOF
<?xml version='1.0' encoding='UTF-8' ?>
<gaim version="1">
	<blist>
		<group name="Orphans">
			<person name="HiveBot">
				<buddy protocol="1" account="$UIN">
					<name>10000</name>
					<alias>HiveBot</alias>
				</buddy>
			</person>
		</group>
	</blist>
	<privacy>
		<account protocol="1" name="$UIN" mode="4">
		</account>
	</privacy>
</gaim>
EOF
chown -R demos.demos $H/.gaimrc $H/.gaim
umask 022

# What the freeware installer would have written: GTK's list of picture loaders.
# Without it Gaim has no icons.
G=/usr/freeware/etc/gtk-2.0 L=/usr/freeware/lib32/gtk-2.0/2.4.0/loaders
mkdir -p $G
cat >$G/gdk-pixbuf.loaders <<EOF
"$L/libpixbufloader-png.so"
"png" 1 "gtk20" "The PNG image format"
"image/png" ""
"png" ""
"\\211PNG\\r\\n\\032\\n" "" 100

"$L/libpixbufloader-gif.so"
"gif" 0 "gtk20" "The GIF image format"
"image/gif" ""
"gif" ""
"GIF8" "" 100

"$L/libpixbufloader-jpeg.so"
"jpeg" 1 "gtk20" "The JPEG image format"
"image/jpeg" ""
"jpeg" "jpe" "jpg" ""
"\\377\\330" "" 100

"$L/libpixbufloader-xpm.so"
"xpm" 0 "gtk20" "The XPM image format"
"image/x-xpixmap" ""
"xpm" ""
"/* XPM */" "" 100

EOF

# One Gaim at a time, from the login and from its icon on the desktop.
mkdir -p /usr/local/bin
cat >/usr/local/bin/icq <<'EOF'
#!/bin/sh
PATH=/usr/sbin:/usr/bin/X11:/usr/bin:/bin; export PATH
ps -u demos | grep gaim >/dev/null && exit 0
exec /usr/freeware/bin/gaim >/dev/null 2>&1
EOF
chmod 755 /usr/local/bin/icq
# The golden is saved with the cable out and this loop waiting, so every visitor gets a new sign-on:
# a Gaim that was signed in when the snapshot was made would come back with a dead connection.
cat >/usr/local/bin/icqwait <<'EOF'
#!/bin/sh
until /usr/etc/ping -c 1 10.99.0.2 >/dev/null 2>&1; do sleep 3; done
# Gaim writes its place back a little higher each time, over the Toolchest.
cd /usr/demos || exit 1
umask 077
sed 's/blist_pos.*/blist_pos { 12 } { 320 } { 220 } { 300 }/' .gaimrc >.gaimrc.new && cat .gaimrc.new >.gaimrc
rm -f .gaimrc.new
exec /usr/local/bin/icq
EOF
chmod 755 /usr/local/bin/icqwait
grep icqwait $H/.sgisession >/dev/null || echo '(sleep 8; exec /usr/local/bin/icqwait) &' >>$H/.sgisession
cat >/usr/lib/filetype/install/khicq.ftr <<'EOF'
#
# kernel-hive: Gaim's icon on the desktop, a speech bubble.
#
TYPE KHGaim
	MATCH		glob("Gaim") && ascii;
	LEGEND		Instant messenger
	SUPERTYPE	Script
	CMD OPEN	$LEADER > /dev/null 2>&1
	ICON		{
		if (opened) {
			include("/usr/lib/filetype/iconlib/generic.exec.open.fti");
		} else {
			include("/usr/lib/filetype/iconlib/generic.exec.closed.fti");
		}
		color(3);
		bgnpolygon(); vertex(38.0,50.0); vertex(82.0,50.0); vertex(82.0,80.0); vertex(38.0,80.0); endpolygon();
		bgnpolygon(); vertex(46.0,50.0); vertex(48.0,38.0); vertex(60.0,50.0); endpolygon();
		color(outlinecolor);
		bgnclosedline(); vertex(46.0,50.0); vertex(48.0,38.0); vertex(60.0,50.0); vertex(82.0,50.0); vertex(82.0,80.0); vertex(38.0,80.0); vertex(38.0,50.0); endclosedline();
		bgnline(); vertex(45.0,71.0); vertex(75.0,71.0); endline();
		bgnline(); vertex(45.0,60.0); vertex(68.0,60.0); endline();
	}
EOF
cat >$H/Desktop/Gaim <<'EOF'
#!/bin/sh
exec /usr/local/bin/icq
EOF
chmod 755 $H/Desktop/Gaim
chown demos.demos $H/Desktop/Gaim
(cd /usr/lib/filetype && make >/dev/null 2>&1)
sync
echo ICQ-DONE
