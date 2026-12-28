#!/bin/sh
# Run as root before the cold start that the checkpoint is taken from: no traces of the set-up, then power off.
V=/Users/sysadmin
killall Safari iChat 'Server Admin' 'Workgroup Manager' 2>/dev/null
sleep 3
cancel -a
rm -f /var/spool/cups/[acd][0-9]* /var/log/cups/* /cores/* /private/tmp/sn /private/tmp/as /private/tmp/t
rm -rf $V/Library/Safari/History.plist $V/Library/Safari/Downloads.plist $V/Library/Caches/Safari $V/Library/Caches/com.apple.Safari $V/Library/Cookies \
  $V/Documents/iChats $V/.bash_history /var/root/.bash_history $V/Library/Preferences/com.apple.recentitems.plist
ls -la /cores $V/Documents $V/Desktop
sync
sleep 5
shutdown -h now
