#!/bin/sh
# As root in the guest, with the modem plugged in: Mac OS X's own fax, sending and answering.
# Beside it: kh-fax-answer, kh-fax-backend, book.applescript.
S=$(cd "$(dirname "$0")" && pwd)
N="+1 408 555 0105"
for M in /dev/cu.usbmodem*; do :; done
[ -c "$M" ] || {
  echo "no modem"
  exit 1
}
M=${M#/dev/cu.}
mkdir -p /usr/local/libexec
cat "$S/kh-fax-answer" >/usr/local/libexec/kh-fax-answer
chmod 755 /usr/local/libexec/kh-fax-answer
B=/usr/libexec/cups/backend/fax
rm -f $B # a link: never write through it
cat "$S/kh-fax-backend" >$B
chmod 755 $B

# cu. dials, tty. answers: Apple's own division. The file as it is names an internal modem.
sed "s/^DEV=.*/DEV=cu.$M/;/^DEVANSWER=/d" /etc/efax.rc | awk -v m="$M" '{print} /^DEV=/{print "DEVANSWER=tty." m}' >/tmp/rc.$$
cat /tmp/rc.$$ >/etc/efax.rc
P=/Library/Preferences/com.apple.print.FaxPrefs
defaults write $P FaxNumber "$N"
defaults write $P RingCount -int 1
defaults write $P SaveFax -bool true
defaults write $P SavePath /Users/Shared/Faxes
defaults write $P EmailFax -bool false
defaults write $P PrintFax -bool false
chmod 644 $P.plist
mkdir -p /Users/Shared/Faxes
chmod 1777 /Users/Shared/Faxes

# The queue behind "Fax PDF...", with the name visitors see. The Print window makes one itself the
# first time; more than one leaves "No Fax Selected".
Q=$(lpstat -v 2>/dev/null | sed -n 's/^device for \(.*\): fax:.*/\1/p')
for q in $Q; do [ "$q" = "$M" ] || lpadmin -x "$q"; done
echo "$Q" | grep -qx "$M" && lpadmin -p "$M" -D "Fax Modem"

grep -v "^fax" /etc/ttys >/tmp/rc.$$
printf 'fax\t"/usr/local/libexec/kh-fax-answer"\tunknown\ton\n' >>/tmp/rc.$$
cat /tmp/rc.$$ >/etc/ttys
rm /tmp/rc.$$
kill -HUP 1
grep -E "^(DEV|DEVANSWER)=" /etc/efax.rc
lpstat -v
