#!/bin/sh
# shellcheck disable=SC2006,SC2012,SC2086,SC2188,SC2196  # Solaris 8 /bin/sh has no $( )
# gaim-install.sh UIN PASSWORD NICKNAME X Y : installs Gaim 0.59.9 into /opt/icq and writes root's ~/.gaimrc (home directory = $KOTI or /).
# X Y = the buddy list's place on the screen. Run from the directory this file is in, as root, with Gaim not running.
U=$1 P=$2 N=$3 X=${4:-1000} Y=${5:-40}; H=${KOTI:-/}
mkdir -p /opt/icq/bin; cp gaim gaim-silmukka /opt/icq/bin/; chmod 755 /opt/icq/bin/*; cp COPYING /opt/icq/
ldd /opt/icq/bin/gaim | grep 'not found' && exit 1
umask 077
cat > $H/.gaimrc <<E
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
ls -l /opt/icq/bin $H/.gaimrc
