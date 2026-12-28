#!/bin/sh
# shellcheck disable=SC2006,SC2009,SC2012,SC2046,SC2086,SC2164,SC2003 # written for /bin/sh of Mac OS X 10.1
# Run in the guest's Terminal as the visitor, from the CD made by make-iso.sh.
cd "$(dirname "$0")"
cd="$(pwd)"
I="/Library/Application Support/Kernel Hive"
mkdir -p /tmp/f "$I"
hdid "$cd/Fire.dmg"
sleep 5
f=$(ls -d /Volumes/*/Fire.app | head -1)
[ -d /Applications/Fire.app ] && {
  chmod -R u+w /Applications/Fire.app
  rm -rf /Applications/Fire.app
}
ditto -rsrc "$f" /Applications/Fire.app || cp -R "$f" /Applications/
cp "$cd/hpm477.ppd" "/Library/Printers/PPDs/Contents/Resources/en.lproj/HP Color LaserJet MFP M477fdw"
rm -rf "$I/Sign In.app"
cp -R "$cd/Sign In.app" "$I/"
chmod -R u+w "$I"
chmod 755 "$I/Sign In.app/Contents/MacOS/Sign In" "$I/Sign In.app/Contents/Resources/signin.sh"
# Hide must be a real boolean: loginwindow of 10.1 stops at the string that "defaults write" with an old-style list makes.
L="$HOME/Library/Preferences/loginwindow.plist"
echo '<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist SYSTEM "file://localhost/System/Library/DTDs/PropertyList.dtd">' >"$L"
echo "<plist version=\"0.9\"><dict><key>AutoLaunchedApplicationDictionary</key><array><dict><key>Hide</key><false/><key>Path</key><string>$I/Sign In.app</string></dict></array></dict></plist>" >>"$L"
defaults read loginwindow
ls -ld /Applications/Fire.app "$I"/* /Library/Printers/PPDs/Contents/Resources/en.lproj/*M477*
sync
# Per-host settings carry the card's address in their name ("localhost" without a card): the screen saver's Never must follow.
cd "$HOME/Library/Preferences/ByHost" && m=$(ifconfig en0 | awk '$1 == "ether" {print $2}' | tr -d :) &&
  [ -n "$m" ] && cp com.apple.screensaver.localhost.plist "com.apple.screensaver.$m.plist"
ls
