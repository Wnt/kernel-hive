#!/bin/sh
# Run as root in the guest; the directory administrator's password on stdin. Safe to run again.
# Server Assistant wrote the card's IPv6 address, which no longer exists, into the password server's records: put the IPv4 one there.
D=/LDAPv3/127.0.0.1
V4=192.168.10.2
read -r AP
ds() { printf '%s\n' "$AP" | dscl -u sysadmin -p $D "$@" >/dev/null; }
networksetup -setv6off Ethernet
for u in $(dscl $D -list /Users); do
  dscl $D -read "/Users/$u" AuthenticationAuthority | sed '1d; s/^ //' >/tmp/aa
  grep -q 'fe[c8]0:' /tmp/aa || continue
  sed "s/fe[c8]0::[0-9a-f:]*/$V4/" /tmp/aa >/tmp/ab
  ds -delete "/Users/$u" AuthenticationAuthority
  while read -r l; do ds -append "/Users/$u" AuthenticationAuthority "$l" </dev/null; done </tmp/ab
done
rm -f /tmp/aa /tmp/ab
ds -create /Config/passwordserver PasswordServerLocation $V4
for u in $(dscl $D -list /Users); do dscl $D -read "/Users/$u" AuthenticationAuthority | grep -c "$V4"; done
dscl $D -read /Config/passwordserver PasswordServerLocation
