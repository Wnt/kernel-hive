#!/bin/sh
# As root in the guest: the exec channel (docs/lab/EXEC-CHANNEL-SPEC.md), started by launchd.
# Beside it: kh-exec with its token filled in, and the plist.
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p /usr/local/libexec
cat "$S/kh-exec" >/usr/local/libexec/kh-exec
chown root:wheel /usr/local/libexec/kh-exec
chmod 700 /usr/local/libexec/kh-exec
P=/Library/LaunchDaemons/fi.kernelhive.exec.plist
cat "$S/fi.kernelhive.exec.plist" >$P
chown root:wheel $P
chmod 644 $P
launchctl unload $P 2>/dev/null
launchctl load -w $P
netstat -an | grep 7788
