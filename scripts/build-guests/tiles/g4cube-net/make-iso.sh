#!/bin/bash
# make-iso.sh FIRE.dmg OUT.iso : the CD for the guest (macOS host). Fire 1.0.4 for 10.1, sha256 checked.
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
echo "09636450d1e24be151362fdb803f03fb5ede82d921c1bb56c916ead09eeeb3da  $1" | shasum -a 256 -c -
cp "$1" "$T/Fire.dmg"
cp -R "$H/Sign In.app" "$H/setup.sh" "$H/dock.sh" "$H/../macos753-print/hpm477.ppd" "$T/"
mkdir "$T/Sign In.app/Contents/MacOS"
python3 "$H/make-launcher.py" "$T/Sign In.app/Contents/MacOS/Sign In" "/Library/Application Support/Kernel Hive/Sign In.app/Contents/Resources/signin.sh"
rm -f "$2"
hdiutil makehybrid -quiet -hfs -iso -joliet -default-volume-name HIVE -o "$2" "$T"
