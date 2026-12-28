#!/bin/sh
# Run as root before the cold start that the checkpoint is taken from: no traces of the set-up, then power off.
V=/Users/visitor
killall Safari iChat 2>/dev/null
sleep 2
cancel -a
rm -f /var/spool/cups/[acd][0-9]* /var/log/cups/*
rm -rf $V/Library/Safari/History.plist $V/Library/Safari/Downloads.plist $V/Library/Safari/Icons $V/Library/Caches/Safari $V/Library/Cookies \
  $V/Documents/iChats $V/.bash_history $V/Library/Preferences/com.apple.recentitems.plist
lpstat -t
netstat -rn | head -8
sync
sleep 5
halt
