#!/bin/sh
# shellcheck disable=SC2006,SC2009,SC2012,SC2046,SC2086,SC2164,SC2003 # written for /bin/sh of Mac OS X 10.1
# Puts Internet Explorer and Fire first in the visitor's Dock (after a cold boot with the CD, in Terminal).
P="$HOME/Library/Preferences/com.apple.dock.plist"
item() { echo "<dict><key>tile-data</key><dict><key>file-data</key><dict><key>_CFURLString</key><string>$1</string><key>_CFURLStringType</key><integer>0</integer></dict><key>file-label</key><string>$2</string></dict><key>tile-type</key><string>file-tile</string></dict>"; }
grep -q Fire.app "$P" && {
  echo "already there"
  exit 0
}
N="$(item '/Applications/Internet Explorer.app/' 'Internet Explorer')$(item /Applications/Fire.app/ Fire)"
export N
perl -0777 -pi -e 's#(<key>persistent-apps</key>\s*<array>)#$1$ENV{N}#' "$P"
grep -c Fire.app "$P"
sync
kill -9 $(ps -axww | grep Dock.app | grep -v grep | awk '{print $1}')
