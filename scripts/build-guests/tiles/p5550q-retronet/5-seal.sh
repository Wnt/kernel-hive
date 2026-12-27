#!/bin/sh
# p5550q, in the guest as root, last: nothing private or temporary stays, free space is zeroed, power off.
PATH=/usr/bin:/usr/sbin
export PATH
D=$(ls -d /.mozilla/firefox/*.default)
rm -rf "$D/Cache" "$D/history.dat" "$D/formhistory.dat" "$D/cookies.txt" "$D/sessionstore.js"
for d in / /usr /var /opt /tmp; do
  dd if=/dev/zero of=$d/ZERO bs=1024k 2>/dev/null
  sync
  rm -f $d/ZERO
done
# the shell's history has everything the scripts were typed in as, the ICQ password too
nohup sh -c "sleep 3; rm -f /.sh_history; /usr/sbin/shutdown -F" >/dev/null 2>&1 &
