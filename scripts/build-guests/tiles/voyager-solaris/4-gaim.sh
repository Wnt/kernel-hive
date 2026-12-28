#!/bin/ksh
# 4-gaim.sh: Gaim 0.59.9 (GPL-2.0) into /opt/icq, with the station's account. Run where the binary `gaim` is.
# The binary is one file for Solaris 7 and later, GTK+ 1.2 linked in; docs/lab/retronet/STATION-voyager.md tells about it.
# On Solaris 2.6 verneed.py has to go over it first: libm.so.1 has no version SUNW_1.1 there.
U=26000 P=${ICQ_PASS:?the password of the account} N=voyager X=812 Y=28 H=/
/usr/bin/pkill gaim
mkdir -p /opt/icq/bin
cp gaim /opt/icq/bin/
[ -f COPYING ] && cp COPYING /opt/icq/
cat >/opt/icq/bin/gaim-loop <<'E'
#!/bin/sh
# Starts Gaim, and starts it again when it ends: a visitor who quits it gets it back after half a minute.
unset LD_LIBRARY_PATH
while /usr/openwin/bin/xset q >/dev/null 2>&1; do /opt/icq/bin/gaim >/dev/null 2>&1; sleep 30; done
E
chmod 755 /opt/icq/bin/*
umask 077
cat >$H/.gaimrc <<E
# .gaimrc v4
users {
	user {
		ident { $U } { $P }
		user_info {
		}
		user_opts { 5 } { 1 }
		proto_opts { 10.99.0.2 } { 5190 } {  } {  } {  } {  } {  }
		iconfile {  }
		alias { $N }
	}
}
options {
	misc_options { 8 }
	logging_options { 0 }
	blist_options { 122 }
	convo_options { 1307 }
	im_options { 8203 }
	chat_options { 156 }
	font_options { 0 }
	sound_options { 1024 }
	away_options { 2 } { 0 }
	font_xfld {  }
	font_face {  }
	font_size { 0 }
	foreground { 0 } { 0 } { 0 }
	background { 0 } { 0 } { 0 }
	report_idle { 0 }
	web_browser { 0 }
	web_command {  }
	blist_pos { $X } { $Y } { 200 } { 330 } { 0 } { 0 }
	conv_size { 360 } { 200 } { 50 }
	buddy_chat_size { 320 } { 160 } { 50 }
}
away {
	message { boring default } { I am away from my computer right now. }
	auto { 0 } { 0 }
}
E
