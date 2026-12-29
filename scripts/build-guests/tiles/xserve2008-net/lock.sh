#!/bin/sh
# Run last, as root in the guest, with the files of filter.sh beside it: shuts every way to become the administrator, takes the
# traces of the set-up away and powers off. The checkpoint is taken from the start after this. There is no way back in over ssh.
S=$(cd "$(dirname "$0")" && pwd)
V=/Users/sysadmin
sh "$S/filter.sh"

# no way in over the network, and no way up from the desktop's account
launchctl unload -w /System/Library/LaunchDaemons/ssh.plist
A=/System/Library/CoreServices/RemoteManagement/ARDAgent.app/Contents
$A/Resources/kickstart -deactivate -stop
rm -rf /var/root/.ssh
chmod 0 /usr/bin/sudo /usr/bin/su
chmod u-s $A/MacOS/ARDAgent /System/Library/PrivateFrameworks/Admin.framework/Versions/A/Resources/writeconfig
sed '/^UseDNS no$/d' /etc/sshd_config >/tmp/n && cat /tmp/n >/etc/sshd_config

launchctl unload /Library/LaunchDaemons/fi.kernelhive.retronet.plist
launchctl load /Library/LaunchDaemons/fi.kernelhive.retronet.plist

cancel -a
rm -f /var/spool/cups/[acd][0-9]* /var/log/cups/* /cores/* /tmp/n
rm -rf $V/Library/Safari/History.plist $V/Library/Safari/Downloads.plist $V/Library/Caches/* $V/Library/Cookies \
  $V/Documents/iChats $V/.bash_history /var/root/.bash_history $V/.ssh $V/Library/Preferences/com.apple.recentitems.plist \
  $V/Library/Preferences/com.apple.spotlight.plist
ls -la /cores $V/Documents $V/Desktop /usr/bin/sudo /usr/bin/su
ls -la /usr/libexec/kernel-hive "/Library/Application Support/Kernel Hive"
rm -rf "$S"
sync
sleep 3
shutdown -h now
