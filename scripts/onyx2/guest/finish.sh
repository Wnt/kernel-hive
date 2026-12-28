#!/bin/sh
# finish.sh - IN THE GUEST as root, last, over the serial console: a desktop
# without left-over windows, icons in their first order, then halt.
/usr/gfx/stopgfx
# stopgfx also switches the desktop off for the next boot.
chkconfig windowsystem on
sleep 3
killall gaim mozilla-bin soffice.bin
sleep 1
cd /usr/demos || exit 1
cat >.desktop-onyx2/0.0/4Dwmsession <<'EOF'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
EOF
chown demos.demos .desktop-onyx2/0.0/4Dwmsession
rm -f .mozilla/default/*/lock .mozilla/default/*/history.dat .desktop-onyx2/layouts/*
rm -rf .mozilla/default/*/Cache/* /var/tmp/vie /tmp/* /var/spool/cups/[cd]0* /var/tmp/gaim_demos.0
for f in /var/adm/SYSLOG /var/log/cups/error_log /var/log/cups/access_log /var/log/cups/page_log; do cp /dev/null $f; done
sync
(
  sleep 2
  init 0
) >/dev/null 2>&1 &
echo FINISH-DONE
