#!/bin/sh
touch /a/etc/.NFS4inst_state.domain /a/noautoshutdown
sed 's/^root:[^:]*:/root::/' /a/etc/shadow >/tmp/sh && cat /tmp/sh >/a/etc/shadow
sed 's/^PASSREQ=YES/PASSREQ=NO/' /a/etc/default/login >/tmp/lo && cat /tmp/lo >/a/etc/default/login
sed 's/^CONSOLE=/#CONSOLE=/' /a/etc/default/login >/tmp/lo && cat /tmp/lo >/a/etc/default/login
sync
