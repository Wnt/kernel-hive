#!/bin/sh
# retronet-finish.sh - IN THE GUEST as root, last, over the serial console, after
# both bakes and one login: a desktop without left-over windows, then halt.
/usr/gfx/stopgfx
# stopgfx also switches the desktop off for the next boot.
chkconfig windowsystem on
sleep 3
killall gaim mozilla-bin
sleep 1
cd /usr/demos || exit 1
cat >.desktop-octane/0.0/4Dwmsession <<'EOF'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
EOF
chown demos.demos .desktop-octane/0.0/4Dwmsession
rm -f .mozilla/default/*/lock .mozilla/default/*/history.dat
rm -rf .mozilla/default/*/Cache/* /var/tmp/vie /tmp/* /var/spool/cups/[cd]0* /cd /var/tmp/gaim_demos.0
cp /dev/null /var/adm/SYSLOG
cp /dev/null /var/log/cups/error_log
cp /dev/null /var/log/cups/access_log
cp /dev/null /var/log/cups/page_log
sync
/etc/shutdown -y -g0 -i0
