#!/bin/sh
# install.sh: run as root in Rhapsody.
# Compiles HiveCut as guest, puts the finished program in /Local/Applications and in
# guest's home, and leaves the ProjectBuilder project in ~guest/HiveCut.
HOME_DIR=/Local/Users/guest
P=$HOME_DIR/HiveCut
cd "$(dirname "$0")" || exit 1
[ -f PB.project ] || cd .. || exit 1
rm -rf "$P"
mkdir "$P" || exit 1
cp ./*.[mch] PB.project Makefile Makefile.p* README.txt HiveCut.tiff Icons.tiff HiveCut.iconheader Demo.hivecut "$P" || exit 1
# The sources must be older than what is made from them, and all of it older than the
# clock at which the machine starts, or make cannot see what a visitor has changed.
touch -t 199805010900 "$P"/*
chown -R guest.staff "$P"
chmod -R u+rw,go-w,a+r "$P"
su guest -c "cd $P; gnumake" >/tmp/hivecut.log 2>&1 || {
  tail -20 /tmp/hivecut.log
  exit 1
}
for d in /Local/Applications $HOME_DIR; do
  rm -rf "$d/HiveCut.app"
  cp -r "$P/HiveCut.app" "$d/" && strip "$d/HiveCut.app/HiveCut"
done
chown -R root.wheel /Local/Applications/HiveCut.app
chmod -R a+rX,go-w /Local/Applications/HiveCut.app
chown -R guest.staff "$HOME_DIR/HiveCut.app"
find "$P/HiveCut.app" "$P/HiveCut.build" -exec touch -t 199805011000 {} \;
# Beside the sources: films/, the clips that are not in the repository
if [ -d ../films ]; then
  cp ../films/* tools/Library.txt /Local/Movies/ && chmod 644 /Local/Movies/*.mov /Local/Movies/*.peaks /Local/Movies/Library.txt
fi
# HiveCut's small window on the right, ProjectBuilder on the left, its panels below HiveCut
cat >/tmp/hivecut.sh <<'END'
defaults write HiveCut SmallWindow YES
defaults write ProjectBuilder PBHasBeenUsed YES
defaults write ProjectBuilder "NSWindow Frame EditorWindow" "9 55 696 1122 0 0 1600 1180 "
defaults write ProjectBuilder "NSWindow Frame Project Build" "819 45 484 293 0 0 1600 1180 "
defaults write ProjectBuilder "NSWindow Frame Launch" "1109 47 490 291 0 0 1600 1180 "
END
su guest -c "sh /tmp/hivecut.sh"
rm -f /tmp/hivecut.sh
ls -ld "$P" /Local/Applications/HiveCut.app "$HOME_DIR/HiveCut.app"
