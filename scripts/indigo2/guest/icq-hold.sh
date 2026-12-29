#!/bin/sh
# icq-hold.sh, in the guest (IRIX 4) as root, last thing before a SAVEST with the cable out: empties the ICQ window and
# holds the session, which goes on and signs in 30 s after the restore. IRIX 4: signal 23 stops, 25 continues.
F=/usr/tmp/icq.$$
S=
T=
M=
ps -ef | awk '/[i]cq-session/ {print "S=" $2; print "T=" $6} /[/]bin\/[m]icq/ {print "M=" $2}' >$F
# shellcheck disable=SC1090
. $F
rm -f $F
[ -n "$S" ] || exit 1
kill -23 "$S"
[ -z "$M" ] || kill -9 "$M"
sleep 1
# shellcheck disable=SC2028
echo '\033[H\033[2J\c' >"/dev/$T"
nohup sh -c "sleep 30; kill -25 $S" >/dev/null 2>&1 &
echo "session $S on $T"
