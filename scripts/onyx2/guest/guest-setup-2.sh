#!/bin/sh
# guest-setup-2.sh : once, as root, after the demos account's first login: undo
# what the first login adds (Icon Catalog, the Welcome icon), then halt.
killall iconcatalog; sleep 2; killall -9 4Dwm
rm -f /usr/demos/Desktop/Welcome_to_SGI /usr/demos/Desktop/demos
cat > /usr/demos/.desktop-onyx2/0.0/4Dwmsession <<'X'
application "ToolChest_Toolchest-Desk 1" {
   launchTime       "login"
   screen           "0"
}
X
cp /dev/null /var/adm/SYSLOG
sync; sync
echo SETUP2-DONE
(sleep 2; init 0) > /dev/null 2>&1 &
