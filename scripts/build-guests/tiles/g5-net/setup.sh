#!/bin/sh
# Run as root in the guest: sudo sh setup.sh, with ../macos753-print/hpm477.ppd beside it. Printer queue, Dock, sign-in applet. Safe to run again.
S=$(cd "$(dirname "$0")" && pwd)
V=/Users/visitor
P=$V/Library/Preferences
U() { sudo -u visitor env HOME=$V "$@"; }

# the museum's printer, the default in every Print dialog
lpadmin -p hpm477 -E -v lpd://10.99.0.50/lp -P "$S/hpm477.ppd" -D "HP Color LaserJet MFP M477fdw" -L "Museum office"
lpadmin -d hpm477
lpstat -t

# the applet that signs iChat in after a restore
K="/Library/Application Support/Kernel Hive"
mkdir -p "$K"
rm -rf "$K/Sign In.app"
osacompile -s -o "$K/Sign In.app" "$S/signin.applescript"
defaults write "$K/Sign In.app/Contents/Info" LSUIElement -string 1
plutil -convert xml1 "$K/Sign In.app/Contents/Info.plist"
chmod 644 "$K/Sign In.app/Contents/Info.plist"
U defaults read loginwindow | grep -q "Sign In.app" ||
  U defaults write loginwindow AutoLaunchedApplicationDictionary -array-add '{Hide=0;Path="/Library/Application Support/Kernel Hive/Sign In.app";}'

# Safari and iChat in the Dock
U plutil -convert xml1 $P/com.apple.dock.plist
U python - $P/com.apple.dock.plist <<'P'
import sys
f = sys.argv[1]; t = open(f).read()
if t.find('/Applications/iChat.app') < 0:
    n = ''
    for a in ('Safari', 'iChat'):
        n = n + ('<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>/Applications/%s.app'
             '</string><key>_CFURLStringType</key><integer>0</integer></dict><key>file-label</key><string>%s</string>'
             '</dict><key>tile-type</key><string>file-tile</string></dict>') % (a, a)
    a = t.index('<key>persistent-apps</key>'); i = t.index('<array>', a) + 7
    d = t.find('Dashboard', a)
    if d > 0: i = t.index('</dict>', t.index('<key>tile-type</key>', d)) + 7
    open(f, 'w').write(t[:i] + n + t[i:])
P
killall Dock

# CUPS neither looks for other printers nor answers on udp 631. Bonjour stays on: without it the Print dialog takes a minute to open.
grep -q '^Browsing Off' /etc/cups/cupsd.conf || {
  sed '/^#*Browsing /d' /etc/cups/cupsd.conf >/tmp/c
  echo 'Browsing Off' >>/tmp/c
  cat /tmp/c >/etc/cups/cupsd.conf
  rm /tmp/c
}

# preferences "by host" are filed under the Ethernet address once the machine has one: bring over iTunes (its licence) and the screen saver (never)
M=$(ifconfig en0 | awk '/ether/ {gsub(":", "", $2); print $2}')
for a in iTunes screensaver; do
  U cp $P/ByHost/com.apple.$a.visitors-power-mac-g5.local.plist $P/ByHost/com.apple.$a."$M".plist
done
echo "setup done"
