#!/bin/sh
# Run once as root in the guest while nobody is signed in (the Dock writes its own list back when it ends), with
# signin.applescript of ../xserve-net and hpm477.ppd of ../macos753-print beside it. Safe to run again.
# Names, printer, power, the applet that signs iChat in, and the desktop of the administrator's account.
# The way in over the network stays open until lock.sh.
S=$(cd "$(dirname "$0")" && pwd)
K="/Library/Application Support/Kernel Hive"
V=/Users/sysadmin
mkdir -p "$K"
as() { su -l sysadmin -c "$1"; }

# names: the server answers for its own zones; every other name it asks from the gateway
F=/etc/named.conf
grep -q 10.99.0.2 $F || perl -0pi -e 's/options\s*\{/options {\n\tforwarders { 10.99.0.2; };\n\tforward only;/' $F
# without Bonjour, which the packet filter shuts, the admin programs still find the .local name, and the host name
# does not follow the second address
grep -q Riverside-Server.local /etc/hosts || printf '192.168.10.2\tRiverside-Server.local\n' >>/etc/hosts
grep -v '^HOSTNAME=' /etc/hostconfig >/tmp/n && echo HOSTNAME=server.riverside.private >>/tmp/n && cat /tmp/n >/etc/hostconfig
rm /tmp/n
dscacheutil -flushcache

# the museum's printer, the default in every Print dialog; CUPS offers nothing to others
lpadmin -p hpm477 -E -v lpd://10.99.0.50/lp -P "$S/hpm477.ppd" -D "HP Color LaserJet MFP M477fdw" -L "Museum office"
lpadmin -d hpm477
cupsctl --no-share-printers --no-remote-admin --no-remote-printers
lpstat -t

# no sleep, no screen saver, no search for updates; no sensors to watch
pmset -a sleep 0 disksleep 0 displaysleep 0
softwareupdate --schedule off
as 'defaults -currentHost write com.apple.screensaver idleTime -int 0'
launchctl unload -w /System/Library/LaunchDaemons/com.apple.hwmond.plist 2>/dev/null

# the applet that signs iChat in after a restore
rm -rf "$K/Sign In.app"
osacompile -s -o "$K/Sign In.app" "$S/signin.applescript"
defaults write "$K/Sign In.app/Contents/Info" LSUIElement -string 1
plutil -convert xml1 "$K/Sign In.app/Contents/Info.plist"
chmod 644 "$K/Sign In.app/Contents/Info.plist"

# the desktop: Safari's home page, the applet at login, the Dock
as 'defaults write com.apple.Safari HomePage http://search.retronet/'
as 'defaults read loginwindow 2>/dev/null | grep -q "Sign In.app" ||
  defaults write loginwindow AutoLaunchedApplicationDictionary -array-add "{Hide=0;Path=\"/Library/Application Support/Kernel Hive/Sign In.app\";}"'
P=$V/Library/Preferences/com.apple.dock.plist
i=30
while [ $i -ge 0 ]; do
  case $(/usr/libexec/PlistBuddy -c "Print :persistent-apps:$i:tile-data:file-label" $P 2>/dev/null) in
    "Time Machine" | "Server Preferences" | "Server Admin" | "Workgroup Manager" | Terminal)
      /usr/libexec/PlistBuddy -c "Delete :persistent-apps:$i" $P
      ;;
  esac
  i=$((i - 1))
done
chown sysadmin $P
for a in "Server/Server Admin" "Server/Workgroup Manager" "Utilities/Terminal"; do
  as "defaults write com.apple.dock persistent-apps -array-add '<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>/Applications/$a.app</string><key>_CFURLStringType</key><integer>0</integer></dict><key>file-label</key><string>${a#*/}</string></dict><key>tile-type</key><string>file-tile</string></dict>'"
done
echo "setup done"
