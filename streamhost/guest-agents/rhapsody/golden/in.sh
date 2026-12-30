#!/bin/sh
# in.sh: run as root inside Rhapsody by bake.sh, in the folder with everything the museum adds.
# Each part may be left out of the folder: then what the disk has stays.
if [ -f hivecut-src.tar.gz ]; then
  echo "== HiveCut"
  /usr/local/bin/gkill HiveCut
  [ -f hivecut-films.tar.gz ] && gzip -dc hivecut-films.tar.gz | gnutar xf -
  gzip -dc hivecut-src.tar.gz | gnutar xf -
  sh hivecut/tools/install.sh || exit 1
fi
if [ -f hiveoffice-src.tar.gz ]; then
  echo "== HivePaint and HiveWrite"
  /usr/local/bin/gkill HivePaint
  /usr/local/bin/gkill HiveWrite
  gzip -dc hiveoffice-src.tar.gz | gnutar xf -
  sh hiveoffice/install.sh || exit 1
  # A double click on HiveWrite's own files opens HiveWrite; without this it is TextEdit.
  su guest -c "defaults write Viewer DefaultApp.rtfd HiveWrite"
fi
if [ -d moviekeys ]; then
  echo "== QuickTimePlayer"
  cd moviekeys && sh mk.sh || exit 1
  cd .. || exit 1
fi
if [ -f ps2fix.pl ]; then
  echo "== PS/2 drivers"
  perl ps2fix.pl || exit 1
fi
if [ -f clockfix.pl ]; then
  echo "== the clock"
  perl clockfix.pl || exit 1
fi
if [ -f Default.WSShelf ]; then
  echo "== the icons on the desktop"
  R=/System/Library/CoreServices/Viewer.app/Resources
  rm -f $R/Default.WSShelf && cp Default.WSShelf $R/ && chmod 444 $R/Default.WSShelf || exit 1
fi
if [ -f applemenu.pl ]; then
  echo "== the Apple menu"
  perl applemenu.pl || exit 1
fi
echo "== all in"
