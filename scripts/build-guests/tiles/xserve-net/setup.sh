#!/bin/sh
# Run once as root in the guest, before the cold start with the retronet's card address:
#   sh setup.sh MAC      (MAC without colons), with hpm477.ppd of ../macos753-print beside it. Safe to run again.
S=$(cd "$(dirname "$0")" && pwd)
NEW=$1
OLD=525400123456
K="/Library/Application Support/Kernel Hive"
V=/Users/sysadmin
[ "${#NEW}" = 12 ] || {
  echo "MAC?"
  exit 1
}
b64() { perl -MMIME::Base64 -e 'print encode_base64(pack("H12",$ARGV[0]),"")' "$1"; }
mkdir -p "$K"

# 1. the packet filter and the second address
cp "$S/network.sh" "$K/network.sh"
cp "$S/ipfw.rules" "$S/ip6fw.rules" "$K/"
cp "$S/ipfw.rules" /etc/ipfilter/ipfw.conf.apple
cp "$S/ip6fw.rules" /etc/ipfilter/ip6fw.conf.apple
# the switch that /etc/rc.server looks for
touch /etc/ipfilter/ipfwstate-on /etc/ipfilter/ip6fwstate-on
cp "$S/fi.kernelhive.retronet.plist" /Library/LaunchDaemons/
chown -R root:wheel "$K" /Library/LaunchDaemons/fi.kernelhive.retronet.plist
chmod 755 "$K"
chmod 700 "$K/network.sh"
chmod 644 "$K"/*.rules /etc/ipfilter/*.conf.apple
chmod 644 /Library/LaunchDaemons/fi.kernelhive.retronet.plist
sh "$K/network.sh"
networksetup -setv6off "Ethernet Adaptor (en0)"

# 2. names: the server answers for its own zones; every other name it asks from the gateway
F=/etc/named.conf
grep -q 10.99.0.2 $F || perl -0pi -e 's/options\s*\{/options {\n\tforwarders { 10.99.0.2; };\n\tforward only;/' $F
grep -A4 '^options' $F

# the server's own names, without Bonjour (the packet filter shuts it): the admin programs connect to the .local one,
# and the host name must not follow the second address
grep -q Riverside-Server.local /etc/hosts || printf '192.168.10.2\tRiverside-Server.local\n' >>/etc/hosts
grep -v '^HOSTNAME=' /etc/hostconfig >/tmp/n && echo HOSTNAME=server.riverside.private >>/tmp/n && cat /tmp/n >/etc/hostconfig
rm /tmp/n
hostname server.riverside.private
dscacheutil -flushcache

# 3. the card's address: the system's list of cards, and the preferences that are filed by host
N=/Library/Preferences/SystemConfiguration/NetworkInterfaces.plist
plutil -convert xml1 $N
sed "s#$(b64 $OLD)#$(b64 "$NEW")#" $N >/tmp/n && cat /tmp/n >$N
rm /tmp/n
grep -c "$(b64 "$NEW")" $N
for d in $V/Library /var/root/Library /Library; do
  for f in "$d"/Preferences/ByHost/*"$OLD"*; do
    [ -f "$f" ] && cp -p "$f" "$(echo "$f" | sed "s/$OLD/$NEW/")"
  done
done

# 4. the museum's printer, the default in every Print dialog; CUPS offers nothing to others
lpadmin -p hpm477 -E -v lpd://10.99.0.50/lp -P "$S/hpm477.ppd" -D "HP Color LaserJet MFP M477fdw" -L "Museum office"
lpadmin -d hpm477
cupsctl --no-share-printers --no-remote-admin --no-remote-printers
lpstat -t

# 5. no way in over the network, and the card never sleeps
launchctl unload -w /System/Library/LaunchDaemons/ssh.plist
/System/Library/CoreServices/RemoteManagement/ARDAgent.app/Contents/Resources/kickstart -deactivate -stop
pmset -a sleep 0 disksleep 0 displaysleep 0
pmset -g

# 6. the applet that signs iChat in after a restore
rm -rf "$K/Sign In.app"
osacompile -s -o "$K/Sign In.app" "$S/signin.applescript"
defaults write "$K/Sign In.app/Contents/Info" LSUIElement -string 1
plutil -convert xml1 "$K/Sign In.app/Contents/Info.plist"
chmod 644 "$K/Sign In.app/Contents/Info.plist"
echo "setup done"
